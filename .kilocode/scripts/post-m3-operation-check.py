#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
post-m3-operation-check.py — Vérification post-opération M3 (métapoéïtique).

Exécuter APRÈS toute création/modification de fichier M3 et AVANT tout commit.
Vérifie que chaque fichier créé/modifié sur disque a une entrée DAX correspondante.

Sortie :
  - Exit 0 : tous les fichiers ont leur entrée DAX, commit autorisé
  - Exit 1 : fichiers sans entrée DAX, commit bloqué (mensonge par omission évité)
"""

import os, sqlite3, glob, sys, hashlib
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
NODES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
BRANCHES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def parse_simple_yaml(path):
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
                    import yaml as yaml_mod
                    try:
                        data[k] = yaml_mod.safe_load(v)
                    except:
                        data[k] = v
                else:
                    data[k] = v
    return data

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

conn = sqlite3.connect(DAX_DB)
cur = conn.cursor()

errors = []
warnings = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print("  [PASS] " + msg)
    else:
        errors.append(msg)
        print("  [FAIL] " + msg)

print("=== POST-OPERATION CHECK M3 ===")
print(f"  Horodatage : {utc_now()}")
print()

# === Get DAX state ===
cur.execute("SELECT node_id FROM m3tree_nodes")
dax_node_ids = set(r[0] for r in cur.fetchall())

cur.execute("SELECT branch_id FROM m3_branches")
dax_branch_ids = set(r[0] for r in cur.fetchall())

# === Get disk state ===
node_files = glob.glob(os.path.join(NODES_DIR, "*.yaml"))
branch_files = glob.glob(os.path.join(BRANCHES_DIR, "*.yaml"))

disk_node_ids = set()
for nf in node_files:
    data = parse_simple_yaml(nf)
    nid = data.get("node_id", "")
    if nid:
        disk_node_ids.add(nid)

disk_branch_ids = set()
for bf in branch_files:
    data = parse_simple_yaml(bf)
    bid = data.get("branch_id", "")
    if bid:
        disk_branch_ids.add(bid)

print(f"  Nœuds disque: {len(disk_node_ids)} | DAX: {len(dax_node_ids)}")
print(f"  Branches disque: {len(disk_branch_ids)} | DAX: {len(dax_branch_ids)}")
print()

# === CRITICAL: Every disk node must have DAX entry ===
disk_not_in_dax = disk_node_ids - dax_node_ids
if disk_not_in_dax:
    for nid in sorted(disk_not_in_dax):
        errors.append(f"Nœud sur disque SANS entrée DAX: {nid}")
        print(f"  [FAIL] Nœud disque sans DAX (MENSONGE PAR OMISSION): {nid}")
else:
    chk(True, "Tous les nœuds disque ont une entrée DAX")

# === CRITICAL: Every disk branch must have DAX entry ===
disk_not_in_dax_b = disk_branch_ids - dax_branch_ids
if disk_not_in_dax_b:
    for bid in sorted(disk_not_in_dax_b):
        errors.append(f"Branche sur disque SANS entrée DAX: {bid}")
        print(f"  [FAIL] Branche disque sans DAX (MENSONGE PAR OMISSION): {bid}")
else:
    chk(True, "Toutes les branches disque ont une entrée DAX")

# === Node hash verification ===
print()
print("--- Vérification hash SHA-256 nœuds ---")
node_hash_ok = True
for nf in node_files:
    data = parse_simple_yaml(nf)
    nid = data.get("node_id", "")
    if not nid or nid not in dax_node_ids:
        continue
    cur.execute("SELECT wal_hash FROM m3tree_nodes WHERE node_id = ?", (nid,))
    row = cur.fetchone()
    if row:
        dax_hash = row[0]
        disk_hash = data.get("hash_sha256", "")
        if dax_hash != disk_hash:
            node_hash_ok = False
            errors.append(f"Nœud {nid}: hash mismatch DAX={dax_hash[:16]}... disk={disk_hash[:16]}...")
            print(f"  [FAIL] Nœud {nid}: hash mismatch")
if node_hash_ok:
    chk(True, "Tous les hash SHA-256 nœuds concordent disque ↔ DAX")

print()
print("=== RÉSUMÉ POST-OPERATION ===")
print(f"  Vérifications passées: {oks}")
print(f"  Erreurs: {len(errors)}")
print(f"  Avertissements: {len(warnings)}")

if errors:
    print("\n  ❌ FICHIERS SANS ENTRÉE DAX — Commit BLOQUÉ")
    print("     Ne committez pas : vous commettriez un mensonge par omission.")
    print("     Exécutez d'abord dax-m3-recorder.py pour insérer les entrées DAX manquantes.")
    for e in errors:
        print(f"     - {e}")
    sys.exit(1)
else:
    print("\n  ✅ Tous les fichiers disque ont leur entrée DAX — Commit autorisé")
    print("     Aucun mensonge par omission possible.")
    sys.exit(0)
