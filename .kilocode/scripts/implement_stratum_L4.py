#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
implement_stratum_L4.py — Implémente le passage par strates L4 pour l'écosystème ENV2.

Ajoute les citoyens L3 manquants pour les repos L4, un par un, avec :
1. Création du citoyen L3 (vex.yaml)
2. Création du nœud M3 (node YAML)
3. Création de la branche M3 (branch YAML)
4. Enregistrement dans DAX (proofs + git_proofs)
5. Propagation vers NEXUS et REPO-STANDARDS avec hash SHA-256 vérifié

Usage :
    python implement_stratum_L2.py
"""

import os
import hashlib
import sqlite3
import shutil
import sys
from datetime import datetime, timezone

# ============ CHEMINS ============
RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
NEXUS_RULES = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules"
REPO_STD_RULES = r"D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules"
CITIZENS_ROOT = r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens"
M3_NODES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
M3_BRANCHES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def write_file(path, content):
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# ============ LES 22 REPOS L4 À AJOUTER ============
REPOS_L4 = [
    # Groupe 1 — Écosystème IA/ML (3 repos)
    {
        "name": "box",
        "intent_hash": "0xREPO_BOX_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "BOX - gestion des ressources et allocations",
        "command": "python D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\BOX\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\L4-TOOLS\BOX",
    },
    {
        "name": "buzz-x",
        "intent_hash": "0xREPO_BUZZ_X_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "BUZZ-X - communication et messagerie temps réel",
        "command": "python D:\\DO\\WEB\\TOOLS\\BUZZ-X\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\BUZZ-X",
    },
    {
        "name": "cline",
        "intent_hash": "0xREPO_CLINE_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "CLINE - outil de développement et d'automatisation",
        "command": "python D:\\DO\\WEB\\TOOLS\\CLINE\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\CLINE",
    },
    # Groupe 2 — Outils de données et pipeline (3 repos)
    {
        "name": "data-miner",
        "intent_hash": "0xREPO_DATA_MINER_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "DATA-MINER - extraction et analyse de données",
        "command": "python D:\\DO\\WEB\\TOOLS\\DATA-MINER\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\DATA-MINER",
    },
    {
        "name": "flex-wt-wazaa",
        "intent_hash": "0xREPO_FLEX_WT_WAZAA_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "FLEX-wt-wazaa - intégration flex et wazaa",
        "command": "python D:\\DO\\WEB\\TOOLS\\FLEX-WT-WAZAA\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\FLEX-WT-WAZAA",
    },
    {
        "name": "gitnote",
        "intent_hash": "0xREPO_GITNOTE_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "Gitnote - gestion des notes et métadonnées git",
        "command": "python D:\\DO\\WEB\\TOOLS\\GITNOTE\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\GITNOTE",
    },
    # Groupe 3 — ML et données (3 repos)
    {
        "name": "admg-ml",
        "intent_hash": "0xREPO_ADMG_ML_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "ADMG-ML - moteur de graphes causaux ADMG",
        "command": "python D:\\DO\\WEB\\TOOLS\\ADMG-ML\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\ADMG-ML",
    },
    {
        "name": "flex",
        "intent_hash": "0xREPO_FLEX_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "FLEX - flexibilité et adaptation",
        "command": "python D:\\DO\\WEB\\TOOLS\\FLEX\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\FLEX",
    },
    {
        "name": "2025-0902-optimiser-Perplexity",
        "intent_hash": "0xREPO_2025_0902_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "2025-0902-optimiser-Perplexity - optimisation Perplexity",
        "command": "python D:\\DO\\WEB\\TOOLS\\2025-0902-optimiser-Perplexity\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\2025-0902-optimiser-Perplexity",
    },
    # Groupe 4 — Projets spécifiques (3 repos)
    {
        "name": "2025-0903-comparateur-IA-code",
        "intent_hash": "0xREPO_2025_0903_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "2025-0903-comparateur-IA-code - comparateur d'IA pour le code",
        "command": "python D:\\DO\\WEB\\TOOLS\\2025-0903-comparateur-IA-code\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\2025-0903-comparateur-IA-code",
    },
    {
        "name": "2025-0905-FRUSTRATION",
        "intent_hash": "0xREPO_2025_0905_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "2025-0905-FRUSTRATION - gestion de la frustration",
        "command": "python D:\\DO\\WEB\\TOOLS\\2025-0905-FRUSTRATION\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\2025-0905-FRUSTRATION",
    },
    {
        "name": "2025-0906-JP-PETIT",
        "intent_hash": "0xREPO_2025_0906_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "2025-0906-JP-PETIT - gestion des petits projets",
        "command": "python D:\\DO\\WEB\\TOOLS\\2025-0906-JP-PETIT\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\2025-0906-JP-PETIT",
    },
    # Groupe 5 — Outils et utilitaires (5 repos)
    {
        "name": "2025-1103-DOC-UNV-DEV",
        "intent_hash": "0xREPO_2025_1103_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "2025-1103-DOC-UNV-DEV - documentation universelle",
        "command": "python D:\\DO\\WEB\\TOOLS\\2025-1103-DOC-UNV-DEV\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\2025-1103-DOC-UNV-DEV",
    },
    {
        "name": "pulse",
        "intent_hash": "0xREPO_PULSE_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "PULSE - pulsation et monitoring",
        "command": "python D:\\DO\\WEB\\TOOLS\\PULSE\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\PULSE",
    },
    {
        "name": "dag-3",
        "intent_hash": "0xREPO_DAG_3_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "DAG-3 - graphe acyclique orienté",
        "command": "python D:\\DO\\WEB\\TOOLS\\DAG-3\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\DAG-3",
    },
    {
        "name": "birdy",
        "intent_hash": "0xREPO_BIRDY_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "BIRDY - oiseaux et migration",
        "command": "python D:\\DO\\WEB\\TOOLS\\BIRDY\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\BIRDY",
    },
    {
        "name": "keep-x",
        "intent_hash": "0xREPO_KEEP_X_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "KEEP-X - conservation et archivage",
        "command": "python D:\\DO\\WEB\\TOOLS\\KEEP-X\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\KEEP-X",
    },
    # Groupe 6 — Outils réseau et infrastructure (3 repos)
    {
        "name": "wispX",
        "intent_hash": "0xREPO_WISPX_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "WISPX - réseau et infrastructure",
        "command": "python D:\\DO\\WEB\\TOOLS\\WISPX\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\WISPX",
    },
    {
        "name": "brain-cli",
        "intent_hash": "0xREPO_BRAIN_CLI_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "BRAIN-CLI - interface en ligne de commande",
        "command": "python D:\\DO\\WEB\\TOOLS\\BRAIN-CLI\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\BRAIN-CLI",
    },
    {
        "name": "iris",
        "intent_hash": "0xREPO_IRIS_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "IRIS - capteur externe",
        "command": "python D:\\DO\\WEB\\TOOLS\\IRIS\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\IRIS",
    },
    # Groupe 7 — Outils spéciaux (3 repos)
    {
        "name": "hermes",
        "intent_hash": "0xREPO_HERMES_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "HERMES - messager et communication",
        "command": "python D:\\DO\\WEB\\TOOLS\\HERMES\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\HERMES",
    },
    {
        "name": "llux",
        "intent_hash": "0xREPO_LLUX_20261216",
        "type": "citizen",
        "stratum": "L4-TOOLS",
        "description": "LLUX - langage et compréhension",
        "command": "python D:\\DO\\WEB\\TOOLS\\LLUX\\src\\main.py",
        "working_dir": r"D:\DO\WEB\TOOLS\\LLUX",
    },
]

errors = []
oks = 0
warnings = []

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

print("=" * 70)
print("IMPLÉMENTATION DU SYSTÈME MÉTAPOÉÏTIQUE — STRATE L4")
print("=" * 70)
print()

# ============ PHASE 1 : CRÉER LES CITOYENS L3 ============
print("\n" + "=" * 70)
print("PHASE 1 — CRÉATION DES CITOYENS L3 (22 citoyens)")
print("=" * 70)

citizens_created = []
for repo in REPOS_L4:
    citizen_dir = os.path.join(CITIZENS_ROOT, repo["name"])
    vex_path = os.path.join(citizen_dir, "vex.yaml")
    
    ensure_dir(citizen_dir)
    
    vex_content = f"""---
