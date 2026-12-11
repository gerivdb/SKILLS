#!/usr/bin/env python3
"""
dax_rule_wazaa_indexer.py — Skill L4 : indexation des regles invariantes du
validateur dax-rule-validator sur le bus WAZAA (ENV2).

Logique metier pure (reutilisable, testable independamment du citizen) :
  1. Ouvre dax_sot.db en lecture seule (mode=ro).
  2. Lit toutes les regles de la table rules.
  3. Pour chaque regle : calcule sha256(f"{rule_id}|{description}|{severity}|{source_file}"),
     genere un timestamp_utc ISO-8601.
  4. Publie un evenement WAZAA par regle sur L4-TOOLS/DAX/rules/indexed
     (msg_type GUARD, source dax-rule-validator, strate L4).
  5. Inscrit chaque evenement dans l'audit chain + le persistent store local.
  6. Retourne 0 si toutes publiees, 1 si echec.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

# Imports WAZAA bus
WAZAA_ROOT = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA")
SRC = WAZAA_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bus.message import WazaaMessage, MessageType, StrateLevel  # noqa: E402
from bus.audit_chain import AuditChain  # noqa: E402
from bus.persistent_store import PersistentEventStore  # noqa: E402

# Constantes du plan (T-2 à T-8)
DAX_SOT_DB = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db"
)
WAZAA_DATA_DIR = WAZAA_ROOT / "data"
TOPIC = "L4-TOOLS/DAX/rules/indexed"
MSG_TYPE = MessageType.GUARD
SOURCE = "dax-rule-validator"
TARGET = "WAZAA-BUS"
STRATE = StrateLevel.L4_TOOLS
INTENT_HASH = "0xDAX_SKILL_RULE_WAZAA_INDEXER_20261211"
VALIDATOR_VERSION = "dax-rule-validator 1.0.0"
WAL_TRACE = "WAL-0x243-DAX-RULE-WAZAA-INDEXER-20261211"


def compute_rule_hash(rule_id: str, description: str, severity: str, source_file: str) -> str:
    """Calcule le hash SHA-256 deterministe d'une regle invariante."""
    raw = f"{rule_id}|{description}|{severity}|{source_file}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def now_utc() -> str:
    """Retourne l'horodatage UTC ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


def load_rules(db_path: Path) -> list[dict]:
    """Lit toutes les regles de la table rules (acces en lecture seule)."""
    uri = f"file:{db_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT rule_id, description, source_file, severity, updated_at "
            "FROM rules ORDER BY rule_id"
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def publish_rule(rule: dict, audit_chain: AuditChain, store: PersistentEventStore) -> bool:
    """Publie un evenement WAZAA pour une regle et l'inscrit dans l'audit chain + store."""
    rule_id = rule["rule_id"]
    description = rule["description"] or ""
    severity = rule["severity"] or "medium"
    source_file = rule["source_file"] or ""
    rule_hash = compute_rule_hash(rule_id, description, severity, source_file)
    indexed_at = now_utc()

    payload = {
        "rule_id": rule_id,
        "rule_description": description,
        "rule_severity": severity,
        "rule_source_file": source_file,
        "rule_hash_sha256": rule_hash,
        "rule_db_path": str(DAX_SOT_DB),
        "indexed_at_utc": indexed_at,
        "validator_version": VALIDATOR_VERSION,
        "wal_trace": WAL_TRACE,
    }

    message = WazaaMessage(
        id=str(uuid4()),
        topic=TOPIC,
        msg_type=MSG_TYPE,
        source=SOURCE,
        target=TARGET,
        payload=payload,
        strate=STRATE,
        intent_hash=INTENT_HASH,
        wal_trace=WAL_TRACE,
        timestamp=indexed_at,
    )

    try:
        audit_chain.append(message)
        store.append(message)
        print(
            f"[DAX-RULE-WAZAA-INDEXER] Regle indexee : {rule_id} | "
            f"hash={rule_hash} | ts={indexed_at} | topic={TOPIC}"
        )
        return True
    except Exception as exc:  # noqa: BLE001
        print(
            f"[DAX-RULE-WAZAA-INDEXER] ERREUR publication regle {rule_id}: {exc}",
            file=sys.stderr,
        )
        return False


def main() -> int:
    print(f"[DAX-RULE-WAZAA-INDEXER] Demarrage indexation regles DAX -> {TOPIC}")
    print(f"[DAX-RULE-WAZAA-INDEXER] Base DAX : {DAX_SOT_DB}")

    if not DAX_SOT_DB.exists():
        print(
            f"[DAX-RULE-WAZAA-INDEXER] ERREUR: base DAX introuvable : {DAX_SOT_DB}",
            file=sys.stderr,
        )
        return 1

    WAZAA_DATA_DIR.mkdir(parents=True, exist_ok=True)
    store_db = WAZAA_DATA_DIR / "wazaa_events.db"

    audit_chain = AuditChain()
    store = PersistentEventStore(str(store_db))

    try:
        rules = load_rules(DAX_SOT_DB)
        print(f"[DAX-RULE-WAZAA-INDEXER] {len(rules)} regle(s) chargee(s) depuis dax_sot.db")

        failures = 0
        for rule in rules:
            if not publish_rule(rule, audit_chain, store):
                failures += 1

        verification = audit_chain.verify_chain()
        print(
            f"[DAX-RULE-WAZAA-INDEXER] Audit chain : {verification['entries']} entree(s), "
            f"intacte={verification['valid']}"
        )
        if not verification["valid"]:
            print(
                f"[DAX-RULE-WAZAA-INDEXER] ERREUR: audit chain corrompue : "
                f"{verification.get('errors')}", file=sys.stderr,
            )
            return 1

        if failures > 0:
            print(
                f"[DAX-RULE-WAZAA-INDEXER] {failures} echec(s) de publication",
                file=sys.stderr,
            )
            return 1

        print(f"[DAX-RULE-WAZAA-INDEXER] Indexation terminee : {len(rules)} regle(s) publiee(s)")
        return 0
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
