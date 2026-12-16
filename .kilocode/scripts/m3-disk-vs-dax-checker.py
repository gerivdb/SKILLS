import os, sqlite3, glob, hashlib, sys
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

# === Get DAX state ===
cur.execute("SELECT node_id FROM m3tree_nodes")
dax_node_ids = set(r[0] for r in cur.fetchall())

cur.execute("SELECT branch_id FROM m3_branches")
dax_branch_ids = set(r[0] for r in cur.fetchall())

cur.execute("SELECT COUNT(*) FROM m3tree_nodes")
dax_node_count = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM m3_branches")
dax_branch_count = cur.fetchone()[0]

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

print("=== M3 DISK vs DAX CROSS-CHECK (métapoéïtique) ===")
print()

# === Node checks ===
print("--- Nodes ---")
print(f"  Disk files: {len(node_files)} (node_ids: {len(disk_node_ids)})")
print(f"  DAX rows: {dax_node_count} (node_ids: {len(dax_node_ids)})")

# CRITICAL: Every file on disk MUST have a DAX entry
disk_not_in_dax = disk_node_ids - dax_node_ids
if disk_not_in_dax:
    for nid in sorted(disk_not_in_dax):
        errors.append(f"Node on disk but NOT in DAX: {nid}")
        print(f"  [FAIL] Node on disk, missing in DAX: {nid}")
else:
    chk(True, "Tous les nœuds sur disque ont une entrée DAX")

# DAX entries without disk file = legacy/orphaned (warning only, not our fault)
dax_not_on_disk = dax_node_ids - disk_node_ids
if dax_not_on_disk:
    for nid in sorted(dax_not_on_disk):
        warnings.append(f"Node in DAX, no disk file (legacy/orphelin): {nid}")
        print(f"  [WARN] Nœud dans DAX, absent du disque (legacy): {nid}")
else:
    chk(True, "Tous les nœuds DAX ont un fichier disque")

chk(len(disk_node_ids) == len(dax_node_ids & disk_node_ids), 
    f"Nœuds disque couverts par DAX: {len(disk_node_ids)} sur {len(dax_node_ids & disk_node_ids)}")

# === Branch checks ===
print()
print("--- Branches ---")
print(f"  Disk files: {len(branch_files)} (branch_ids: {len(disk_branch_ids)})")
print(f"  DAX rows: {dax_branch_count} (branch_ids: {len(dax_branch_ids)})")

disk_not_in_dax_b = disk_branch_ids - dax_branch_ids
if disk_not_in_dax_b:
    for bid in sorted(disk_not_in_dax_b):
        errors.append(f"Branch on disk but NOT in DAX: {bid}")
        print(f"  [FAIL] Branche sur disque, absente de DAX: {bid}")
else:
    chk(True, "Toutes les branches sur disque ont une entrée DAX")

dax_not_on_disk_b = dax_branch_ids - disk_branch_ids
if dax_not_on_disk_b:
    for bid in sorted(dax_not_on_disk_b):
        warnings.append(f"Branch in DAX, no disk file (legacy/orphelin): {bid}")
        print(f"  [WARN] Branche dans DAX, absente du disque (legacy): {bid}")
else:
    chk(True, "Toutes les branches DAX ont un fichier disque")

chk(len(disk_branch_ids) == len(dax_branch_ids & disk_branch_ids), 
    f"Branches disque couvertes par DAX: {len(disk_branch_ids)} sur {len(dax_branch_ids & disk_branch_ids)}")

# === Node hash verification (each disk node's hash_sha256 must match DAX wal_hash) ===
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

conn.close()

# === Summary ===
print()
print("=== RÉSUMÉ CROSS-CHECK DISK vs DAX ===")
print(f"  Vérifications passées: {oks}")
print(f"  Erreurs: {len(errors)}")
print(f"  Avertissements: {len(warnings)}")

if errors:
    print("\n  ERREURS (fichiers disque sans entrée DAX):")
    for e in errors:
        print(f"    - {e}")
if warnings:
    print("\n  AVERTISSEMENTS (entrées DAX sans fichier disque = legacy):")
    for w in warnings:
        print(f"    - {w}")

# Métapoetic rule: zero errors means we're not lying
if len(errors) == 0:
    print("\n✅ CROSS-CHECK DISK vs DAX : ZÉRO ÉCARTSUR LES FICHIERS GÉRÉS")
    print("   (Aucun fichier disque sans entrée DAX — pas de mensonge par omission)")
    sys.exit(0)
else:
    print(f"\n❌ {len(errors)} ÉCART(S) CRITIQUE(S) — FICHIERS DISQUE SANS ENTRÉE DAX")
    sys.exit(1)