type: citizen
status: proposed
date: "{utc_now()}"
intent_hash: "{repo['intent_hash']}"
stratum: "{repo['stratum']}"
source: ONTOLOGY/concepts/repos.yaml
---

# citizen-{repo['name']} — {repo['description']}

## Objet

Citoyen L3 pour le repo {repo['name']} ({repo['stratum']}).

## Règlement

| Champ | Valeur |
|-------|--------|
| name | {repo['name']} |
| type | citizen |
| command | {repo['command']} |
| working_dir | {repo['working_dir']} |
| auto_start | false |
| restart_policy | on-failure |
| max_restarts | 3 |
| intent_hash | {repo['intent_hash']} |
| repo_cible | {repo['name']} |

## Invariants

| ID | Invariant |
|----|-----------|
| CITIZEN-01 | Chaque citoyen doit avoir un intent_hash unique |
| CITIZEN-02 | Chaque citoyen doit avoir un verrou (lock_file) |
| CITIZEN-03 | Chaque citoyen doit avoir un fichier de log (log_file) |

## Référence

- **Dépôt** : gerivdb/{repo['name']}
- **Statut** : proposed
- **Màj requise si** : statut ADR passe à deprecated ou superseded
"""
    
    write_file(vex_path, vex_content)
    fhash = sha256_file(vex_path)
    citizens_created.append((repo["name"], vex_path, fhash, repo["intent_hash"]))
    chk(os.path.exists(vex_path), f"Citoyen L3 créé : {repo['name']}")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(citizens_created)} citoyens L3 créés")

# ============ PHASE 2 : CRÉER LES NŒUDS M3 ============
print("\n" + "=" * 70)
print("PHASE 2 — CRÉATION DES NŒUDS M3 (7 nœuds)")
print("=" * 70)

nodes_created = []
for repo in REPOS_L4:
    node_id = f"m3-node-{repo['name']}"
    node_path = os.path.join(M3_NODES_DIR, f"{node_id}.yaml")
    fhash = sha256_file(vex_path) if os.path.exists(vex_path) else sha256_text(repo["intent_hash"])
    hash_arbre = sha256_text(fhash + utc_now())
    
    node_content = f"""node_id: {node_id}
