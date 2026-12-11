#!/usr/bin/env python3
"""
skill-repo-idempotency-guard — check_idempotency.py
Refuse l'exécution si hash_sha256 déjà présent dans repos pour la cible.
Principe P-06 : idempotence de refus.

IntentHash: 0xSKILL_REPO_IDEMPOTENCY_GUARD_20261203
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
    if len(sys.argv) < 3:
        logger.error("Usage: check_idempotency.py <dax_db> <repo_name>")
        return 1
    dax_db = sys.argv[1]
    repo_name = sys.argv[2]

    try:
        conn = sqlite3.connect(dax_db)
        cur = conn.cursor()
    except sqlite3.Error as exc:
        logger.error("Impossible de se connecter a DAX: %s", exc)
        return 1

    try:
        cur.execute(
            "SELECT hash_sha256 FROM repos WHERE name = ? AND entity_type = 'REPO'",
            (repo_name,),
        )
        row = cur.fetchone()
        if row is None:
            logger.info("Entree repos %s absente, execution autorisee", repo_name)
            print(json.dumps({
                "entite_cible": repo_name,
                "hash_sha256_present": False,
                "autorise": True,
                "utc": utc_now(),
                "exit_code": 0,
            }, ensure_ascii=False))
            return 0
        existing_hash = row[0]
        if existing_hash and str(existing_hash).strip():
            logger.error("IDEPOTENCE_REFUSE: %s deja scelle", repo_name)
            print(json.dumps({
                "entite_cible": repo_name,
                "hash_sha256_present": True,
                "autorise": False,
                "utc": utc_now(),
                "exit_code": 1,
            }, ensure_ascii=False))
            return 1
        logger.info("Entree repos %s presente mais hash vide, execution autorisee", repo_name)
        print(json.dumps({
            "entite_cible": repo_name,
            "hash_sha256_present": False,
            "autorise": True,
            "utc": utc_now(),
            "exit_code": 0,
        }, ensure_ascii=False))
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
