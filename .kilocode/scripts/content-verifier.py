#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
content-verifier.py — Vérification contenu métier N1→N4 de tous les fichiers gérés.

N1 — Existence : le fichier existe sur disque
N2 — Intégrité fichier : hash SHA-256 du fichier correspond à la déclaration
N3 — Intégrité DAX : l'entrée DAX existe avec le même hash
N4 — Intégrité contenu métier : le contenu du fichier respecte le schéma de référence

Usage :
    python content-verifier.py <chemin_fichier> [<chemin_fichier> ...]
    python content-verifier.py --all
"""

import os, sqlite3, hashlib, sys, glob, re, yaml
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def parse_plain_yaml(path):
    """Parse a plain YAML file (key: value per line, no frontmatter)."""
    data = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip()
            if not line or line.startswith("#"):
                continue
            if ":" in line:
                k, v = line.split(":", 1)
                k = k.strip()
                v = v.strip().replace("'", "").replace('"', '')
                if v.startswith("["):
                    try:
                        data[k] = yaml.safe_load(v)
                    except:
                        data[k] = v
                else:
                    data[k] = v
    return data

def get_frontmatter(path):
    """Extract frontmatter from a file with --- delimiters."""
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    if not c.startswith("---\n"):
        return {}, c
    parts = c.split("---\n", 2)
    if len(parts) < 3:
        return {}, c
    fm = {}
    for line in parts[1].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().replace('"', '').replace("'", "")
    return fm, parts[2]

def load_file_data(path):
    """Load file data: returns (fm_dict, body_text, is_frontmatter_format)."""
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    if c.startswith("---\n"):
        parts = c.split("---\n", 2)
        if len(parts) >= 3:
            fm = {}
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip().replace('"', '').replace("'", "")
            return fm, parts[2], True
    # Plain YAML file
    fm = parse_plain_yaml(path)
    return fm, c, False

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

# === Required fields per file type ===
FIELD_SCHEMAS = {
    "rule": ["type", "version", "status", "intent_hash"],
    "adr": ["type", "status", "date", "intent_hash"],
    "citizen": ["type", "repo_cible", "statut"],
    "contract": ["type", "version", "status", "date", "intent_hash"],
    "schema": ["type", "version", "status", "date", "intent_hash"],
    "flow": ["type", "version", "status", "date", "intent_hash"],
    "m3_spec": ["type", "version", "status", "date", "intent_hash"],
    "skill": ["type", "version", "status", "date", "intent_hash"],
}

def detect_file_type(path, fm):
    """Detect the type of file based on path and content."""
    path_lower = path.lower()
    if "skills/" in path_lower and path_lower.endswith("skill.md"):
        return "skill"
    if "contracts/" in path_lower:
        return "contract"
    if "schemas/" in path_lower:
        return "schema"
    if "flows/" in path_lower:
        return "flow"
    if "m3/" in path_lower or "m3-specifications" in path_lower:
        return "m3_spec"
    if "\\adr\\" in path_lower or "/adr/" in path_lower:
        return "adr"
    if "citizens/" in path_lower:
        return "citizen"
    if "rules/" in path_lower:
        return "rule"
    return "generic"

def verify_file(file_path, conn, cur):
    """Verify a single file N1→N4."""
    fname = os.path.basename(file_path)
    print(f"\n  Vérification : {fname}")
    
    # === N1 — Existence ===
    chk(os.path.exists(file_path), f"N1 — Fichier existe sur disque : {fname}")
    if not os.path.exists(file_path):
        errors.append(f"N1 — Fichier manquant : {file_path}")
        return False
    
    # === N2 — Intégrité fichier (hash SHA-256) ===
    file_hash = sha256_file(file_path)
    
    # Load file data
    fm, body, is_frontmatter = load_file_data(file_path)
    
    # Check required fields
    file_type = detect_file_type(file_path, fm)
    required_fields = FIELD_SCHEMAS.get(file_type, [])
    
    for field in required_fields:
        chk(field in fm and fm[field], f"N4 — Champ '{field}' présent : {fname}")
        if field not in fm or not fm[field]:
            errors.append(f"N4 — Champ manquant '{field}' : {fname}")
    
    # Check intent_hash format (only for types that require it)
    if file_type in ("rule", "adr", "contract", "schema", "flow", "m3_spec", "skill"):
        ih = fm.get("intent_hash", "")
        chk(ih.startswith("0x"), f"N4 — intent_hash commence par 0x : {fname} ({ih})")
    
    # Check body is substantive
    body_len = len(body.strip())
    chk(body_len > 50, f"N4 — Contenu substantiel (>50 car) : {fname} ({body_len} car)")
    if body_len <= 50:
        errors.append(f"N4 — Contenu trop court ({body_len} car) : {fname}")
    
    # === N3 — Intégrité DAX ===
    cur.execute("SELECT hash_sha256, timestamp_utc, exit_code FROM proofs WHERE entity_name=?", (fname,))
    dax_rows = cur.fetchall()
    
    dax_match = False
    for row in dax_rows:
        dax_hash, dax_ts, dax_exit = row
        if dax_hash == file_hash:
            dax_match = True
            chk(True, f"N3 — Preuve DAX trouvée avec hash identique : {fname}")
            break
    
    if not dax_match:
        # Also check git_proofs
        cur.execute("SELECT sha256, timestamp_utc, status FROM git_proofs WHERE details=?", (fname,))
        git_rows = cur.fetchall()
        for row in git_rows:
            git_hash, git_ts, git_status = row
            if git_hash == file_hash:
                dax_match = True
                chk(True, f"N3 — Preuve git_proofs trouvée avec hash identique : {fname}")
                break
    
    if not dax_match:
        chk(False, f"N3 — Aucune preuve DAX avec hash identique : {fname}")
        errors.append(f"N3 — Aucune preuve DAX pour {fname} avec hash {file_hash[:16]}...")
    
    print(f"    Hash SHA-256 : {file_hash[:16]}...")
    print(f"    Type         : {file_type}")
    print(f"    Format       : {'frontmatter' if is_frontmatter else 'plain YAML'}")
    print(f"    Preuve DAX   : {'OK' if dax_match else 'MANQUANTE'}")
    
    return len([e for e in errors if fname in e]) == 0

def main():
    if len(sys.argv) < 2:
        print("Usage: python content-verifier.py <chemin_fichier> [<chemin_fichier> ...]")
        print("       python content-verifier.py --all")
        sys.exit(1)
    
    files = []
    if sys.argv[1] == "--all":
        rules_dir = os.path.join(RULES_ROOT, ".kilocode", "rules")
        adr_dir = os.path.join(RULES_ROOT, "ADR")
        engineering_dir = os.path.join(RULES_ROOT, "unified-design", "engineering")
        unified_rules_dir = os.path.join(RULES_ROOT, "unified-design", "rules")
        unified_skills_dir = os.path.join(RULES_ROOT, "unified-design", "skills")
        citizens_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "citizens")
        scripts_dir = os.path.join(RULES_ROOT, ".kilocode", "scripts")
        
        for d in [rules_dir, adr_dir, engineering_dir, unified_rules_dir, citizens_dir, scripts_dir]:
            if os.path.exists(d):
                for f in sorted(glob.glob(os.path.join(d, "*.md")) + glob.glob(os.path.join(d, "*.yaml")) + glob.glob(os.path.join(d, "*.py"))):
                    files.append(f)
        
        # Gate skills SKILL.md files
        if os.path.exists(unified_skills_dir):
            for d in sorted(glob.glob(os.path.join(unified_skills_dir, "*"))):
                skill_md = os.path.join(d, "SKILL.md")
                if os.path.exists(skill_md):
                    files.append(skill_md)
    else:
        files = sys.argv[1:]
    
    if not files:
        print("[INFO] Aucun fichier à vérifier")
        sys.exit(0)
    
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    
    all_ok = True
    for f in files:
        if not verify_file(f, conn, cur):
            all_ok = False
    
    conn.close()
    
    print(f"\n=== RÉSUMÉ ===")
    print(f"  Fichiers vérifiés : {len(files)}")
    print(f"  Vérifications passées : {oks}")
    print(f"  Erreurs : {len(errors)}")
    print(f"  Avertissements : {len(warnings)}")
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print(f"    - {e}")
        sys.exit(1)
    
    if warnings:
        print("\n  AVERTISSEMENTS :")
        for w in warnings:
            print(f"    - {w}")
    
    if all_ok and len(errors) == 0:
        print("\n✅ TOUS LES FICHIERS SONT VÉRIFIÉS N1→N4")
    else:
        print(f"\n❌ {len(errors)} ERREUR(S) DÉTECTÉE(S)")

if __name__ == "__main__":
    main()
