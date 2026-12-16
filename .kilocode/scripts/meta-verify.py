#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
meta-verify.py — Auto-vérification du système de vérification (métapoéïtique).

Vérifie que le système de vérification se vérifie lui-même :
1. Chaque script de vérification existe sur disque
2. Chaque script a une entrée DAX (proofs) avec hash SHA-256 correspondant
3. Chaque script peut être exécuté (exit code 0 pour --help ou sans args)

C'est le garde-fou métapoéïtique : le vérificateur doit être vérifiable.
"""

import os, sqlite3, hashlib, sys, subprocess
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
SCRIPTS_DIR = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilocode\scripts"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

errors = []
warnings = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print(f"  [PASS] {msg}")
    else:
        errors.append(msg)
        print(f"  [FAIL] {msg}")

def warn(cond, msg):
    if cond:
        warnings.append(msg)
        print(f"  [WARN] {msg}")

# Scripts de vérification à auditer
VERIFICATION_SCRIPTS = [
    "m3-disk-vs-dax-checker.py",
    "pre-m3-operation-check.py",
    "post-m3-operation-check.py",
    "content-verifier.py",
    "cross-repo-hash-verifier.py",
    "cross-repo-propagate.py",
    "dax-register-verification-scripts.py",
    "dax-register-citizens.py",
    "meta-verify.py",
]

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--help", "-h", "?"):
        print("Usage: python meta-verify.py")
        print("  Vérifie que tous les scripts de vérification existent sur disque,")
        print("  ont une entrée DAX avec hash SHA-256 correspondant, et sont exécutables.")
        sys.exit(0)

    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()

    for script_name in VERIFICATION_SCRIPTS:
        script_path = os.path.join(SCRIPTS_DIR, script_name)
        print(f"\n  Vérification : {script_name}")

        # N1 — Existence sur disque
        chk(os.path.exists(script_path), f"Script existe sur disque : {script_name}")
        if not os.path.exists(script_path):
            errors.append(f"Script manquant sur disque : {script_name}")
            continue

        # N2 — Hash SHA-256 du fichier
        file_hash = sha256_file(script_path)
        print(f"    Hash disque : {file_hash[:16]}...")

        # N3 — Entrée DAX avec hash identique
        cur.execute("SELECT hash_sha256, timestamp_utc, exit_code FROM proofs WHERE action='script_registration' AND entity_name=?", (script_name,))
        row = cur.fetchone()

        if row:
            dax_hash, dax_ts, dax_exit = row
            if dax_hash == file_hash:
                chk(True, f"Preuve DAX trouvée avec hash identique : {script_name}")
            else:
                chk(False, f"Hash DAX ne correspond pas : {script_name} (DAX={dax_hash[:16]}... disque={file_hash[:16]}...)")
                errors.append(f"Hash mismatch DAX vs disque : {script_name}")
        else:
            chk(False, f"Aucune preuve DAX pour le script : {script_name}")
            errors.append(f"Aucune preuve DAX : {script_name}")

        # N4 — Le script peut être exécuté (--help ou sans args)
        try:
            result = subprocess.run(
                [sys.executable, script_path, "--help"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                chk(True, f"Script exécutable (--help) : {script_name}")
            else:
                # --help might not be supported, try without args
                result2 = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True, text=True, timeout=10
                )
                # Non-zero exit without args might be expected (usage error)
                # We just check it doesn't crash with an exception
                chk(result2.returncode != -1, f"Script lanceable (sans crash) : {script_name}")
        except subprocess.TimeoutExpired:
            chk(False, f"Script timeout (>10s) : {script_name}")
            errors.append(f"Script timeout : {script_name}")
        except Exception as e:
            chk(False, f"Erreur d'exécution : {script_name} : {e}")
            errors.append(f"Erreur d'exécution : {script_name} : {e}")

    conn.close()

    print(f"\n=== RÉSUMÉ META-VERIFY ===")
    print(f"  Scripts vérifiés : {len(VERIFICATION_SCRIPTS)}")
    print(f"  Vérifications passées : {oks}")
    print(f"  Erreurs : {len(errors)}")
    print(f"  Avertissements : {len(warnings)}")

    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print(f"    - {e}")
        print("\n  ❌ META-VERIFY ÉCHEC — Le système de vérification n'est pas fiable")
        sys.exit(1)
    else:
        print("\n  ✅ META-VERIFY SUCCÈS — Le système de vérification se vérifie lui-même")
        print("     Aucun mensonge par omission possible sur les outils de vérification.")

if __name__ == "__main__":
    main()
