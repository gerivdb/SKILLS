#!/usr/bin/env python3
"""
skill-repo-topology-verifier — verify_topology.py
Vérifie qu'aucun lien, mapping, table ou base de données existant n'est cassé.
Principe P-05 : Topologie préservée.

IntentHash: 0xSKILL_REPO_TOPOLOGY_VERIFIER_20261203
"""

import json
import logging
import os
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


DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
SOT_PATH = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml"
REPO_NAME = "gerivdb/DevTools"
DEVTOOLS_ROOT = r"C:\DevTools"


def check_sot_entry() -> tuple[bool, str]:
    """V-01 : known_repositories.yaml contient une entrée gerivdb/DevTools."""
    if not os.path.exists(SOT_PATH):
        return False, f"SOT absent: {SOT_PATH}"
    try:
        with open(SOT_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        if REPO_NAME in content and DEVTOOLS_ROOT in content:
            return True, f"SOT OK: {REPO_NAME} avec {DEVTOOLS_ROOT}"
        return False, f"SOT incomplet: {REPO_NAME} ou {DEVTOOLS_ROOT} manquant"
    except Exception as exc:
        return False, f"Erreur lecture SOT: {exc}"


def check_dax_repos() -> tuple[bool, str]:
    """V-02 : DAX repos contient gerivdb/DevTools avec hash_sha256 non vide."""
    try:
        conn = sqlite3.connect(DAX_DB)
        cur = conn.cursor()
        cur.execute(
            "SELECT hash_sha256 FROM repos WHERE name = ? AND entity_type = 'REPO'",
            (REPO_NAME,),
        )
        row = cur.fetchone()
        conn.close()
        if row is None:
            return False, f"DAX repos: {REPO_NAME} absent"
        if row[0] and str(row[0]).strip():
            return True, f"DAX repos: hash_sha256 présent ({row[0][:16]}...)"
        return False, "DAX repos: hash_sha256 vide"
    except Exception as exc:
        return False, f"Erreur DAX repos: {exc}"


def check_dax_entity_location() -> tuple[bool, str]:
    """V-03 : DAX entity_location lie devtools-root à C:\DevTools."""
    try:
        conn = sqlite3.connect(DAX_DB)
        cur = conn.cursor()
        cur.execute(
            "SELECT location_value FROM entity_location WHERE entity_name = ? AND location_key = 'canonical_path'",
            ("devtools-root",),
        )
        row = cur.fetchone()
        conn.close()
        if row and row[0] == DEVTOOLS_ROOT:
            return True, "DAX entity_location: OK"
        return False, f"DAX entity_location: absent ou incohérent (attendu {DEVTOOLS_ROOT})"
    except Exception as exc:
        return False, f"Erreur DAX entity_location: {exc}"


def check_dax_entity_provenance() -> tuple[bool, str]:
    """V-04 : DAX entity_provenance contient une provenance pour devtools-root."""
    try:
        conn = sqlite3.connect(DAX_DB)
        cur = conn.cursor()
        cur.execute(
            "SELECT provenance FROM entity_provenance WHERE entity_name = ?",
            ("devtools-root",),
        )
        row = cur.fetchone()
        conn.close()
        if row and row[0]:
            return True, f"DAX entity_provenance: {row[0]}"
        return False, "DAX entity_provenance: absent"
    except Exception as exc:
        return False, f"Erreur DAX entity_provenance: {exc}"


def main() -> int:
    verifications = [
        ("V-01", check_sot_entry),
        ("V-02", check_dax_repos),
        ("V-03", check_dax_entity_location),
        ("V-04", check_dax_entity_provenance),
    ]

    results = []
    passed = 0
    failed = 0

    for vid, check_fn in verifications:
        ok, detail = check_fn()
        results.append({"id": vid, "passed": ok, "detail": detail})
        if ok:
            passed += 1
            logger.info("%s: OK - %s", vid, detail)
        else:
            failed += 1
            logger.error("%s: ECHEC - %s", vid, detail)

    exit_code = 0 if failed == 0 else 1
    print(json.dumps({
        "verifications": results,
        "verifications_passees": passed,
        "verifications_echouees": failed,
        "utc": utc_now(),
        "exit_code": exit_code,
    }, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
