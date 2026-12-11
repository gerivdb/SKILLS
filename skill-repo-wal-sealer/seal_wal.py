#!/usr/bin/env python3
"""
skill-repo-wal-sealer — seal_wal.py
Scelle dans proofs et wal_entries (WAL 0x243) avec preuve d'exécution.
Principe P-01 (immutabilité), P-07 (preuve fraîche).

IntentHash: 0xSKILL_REPO_WAL_SEALER_20261203
"""

import json
import logging
import sqlite3
import sys
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(_h)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    if len(sys.argv) < 6:
        logger.error("Usage: seal_wal.py <dax_db> <repo_name> <hash_sha256> <exit_code> <target>")
        return 1
    dax_db = sys.argv[1]
    repo_name = sys.argv[2]
    hash_sha256 = sys.argv[3]
    exit_code = int(sys.argv[4])
    target = sys.argv[5]
    timestamp_utc = utc_now()

    try:
        conn = sqlite3.connect(dax_db)
        cur = conn.cursor()
    except sqlite3.Error as exc:
        logger.error("Impossible de se connecter a DAX: %s", exc)
        return 1

    try:
        # Idempotence : refuser si hash deja present
        cur.execute(
            "SELECT hash_sha256 FROM repos WHERE name = ? AND entity_type = 'REPO'",
            (repo_name,),
        )
        row = cur.fetchone()
        if row and row[0] and str(row[0]).strip():
            logger.error("IDEPOTENCE_REFUSE: %s deja scelle", repo_name)
            return 1

        # proofs
        cur.execute(
            """INSERT INTO proofs
               (action, entity_name, hash_sha256, timestamp_utc, exit_code, details)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                "register_devtools_root",
                repo_name,
                hash_sha256,
                timestamp_utc,
                exit_code,
                json.dumps({"target": target, "step": "wal_seal", "manifest_hash": hash_sha256}, ensure_ascii=False),
            ),
        )

        # wal_entries (WAL 0x243 append-only)
        chain_id = f"chain_{repo_name.replace('/', '_')}_{timestamp_utc.replace(':', '').replace('-', '')}"
        cur.execute(
            """INSERT INTO wal_entries
               (entity_name, operation, hash_sha256, timestamp_utc, exit_code, wal_seal, chain_id)
               VALUES (?, 'register_devtools_root', ?, ?, ?, ?, ?)""",
            (repo_name, hash_sha256, timestamp_utc, exit_code, "0x243", chain_id),
        )

        # Mise à jour repos
        cur.execute(
            """UPDATE repos SET hash_sha256 = ?, last_validated_utc = ?
               WHERE name = ? AND entity_type = 'REPO'""",
            (hash_sha256, timestamp_utc, repo_name),
        )

        conn.commit()
        logger.info("Scellement WAL 0x243 reussi pour %s", repo_name)
        print(json.dumps({
            "target": target,
            "sha256": hash_sha256,
            "utc": timestamp_utc,
            "exit_code": exit_code,
            "wal_seal": "0x243",
        }, ensure_ascii=False))
        return 0
    except Exception as exc:
        logger.error("Erreur durant le scellement: %s", exc, exc_info=True)
        try:
            conn.rollback()
        except Exception:
            pass
        return 1
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