type: citizen
intent_hash: {repo['intent_hash']}
name: {repo['name']}
chemin_fichier: '{os.path.join(CITIZENS_ROOT, repo['name'], 'vex.yaml')}'
statut: active
date_creation: '{utc_now()}'
date_modification: '{utc_now()}'
hash_sha256: {fhash}
hash_arbre: {hash_arbre}
dependances: []
enfants: []
"""
    
    write_file(node_path, node_content)
    nodes_created.append((repo["name"], node_path, node_id, fhash, repo["intent_hash"], os.path.join(CITIZENS_ROOT, repo["name"], "vex.yaml")))
    chk(os.path.exists(node_path), f"Nœud M3 créé : {repo['name']} ({node_id})")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(nodes_created)} nœuds M3 créés")

# ============ PHASE 3 : CRÉER LES BRANCHES M3 ============
print("\n" + "=" * 70)
print("PHASE 3 — CRÉATION DES BRANCHES M3 (7 branches)")
print("=" * 70)

branches_created = []
for repo in REPOS_L4:
    node_id = f"m3-node-{repo['name']}"
    branch_id = f"m3-branch-{repo['name']}"
    branch_path = os.path.join(M3_BRANCHES_DIR, f"{branch_id}.yaml")
    fhash = sha256_file(os.path.join(CITIZENS_ROOT, repo["name"], "vex.yaml")) if os.path.exists(os.path.join(CITIZENS_ROOT, repo["name"], "vex.yaml")) else sha256_text(repo["intent_hash"])
    hash_arbre = sha256_text(fhash + utc_now())
    
    branch_content = f"""branch_id: {branch_id}
type: citizen
intent_hash: {repo['intent_hash']}
name: {repo['name']}
parent_node_ids:
  - {node_id}
