#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dax-register-verification-scripts.py — Enregistrement métapoétique des scripts
de vérification dans DAX.

Rend les vérificateurs eux-mêmes vérifiables : chaque script de vérification
est inscrit dans proofs (action='script_registration') avec son hash SHA-256,
son timestamp UTC, et une entrée git_proofs pour la propagation NEXUS/REPO-STANDARDS.

Usage :
    python dax-register-verification-scripts.py <script_path> [<script_path> ...]
    python dax-register-verification-scripts.py --all
"""

import os, sqlite3, hashlib, sys, glob
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
SCRIPTS_DIR = os.path.join(RULES_ROOT, ".kilocode", "scripts")

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def register_script(conn, cur, script_path):
    """Register a single verification script in DAX."""
    if not os.path.exists(script_path):
        print(f"[FAIL] Script introuvable : {script_path}")
        return False
    
    file_hash = sha256_file(script_path)
    script_name = os.path.basename(script_path)
    now = utc_now()
    
    # Check if already registered (same hash)
    cur.execute("SELECT id, hash_sha256 FROM proofs WHERE action='script_registration' AND entity_name=?", (script_name,))
    row = cur.fetchone()
    if row:
        existing_id, existing_hash = row
        if existing_hash == file_hash:
            print(f"[SKIP] {script_name} déjà enregistré avec le même hash")
            return True
        else:
            # Update existing entry
            cur.execute("UPDATE proofs SET hash_sha256=?, timestamp_utc=?, exit_code=0 WHERE id=?",
                        (file_hash, now, existing_id))
            print(f"[UPDATED] {script_name} (hash changé)")
    else:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("script_registration", script_name, file_hash, now, 0, script_path,
             "Enregistrement métapoétique d'un script de vérification", script_name,
             "rules-lifecycle", "rules-citizen", script_path)
        )
        proof_id = cur.lastrowid
        print(f"[OK] {script_name} enregistré (proof_id={proof_id}, hash={file_hash[:16]}...)")
    
    # git_proofs for propagation
    for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            (repo, "main", "script_registration", file_hash, now, "rules-lifecycle", "rules-citizen", "ok", script_name)
        )
    
    conn.commit()
    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python dax-register-verification-scripts.py <script_path> [<script_path> ...]")
        print("       python dax-register-verification-scripts.py --all")
        sys.exit(1)
    
    scripts = []
    if sys.argv[1] == "--all":
        scripts = sorted(glob.glob(os.path.join(SCRIPTS_DIR, "*.py")))
    else:
        scripts = sys.argv[1:]
    
    if not scripts:
        print("[INFO] Aucun script à enregistrer")
        sys.exit(0)
    
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    
    registered = 0
    failed = 0
    for script_path in scripts:
        if register_script(conn, cur, script_path):
            registered += 1
        else:
            failed += 1
    
    conn.close()
    
    print(f"\n=== RÉSUMÉ ===")
    print(f"  Scripts enregistrés : {registered}")
    print(f"  Échecs : {failed}")
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
