#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pre-m3-operation-check.py — Vérification pré-opération M3 (métapoéïtique).

Exécuter AVANT toute création/modification de fichier M3 (node ou branche).
Vérifie que l'état actuel disque ↔ DAX est cohérent (pas d'écart pré-existing)
avant d'ajouter de nouveaux fichiers, pour éviter d'aggraver un écart existant.

Sortie :
  - Exit 0 : état cohérent, opération autorisée
  - Exit 1 : écart détecté, opération bloquée (investigation requise)
"""

import os, sqlite3, glob, sys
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

conn = sqlite3.connect(DAX_DB)
cur = conn.cursor()

errors = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print("  [PASS] " + msg)
    else:
        errors.append(msg)
        print("  [FAIL] " + msg)

print("=== PRE-OPERATION CHECK M3 ===")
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

# === Check: every disk node has DAX entry ===
disk_not_in_dax = disk_node_ids - dax_node_ids
if disk_not_in_dax:
    for nid in sorted(disk_not_in_dax):
        errors.append(f"Nœud disque sans DAX (pré-existant): {nid}")
        print(f"  [FAIL] Nœud sur disque sans entrée DAX: {nid}")
else:
    chk(True, "Tous les nœuds disque ont une entrée DAX (état de départ cohérent)")

# === Check: every disk branch has DAX entry ===
disk_not_in_dax_b = disk_branch_ids - dax_branch_ids
if disk_not_in_dax_b:
    for bid in sorted(disk_not_in_dax_b):
        errors.append(f"Branche disque sans DAX (pré-existant): {bid}")
        print(f"  [FAIL] Branche sur disque sans entrée DAX: {bid}")
else:
    chk(True, "Toutes les branches disque ont une entrée DAX (état de départ cohérent)")

print()
print("=== RÉSUMÉ PRE-OPERATION ===")
print(f"  Vérifications passées: {oks}")
print(f"  Erreurs: {len(errors)}")

if errors:
    print("\n  ❌ ÉCARTS PRÉ-EXISTANTS DÉTECTÉS — Opération bloquée")
    print("     Corrigez les écarts avant de créer de nouveaux fichiers M3.")
    for e in errors:
        print(f"     - {e}")
    sys.exit(1)
else:
    print("\n  ✅ État de départ cohérent — Opération autorisée")
    sys.exit(0)
