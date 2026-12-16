#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dax-register-citizens.py — Enregistrement en bloc des citoyens L3 dans DAX.

Inscrit chaque fichier citizen YAML dans proofs (action='citizen_registration')
avec son hash SHA-256, et dans git_proofs pour propagation NEXUS/REPO-STANDARDS.

Usage :
    python dax-register-citizens.py [--all]
    python dax-register-citizens.py <chemin_citizen.yaml> [...]
"""

import os, sqlite3, hashlib, sys, glob
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
CITIZENS_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "citizens")

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def register_citizen(conn, cur, citizen_path):
    """Register a single citizen file in DAX."""
    if not os.path.exists(citizen_path):
        print(f"[FAIL] Fichier introuvable : {citizen_path}")
        return False
    
    file_hash = sha256_file(citizen_path)
    fname = os.path.basename(citizen_path)
    now = utc_now()
    
    # Check if already registered (same hash)
    cur.execute("SELECT id, hash_sha256 FROM proofs WHERE action='citizen_registration' AND entity_name=?", (fname,))
    row = cur.fetchone()
    if row:
        existing_id, existing_hash = row
        if existing_hash == file_hash:
            print(f"[SKIP] {fname} déjà enregistré avec le même hash")
            return True
        else:
            cur.execute("UPDATE proofs SET hash_sha256=?, timestamp_utc=?, exit_code=0 WHERE id=?",
                        (file_hash, now, existing_id))
            print(f"[UPDATED] {fname} (hash changé)")
    else:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("citizen_registration", fname, file_hash, now, 0, fname,
             "Enregistrement métapoéïtique d'un citizen L3", fname,
             "rules-lifecycle", "rules-citizen", citizen_path)
        )
        proof_id = cur.lastrowid
        print(f"[OK] {fname} enregistré (proof_id={proof_id}, hash={file_hash[:16]}...)")
    
    # git_proofs for propagation
    for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            (repo, "main", "citizen_registration", file_hash, now, "rules-lifecycle", "rules-citizen", "ok", fname)
        )
    
    conn.commit()
    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python dax-register-citizens.py <chemin_citizen.yaml> [<chemin_citizen.yaml> ...]")
        print("       python dax-register-citizens.py --all")
        sys.exit(1)
    
    citizens = []
    if sys.argv[1] == "--all":
        citizens = sorted(glob.glob(os.path.join(CITIZENS_DIR, "*.yaml")))
    else:
        citizens = sys.argv[1:]
    
    if not citizens:
        print("[INFO] Aucun citizen à enregistrer")
        sys.exit(0)
    
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    
    registered = 0
    failed = 0
    for citizen_path in citizens:
        if register_citizen(conn, cur, citizen_path):
            registered += 1
        else:
            failed += 1
    
    conn.close()
    
    print(f"\n=== RÉSUMÉ ===")
    print(f"  Citizens enregistrés : {registered}")
    print(f"  Échecs : {failed}")
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
