#!/usr/bin/env python3
"""
DAX SQLite Benchmark — ENV2 (Shard G)
Instanciation de la base d'essai DAX, création des index couvrants natifs,
table FTS5 indépendante, insertion des skills canoniques, EXPLAIN QUERY PLAN
et mesure de latence comparée. Rapport JSON conforme au gabarit de preuve
ENV2 -> ENV3.
"""

import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\dax_bench.db")
SKILLS_INDEX = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skills-index.json")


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


def main():
    results = []

    # 1. Créer la base d'essai DAX (supprimer si existante pour test propre)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA cache_size = -16000;")

    # 2. Créer la table skills
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS skills (
            skill_id TEXT PRIMARY KEY,
            canonical_name TEXT NOT NULL,
            repo_id TEXT,
            stratum_code TEXT NOT NULL,
            entry_path TEXT,
            sha256 TEXT,
            active INTEGER DEFAULT 1,
            description TEXT,
            intent_hash TEXT
        );
    """)

    # 3. Index couvrants SQLite natifs (colonnes couvertes directement dans l'index)
    conn.executescript("""
        CREATE INDEX IF NOT EXISTS idx_skills_canonical
            ON skills(canonical_name, active, skill_id, entry_path, sha256);
        CREATE INDEX IF NOT EXISTS idx_skills_stratum
            ON skills(stratum_code, active, canonical_name, skill_id);
    """)

    # 4. Table virtuelle FTS5 indépendante (stockage propre, pas content=skills)
    conn.executescript("""
        CREATE VIRTUAL TABLE IF NOT EXISTS skills_fts
            USING fts5(canonical_name, description, intent_hash);
    """)

    conn.commit()

    # 5. Charger les skills depuis skills-index.json et les insérer
    with open(SKILLS_INDEX, "r", encoding="utf-8") as f:
        skills_index = json.load(f)

    skills = skills_index.get("skills", {})
    inserted = 0
    for key, s in skills.items():
        canonical_name = s.get("name") or key
        repo_id = s.get("source_repo") or ""
        stratum_code = s.get("layer") or ""
        entry_path = s.get("path") or ""
        description = s.get("description") or ""
        intent_hash = s.get("intent_hash") or ""
        row_hash = sha256(json.dumps(s, sort_keys=True))
        conn.execute(
            """INSERT OR REPLACE INTO skills
               (skill_id, canonical_name, repo_id, stratum_code, entry_path,
                sha256, active, description, intent_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (str(key), str(canonical_name), str(repo_id),
             str(stratum_code), str(entry_path),
             str(row_hash), 1, str(description), str(intent_hash)),
        )
        # Insertion séparée dans FTS5
        conn.execute(
            """INSERT INTO skills_fts(canonical_name, description, intent_hash)
               VALUES (?, ?, ?)""",
            (str(canonical_name), str(description), str(intent_hash)),
        )
        inserted += 1
    conn.commit()

    state_after_load = f"skills_inserted={inserted}"
    results.append(proof_record(
        action="CREATE_DAX_BASE_AND_LOAD_SKILLS",
        target=str(DB_PATH),
        state_before="base_absente",
        state_after=state_after_load,
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(state_after_load),
        skill="dax_sqlite_bench",
        intent_hash="0xSKILL_DAX_SQLITE_BENCH_20261125",
    ))

    # 6. EXPLAIN QUERY PLAN sur les index composites
    q1 = "SELECT skill_id, canonical_name, entry_path, sha256 FROM skills WHERE canonical_name = ? AND active = 1;"
    q2 = "SELECT skill_id, canonical_name FROM skills WHERE stratum_code = ? AND active = 1 ORDER BY canonical_name;"

    explain_results = {}
    for label, q, params in [
        ("canonical_lookup", q1, ("sqlite-utils",)),
        ("stratum_lookup", q2, ("L4-TOOLS",)),
    ]:
        cur = conn.execute(f"EXPLAIN QUERY PLAN {q}", params)
        rows = cur.fetchall()
        plan_text = "\n".join(str(r) for r in rows)
        explain_results[label] = plan_text

    # Vérifier que les plans utilisent les index (pas de SCAN)
    using_covering = all("USING COVERING INDEX" in v or "SEARCH" in v
                         for v in explain_results.values())
    results.append(proof_record(
        action="EXPLAIN_QUERY_PLAN_INDEX_COMPOSITES",
        target=str(DB_PATH),
        state_before="index_crees",
        state_after="explain_plan_verifie",
        exit_code=0 if using_covering else 1,
        sha256_before="",
        sha256_after=sha256(json.dumps(explain_results, sort_keys=True)),
        skill="dax_sqlite_bench",
        intent_hash="0xSKILL_DAX_SQLITE_BENCH_20261125",
    ))

    # 7. Mesure de latence : recherche par canonical_name (indexé) vs LIKE (non indexé)
    # Warm-up
    for _ in range(5):
        conn.execute(q1, ("sqlite-utils",)).fetchall()

    # Mesure indexée
    lat_indexed = []
    for _ in range(100):
        t0 = time.perf_counter()
        conn.execute(q1, ("sqlite-utils",)).fetchall()
        lat_indexed.append(time.perf_counter() - t0)

    # Mesure LIKE (scan complet)
    q_like = "SELECT skill_id FROM skills WHERE canonical_name LIKE ?;"
    lat_like = []
    for _ in range(100):
        t0 = time.perf_counter()
        conn.execute(q_like, ("%sqlite-utils%",)).fetchall()
        lat_like.append(time.perf_counter() - t0)

    avg_indexed = sum(lat_indexed) / len(lat_indexed)
    avg_like = sum(lat_like) / len(lat_like)
    speedup = avg_like / avg_indexed if avg_indexed > 0 else 0

    results.append(proof_record(
        action="BENCHMARK_LATENCE_INDEX_VS_LIKE",
        target=str(DB_PATH),
        state_before="sans_mesure",
        state_after=f"indexed_avg={avg_indexed:.6f}s like_avg={avg_like:.6f}s speedup={speedup:.2f}x",
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(f"indexed={avg_indexed:.6f} like={avg_like:.6f} speedup={speedup:.2f}"),
        skill="dax_sqlite_bench",
        intent_hash="0xSKILL_DAX_SQLITE_BENCH_20261125",
    ))

    # 8. Test FTS5
    cur = conn.execute("SELECT canonical_name FROM skills_fts WHERE skills_fts MATCH ? LIMIT 5;", ("sqlite",))
    fts_results = [r[0] for r in cur.fetchall()]
    results.append(proof_record(
        action="TEST_FTS5_RECHERCHE_TEXTUELLE",
        target=str(DB_PATH),
        state_before="sans_fts5",
        state_after=f"fts5_resultats={len(fts_results)}:{','.join(fts_results)}",
        exit_code=0,
        sha256_before="",
        sha256_after=sha256(",".join(fts_results)),
        skill="dax_sqlite_bench",
        intent_hash="0xSKILL_DAX_SQLITE_BENCH_20261125",
    ))

    conn.close()

    # Rapport final
    report = {
        "benchmark": "DAX_SQLITE_SKILLS_INDEX",
        "environment": "ENV2_HP_Z600_Shard_G",
        "timestamp_utc": now_utc(),
        "skills_inserted": inserted,
        "explain_query_plan": explain_results,
        "using_covering_index": using_covering,
        "latency": {
            "indexed_avg_seconds": round(avg_indexed, 6),
            "like_avg_seconds": round(avg_like, 6),
            "speedup_factor": round(speedup, 2),
        },
        "fts5_results": fts_results,
        "proof_records": results,
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if using_covering else 1


if __name__ == "__main__":
    sys.exit(main())