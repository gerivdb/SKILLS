#!/usr/bin/env python3
"""
Requêtes SQL types DAX sur dax_bench.db — ENV2 (Shard G)
Trois requêtes types : ciblage par case, filtrage discriminant, recherche FTS5.
Chaque requête produit une preuve JSON conforme au gabarit ENV2 → ENV3.
"""

import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\dax_bench.db")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def proof_record(action, target, state_before, state_after, exit_code,
                 sha256_before, sha256_after, skill, intent_hash):
    return {
        "action": action,
        "target": target,
        "state_before": state_before,
        "state_after": state_after,
        "exit_code": exit_code,
        "sha256_before": sha256_before,
        "sha256_after": sha256_after,
        "timestamp_utc": now_utc(),
        "wal_seal": "WAL-0x243",
        "skill": skill,
        "intent_hash": intent_hash,
    }


def measure_query(conn, sql, params=()):
    """Exécute une requête et retourne (résultats, latence_ms, plan)."""
    t0 = time.perf_counter()
    cur = conn.execute(sql, params)
    rows = cur.fetchall()
    lat = (time.perf_counter() - t0) * 1000  # ms
    return rows, lat


def main():
    results = []
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode = WAL;")

    # Requête type 1 : Ciblage par case exacte (index couvrant)
    q_case = "SELECT skill_id, canonical_name, entry_path, sha256 FROM skills WHERE canonical_name = ? AND active = 1;"
    rows, lat = measure_query(conn, q_case, ("sqlite-utils",))
    plan = conn.execute("EXPLAIN QUERY PLAN SELECT skill_id, canonical_name, entry_path, sha256 FROM skills WHERE canonical_name = ? AND active = 1;", ("sqlite-utils",)).fetchall()
    plan_text = "\n".join(str(r) for r in plan)
    results.append(proof_record(
        action="REQ_TYPE_1_CIBLE_CASE_EXACTE",
        target=str(DB_PATH),
        state_before="requete_non_execue",
        state_after=f"resultats={len(rows)} latence={lat:.3f}ms",
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(f"rows={len(rows)} lat={lat:.3f} plan={plan_text}"),
        skill="dax_sqlite_requetes_types",
        intent_hash="0xSKILL_DAX_REQUETES_TYPES_20261125",
    ))

    # Requête type 2 : Filtrage discriminant par strate (index couvrant)
    q_stratum = "SELECT skill_id, canonical_name FROM skills WHERE stratum_code = ? AND active = 1 ORDER BY canonical_name;"
    rows, lat = measure_query(conn, q_stratum, ("L4-TOOLS",))
    plan = conn.execute("EXPLAIN QUERY PLAN SELECT skill_id, canonical_name FROM skills WHERE stratum_code = ? AND active = 1 ORDER BY canonical_name;", ("L4-TOOLS",)).fetchall()
    plan_text = "\n".join(str(r) for r in plan)
    results.append(proof_record(
        action="REQ_TYPE_2_FILTRAGE_STRATE",
        target=str(DB_PATH),
        state_before="requete_non_execue",
        state_after=f"resultats={len(rows)} latence={lat:.3f}ms",
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(f"rows={len(rows)} lat={lat:.3f} plan={plan_text}"),
        skill="dax_sqlite_requetes_types",
        intent_hash="0xSKILL_DAX_REQUETES_TYPES_20261125",
    ))

    # Requête type 3 : Recherche plein texte FTS5
    q_fts = "SELECT canonical_name FROM skills_fts WHERE skills_fts MATCH ? LIMIT 10;"
    rows, lat = measure_query(conn, q_fts, ("skill",))
    results.append(proof_record(
        action="REQ_TYPE_3_RECHERCHE_FTS5",
        target=str(DB_PATH),
        state_before="requete_non_execue",
        state_after=f"resultats={len(rows)} latence={lat:.3f}ms",
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(f"rows={len(rows)} lat={lat:.3f}"),
        skill="dax_sqlite_requetes_types",
        intent_hash="0xSKILL_DAX_REQUETES_TYPES_20261125",
    ))

    conn.close()

    report = {
        "benchmark": "DAX_SQLITE_REQUETES_TYPES",
        "environment": "ENV2_HP_Z600_Shard_G",
        "timestamp_utc": now_utc(),
        "requetes": results,
        "synthese": {
            "nb_requetes": len(results),
            "toutes_exit_code_0": all(r["exit_code"] == 0 for r in results),
            "wal_seal": "WAL-0x243",
        },
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())