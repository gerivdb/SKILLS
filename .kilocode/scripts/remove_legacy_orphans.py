#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
remove_legacy_orphans.py — Supprime les entrées legacy orphelines de DAX (m3tree_nodes et m3_branches)
qui n'ont plus de fichier disque correspondant.

Usage :
    python remove_legacy_orphans.py
"""

import sqlite3

DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"

nodes_to_delete = [
    "8ba01e4e",
    "node-86fbb481",
    "node-b4b4f497",
]

branches_to_delete = [
    "M3_BRANCH_CONSOLIDATE_PERP_ABANDON_20261211T190131Z",
    "branch-86fbb481",
    "branch-b4b4f497",
    "feat-act-protocol-v19",
    "feat-harness-a1-a2-a3",
    "feat-mox-integration",
    "feat-slice-35-callbacks",
]

conn = sqlite3.connect(DAX_DB)
cur = conn.cursor()

print("=== SUPPRESSION DES NŒUDS ORPHELINS DE DAX ===")
for node_id in nodes_to_delete:
    cur.execute("SELECT node_id FROM m3tree_nodes WHERE node_id = ?", (node_id,))
    if cur.fetchone():
        cur.execute("DELETE FROM m3tree_nodes WHERE node_id = ?", (node_id,))
        print(f"[OK] Nœud supprimé de DAX : {node_id}")
    else:
        print(f"[WARN] Nœud non trouvé dans DAX : {node_id}")

print("\n=== SUPPRESSION DES BRANCHES ORPHELINES DE DAX ===")
for branch_id in branches_to_delete:
    cur.execute("SELECT branch_id FROM m3_branches WHERE branch_id = ?", (branch_id,))
    if cur.fetchone():
        cur.execute("DELETE FROM m3_branches WHERE branch_id = ?", (branch_id,))
        print(f"[OK] Branche supprimée de DAX : {branch_id}")
    else:
        print(f"[WARN] Branche non trouvée dans DAX : {branch_id}")

conn.commit()

# Vérifier les compteurs après suppression
cur.execute("SELECT COUNT(*) FROM m3tree_nodes")
nodes_count = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM m3_branches")
branches_count = cur.fetchone()[0]

print(f"\n=== RÉSUMÉ ===")
print(f"Nœuds M3 dans DAX après suppression : {nodes_count}")
print(f"Branches M3 dans DAX après suppression : {branches_count}")
print(f"Fichiers nœuds sur disque : 66")
print(f"Fichiers branches sur disque : 198")

conn.close()