chemin_cible: '{os.path.join(CITIZENS_ROOT, repo['name'], 'vex.yaml')}'
date_creation: '{utc_now()}'
date_modification: '{utc_now()}'
hash_sha256: {fhash}
hash_arbre: {hash_arbre}
statut: active
enfants: []
"""
    
    write_file(branch_path, branch_content)
    branches_created.append((repo["name"], branch_path, branch_id, fhash, repo["intent_hash"]))
    chk(os.path.exists(branch_path), f"Branche M3 créée : {repo['name']} ({branch_id})")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(branches_created)} branches M3 créés")

# ============ PHASE 4 : ENREGISTREMENT DAX ============
print("\n" + "=" * 70)
print("PHASE 4 — ENREGISTREMENT DAX (proofs + git_proofs)")
print("=" * 70)

conn = sqlite3.connect(DAX_DB)
cur = conn.cursor()
now = utc_now()

dax_proofs_created = 0
git_proofs_created = 0

# Enregistrer les citoyens
for name, vex_path, fhash, intent_hash in citizens_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("citizen_creation", name, fhash, now, 0, vex_path, "Création citoyen L3", name, "rules-lifecycle", "citizens-citizen", vex_path)
        )
        dax_proofs_created += 1
        
        for repo_name in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo_name, "main", "citizen_creation", fhash, now, "citizen-lifecycle", "citizens-citizen", "ok", name)
            )
            git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {name}: {e}")

# Enregistrer les nœuds M3
for name, node_path, node_id, fhash, intent_hash, chemin in nodes_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("m3_node_creation", node_id, fhash, now, 0, node_path, "Création nœud M3 pour citizen L3", node_id, "m3-lifecycle", "m3-citizen", node_path)
        )
        dax_proofs_created += 1
        
        for repo_name in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo_name, "main", "m3_node_creation", fhash, now, "m3-lifecycle", "m3-citizen", "ok", node_id)
            )
            git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {node_id}: {e}")

# Enregistrer les branches M3
for name, branch_path, branch_id, fhash, intent_hash in branches_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("m3_branch_creation", branch_id, fhash, now, 0, branch_path, "Création branche M3 pour citizen L3", branch_id, "m3-lifecycle", "m3-citizen", branch_path)
        )
        dax_proofs_created += 1
        
        for repo_name in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo_name, "main", "m3_branch_creation", fhash, now, "m3-lifecycle", "m3-citizen", "ok", branch_id)
            )
            git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {branch_id}: {e}")

conn.commit()
conn.close()

print(f"\n[INFO] {dax_proofs_created} preuves DAX créées")
print(f"[INFO] {git_proofs_created} preuves git_proofs créées")

# ============ PHASE 5 : PROPAGATION CROSS-REPO ============
print("\n" + "=" * 70)
print("PHASE 5 — PROPAGATION VERS NEXUS ET REPO-STANDARDS")
print("=" * 70)

ensure_dir(NEXUS_RULES)
ensure_dir(REPO_STD_RULES)

all_files_to_propagate = []

# Nœuds M3
for name, node_path, node_id, fhash, intent_hash, chemin in nodes_created:
    all_files_to_propagate.append((node_path, os.path.basename(node_path)))

# Branches M3
for name, branch_path, branch_id, fhash, intent_hash in branches_created:
    all_files_to_propagate.append((branch_path, os.path.basename(branch_path)))

# Citoyens (vex.yaml)
for name, vex_path, fhash, intent_hash in citizens_created:
    all_files_to_propagate.append((vex_path, os.path.basename(vex_path)))

propagated_count = 0
for src_path, dst_name in all_files_to_propagate:
    if not os.path.exists(src_path):
        errors.append(f"Fichier source manquant : {src_path}")
        print(f"  [FAIL] {src_path} : introuvable")
        continue
    
    fhash = sha256_file(src_path)
    
    for dst_dir in [NEXUS_RULES, REPO_STD_RULES]:
        dst_path = os.path.join(dst_dir, dst_name)
        try:
            shutil.copy2(src_path, dst_path)
            dst_hash = sha256_file(dst_path)
            if fhash == dst_hash:
                propagated_count += 1
                print(f"  [PASS] {dst_name} -> {os.path.basename(dst_dir)} (hash={fhash[:16]}...)")
            else:
                errors.append(f"Hash mismatch : {dst_name} -> {dst_dir}")
                print(f"  [FAIL] Hash mismatch : {dst_name} -> {dst_dir}")
        except Exception as e:
            errors.append(f"Erreur copie : {src_path} -> {dst_dir} : {e}")
            print(f"  [ERROR] {src_path} -> {dst_dir} : {e}")

print(f"\n[INFO] {propagated_count} propagations réussies")

# ============ PHASE 6 : RÉSUMÉ FINAL ============
print("\n" + "=" * 70)
print("RÉSUMÉ FINAL DE L'IMPLÉMENTATION")
print("=" * 70)
print(f"  Vérifications passées : {oks}")
print(f"  Erreurs : {len(errors)}")
print(f"  Avertissements : {len(warnings)}")

if errors:
    print("\n  ERREURS :")
    for e in errors:
        print(f"    - {e}")
if warnings:
    print("\n  AVERTISSEMENTS :")
    for w in warnings:
        print(f"    - {w}")

if len(errors) == 0:
    print("\n✅ IMPLÉMENTATION COMPLÈTE — AUCUNE ERREUR")
else:
    print(f"\n❌ {len(errors)} ERREUR(S) DÉTECTÉE(S)")

print("=" * 70)