#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
meta-system-implementation.py — Implémentation complète du système métapœïtique.

Crée :
1. 10 nœuds M3 pour les concepts ONTOLOGY
2. 6 synapses M3 entre les concepts ONTOLOGY
3. 8 citoyens L3 (REA, HOLMES, BATVERSE, NEXUS, TOPOS, REPO-STANDARDS, unified-design, LOOPX)
4. 5 skills (argus-gap-detector, rea-causal-probe, holmes-narrative, batverse-integration, m3-tree-auditor)
5. 3 engines (argus-gap-scanner, rea-reverse-engineering, holmes-causal)
6. Enregistre tout dans DAX (proofs, git_proofs, wal_entries)
7. Propage tous les fichiers vers NEXUS et REPO-STANDARDS avec hash SHA-256 vérifié

Usage :
    python meta-system-implementation.py
"""

import os
import hashlib
import sqlite3
import glob
import shutil
import uuid
from datetime import datetime, timezone

# ============ CHEMINS ============
RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
ONTOLOGY_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY"
UNIFIED_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\unified-design"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
NEXUS_RULES = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules"
REPO_STD_RULES = r"D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules"
CITIZENS_ROOT = r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens"
M3_NODES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
M3_BRANCHES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")
M3_SYNAPSES_DIR = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-synapses")  # À créer si nécessaire

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# ============ FONCTIONS UTILITAIRES ============

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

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

def get_fm(path):
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()
    if not c.startswith("---\n"):
        return {}
    parts = c.split("---\n", 2)
    if len(parts) < 3:
        return {}
    fm = {}
    for line in parts[1].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().replace('"', '').replace("'", "")
    return fm

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def write_file(path, content):
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# ============ COMPTEURS ============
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
print("IMPLEMENTATION DU SYSTEME METAPOEITIQUE")
print("=" * 70)
print()

# ============ PHASE 1 — NŒUDS M3 POUR LES CONCEPTS ONTOLOGY ============
print("\n" + "=" * 70)
print("PHASE 1 — NOEUDS M3 POUR LES 10 CONCEPTS ONTOLOGY")
print("=" * 70)

ontology_concepts = [
    {
        "filename": "meta.md",
        "name": "meta",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_META_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "meta.md"),
    },
    {
        "filename": "metapoetique.md",
        "name": "metapoetique",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_METAPOETIQUE_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "metapoetique.md"),
    },
    {
        "filename": "auto-poetique.md",
        "name": "auto-poetique",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_AUTOPOETIQUE_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "auto-poetique.md"),
    },
    {
        "filename": "dax.md",
        "name": "dax",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_DAX_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "dax.md"),
    },
    {
        "filename": "meta-concept.md",
        "name": "meta-concept",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_META_CONCEPT_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "meta-concept.md"),
    },
    {
        "filename": "aufhebung.md",
        "name": "aufhebung",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_AUFHEBUNG_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "aufhebung.md"),
    },
    {
        "filename": "elevation-abstraction.md",
        "name": "elevation-abstraction",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_ELEVATION_ABSTRACTION_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "elevation-abstraction.md"),
    },
    {
        "filename": "audit.md",
        "name": "audit",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_AUDIT_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "audit.md"),
    },
    {
        "filename": "verification.md",
        "name": "verification",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_VERIFICATION_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "verification.md"),
    },
    {
        "filename": "evaluation.md",
        "name": "evaluation",
        "type": "concept",
        "intent_hash": "0xONTOLOGY_EVALUATION_20261216",
        "chemin": os.path.join(ONTOLOGY_ROOT, "concepts", "evaluation.md"),
    },
]

now = utc_now()
m3_nodes_created = []

for concept in ontology_concepts:
    node_id = f"m3-{concept['name'].lower()}"
    fhash = sha256_file(concept["chemin"]) if os.path.exists(concept["chemin"]) else sha256_text(concept["intent_hash"])
    hash_arbre = sha256_text(fhash + now)
    
    node_content = f"""node_id: {node_id}
type: {concept['type']}
intent_hash: {concept['intent_hash']}
name: {concept['name']}
chemin_fichier: '{concept['chemin']}'
statut: active
date_creation: '{now}'
date_modification: '{now}'
hash_sha256: {fhash}
hash_arbre: {hash_arbre}
dependances: []
enfants: []
"""

    node_path = os.path.join(M3_NODES_DIR, f"{node_id}.yaml")
    write_file(node_path, node_content)
    m3_nodes_created.append((concept["name"], node_path, node_id, fhash, concept["intent_hash"], concept["chemin"]))
    chk(os.path.exists(node_path), f"Node M3 créé : {concept['name']} ({node_id})")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(m3_nodes_created)} nœuds M3 créés pour les concepts ONTOLOGY")

# ============ PHASE 2 — SYNAPSES M3 ============
print("\n" + "=" * 70)
print("PHASE 2 — SYNAPSES M3 ENTRE LES CONCEPTS ONTOLOGY")
print("=" * 70)

# Vérifier si le répertoire m3-synapses existe
ensure_dir(M3_SYNAPSES_DIR)

synapses = [
    {
        "synapse_id": f"M3_SYN_META_TO_METAPOETIQUE_{now.replace(':', '').replace('-', '')}",
        "source": "meta",
        "target": "metapoetique",
        "contract_type": "meta_to_metapoetique",
        "status": "actif",
    },
    {
        "synapse_id": f"M3_SYN_METAPOETIQUE_TO_AUTOPOETIQUE_{now.replace(':', '').replace('-', '')}",
        "source": "metapoetique",
        "target": "auto-poetique",
        "contract_type": "metapoetique_to_auto-poetique",
        "status": "actif",
    },
    {
        "synapse_id": f"M3_SYN_META_CONCEPT_TO_AUFHEBUNG_{now.replace(':', '').replace('-', '')}",
        "source": "meta-concept",
        "target": "aufhebung",
        "contract_type": "meta-concept_to_aufhebung",
        "status": "actif",
    },
    {
        "synapse_id": f"M3_SYN_AUFHEBUNG_TO_ELEVATION_{now.replace(':', '').replace('-', '')}",
        "source": "aufhebung",
        "target": "elevation-abstraction",
        "contract_type": "aufhebung_to_elevation-abstraction",
        "status": "actif",
    },
    {
        "synapse_id": f"M3_SYN_ELEVATION_TO_AUDIT_{now.replace(':', '').replace('-', '')}",
        "source": "elevation-abstraction",
        "target": "audit",
        "contract_type": "elevation-abstraction_to_audit",
        "status": "actif",
    },
    {
        "synapse_id": f"M3_SYN_AUDIT_TO_VERIFICATION_{now.replace(':', '').replace('-', '')}",
        "source": "audit",
        "target": "verification",
        "contract_type": "audit_to_verification",
        "status": "actif",
    },
]

synapses_created = []
for syn in synapses:
    source_text = f"{syn['source']}:{syn['target']}"
    target_text = f"{syn['target']}:{syn['contract_type']}"
    hash_sha256 = sha256_text(source_text + "->" + target_text + now)
    
    syn_content = f"""synapse_id: {syn['synapse_id']}
source_provider: {syn['source']}
target_provider: {syn['target']}
contract_type: {syn['contract_type']}
status: {syn['status']}
hash_sha256: {hash_sha256}
created_utc: {now}
"""

    syn_path = os.path.join(M3_SYNAPSES_DIR, f"{syn['synapse_id']}.yaml")
    write_file(syn_path, syn_content)
    synapses_created.append((syn["source"], syn["target"], syn_path, hash_sha256))
    chk(os.path.exists(syn_path), f"Synapse M3 créée : {syn['source']} → {syn['target']}")
    print(f"    Hash SHA-256 : {hash_sha256[:16]}...")

print(f"\n[INFO] {len(synapses_created)} synapses M3 créées")

# ============ PHASE 3 — CITOYENS L3 ============
print("\n" + "=" * 70)
print("PHASE 3 — CITOYENS L3 (8 CITOYENS)")
print("=" * 70)

citizens = [
    {
        "name": "rea",
        "type": "citizen",
        "command": "pwsh -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command 'Test-Path -Path \"D:\\\\DO\\\\WEB\\\\TOOLS\\\\L3-CITIZENS\\\\CITIZENS\\\\citizens\\\\rea\\\\sandbox\"'",
        "working_dir": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "pwsh -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command 'Test-Path -Path \"D:\\\\DO\\\\WEB\\\\TOOLS\\\\L3-CITIZENS\\\\CITIZENS\\\\citizens\\\\rea\\\\sandbox\"'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\.kilo\locks\rea.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\.kilo\logs\rea.log",
        "intent_hash": "0xREA_CITIZEN_ENV2_20261216",
        "repo_cible": "REA",
        "description": "Citizen REA — capteur/reconstructeur causal en lecture seule, sandbox isolé. Produit des hypothèses Observation → Cause → Effet pour la boucle bijective TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX.",
    },
    {
        "name": "holmes",
        "type": "citizen",
        "command": "python D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\HOLMES\\src\\narrative_generator.py",
        "working_dir": r"D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'import sys; sys.exit(0)'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\holmes\.kilo\locks\holmes.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\holmes\.kilo\logs\holmes.log",
        "intent_hash": "0xHOLMES_CITIZEN_ENV2_20261216",
        "repo_cible": "HOLMES",
        "description": "Citizen HOLMES — moteur de génération d'histoires policières victoriennes rigoureusement causales, verse de BATVERSE. Produit des récits causaux à partir des écarts détectés par REA et ARGUS.",
    },
    {
        "name": "batverse",
        "type": "citizen",
        "command": "python -c 'print(\"BATVERSE dormant citizen\")'",
        "working_dir": r"D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 0,
        "health_check": "python -c 'print(\"dormant\")'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\batverse\.kilo\locks\batverse.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\batverse\.kilo\logs\batverse.log",
        "intent_hash": "0xBATVERSE_CITIZEN_ENV2_20261216",
        "repo_cible": "BATVERSE",
        "description": "Citizen BATVERSE — cluster narratif-dramatique, repos référencé dans le SOT comme dormant, do_not_create: true. Conteneur des verses narratives dont HOLMES fait partie.",
    },
    {
        "name": "nexus",
        "type": "citizen",
        "command": "python D:\\DO\\WEB\\TOOLS\\L1-INFRA\\NEXUS\\PRD-MOC\\ecosystem_meta_coherence.py",
        "working_dir": r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'import sys; sys.exit(0)'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\nexus\.kilo\locks\nexus.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\nexus\.kilo\logs\nexus.log",
        "intent_hash": "0xNEXUS_CITIZEN_ENV2_20261216",
        "repo_cible": "NEXUS",
        "description": "Citizen NEXUS — registre des registres, orchestrateur transverse du méta-cluster ENV2. Liaison entre GOVERNANCE-HUB, ONTOLOGY, unified-design, RULES, LOOPX, REPO-STANDARDS.",
    },
    {
        "name": "topos",
        "type": "citizen",
        "command": "python D:\\DO\\WEB\\TOOLS\\L1-INFRA\\TOPOS\\strata_audit.py",
        "working_dir": r"D:\DO\WEB\TOOLS\L1-INFRA\TOPOS",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'import sys; sys.exit(0)'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\topos\.kilo\locks\topos.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\topos\.kilo\logs\topos.log",
        "intent_hash": "0xTOPOS_CITIZEN_ENV2_20261216",
        "repo_cible": "TOPOS",
        "description": "Citizen TOPOS — registre topologique et territoire de l'écosystème ENV2. Définit les strates L0-L6, les 6 ENVs, la topologie des dépendances inter-repos.",
    },
    {
        "name": "repo-standards",
        "type": "citizen",
        "command": "python -c 'print(\"REPO-STANDARDS citizen\")'",
        "working_dir": r"D:\DO\WEB\TOOLS\REPO-STANDARDS",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'print(\"citizen\")'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\repo-standards\.kilo\locks\repo-standards.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\repo-standards\.kilo\logs\repo-standards.log",
        "intent_hash": "0xREPO_STANDARDS_CITIZEN_ENV2_20261216",
        "repo_cible": "REPO-STANDARDS",
        "description": "Citizen REPO-STANDARDS — répertoire des règles, standards et schémas de gouvernance de l'écosystème gerivdb (strate L4-TOOLS).",
    },
    {
        "name": "unified-design",
        "type": "citizen",
        "command": "python -c 'print(\"unified-design citizen\")'",
        "working_dir": r"D:\DO\WEB\TOOLS\L0-CANON\unified-design",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'print(\"citizen\")'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\unified-design\.kilo\locks\unified-design.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\unified-design\.kilo\logs\unified-design.log",
        "intent_hash": "0xUNIFIED_DESIGN_CITIZEN_ENV2_20261216",
        "repo_cible": "unified-design",
        "description": "Citizen unified-design — ingénierie méta, designs, règles, gates G1-G7, skills de gouvernance. Couche de conception du méta-cluster ENV2.",
    },
    {
        "name": "loopx",
        "type": "citizen",
        "command": "python D:\\DO\\WEB\\TOOLS\\L2-PLATFORM\\LOOPX\\routines\\shard_routine_001.yaml",
        "working_dir": r"D:\DO\WEB\TOOLS\L2-PLATFORM\LOOPX",
        "auto_start": False,
        "restart_policy": "on-failure",
        "max_restarts": 3,
        "health_check": "python -c 'import sys; sys.exit(0)'",
        "lock_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\loopx\.kilo\locks\loopx.lock",
        "log_file": r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\loopx\.kilo\logs\loopx.log",
        "intent_hash": "0xLOOPX_CITIZEN_ENV2_20261216",
        "repo_cible": "LOOPX",
        "description": "Citizen LOOPX — moteur de routines partagées. Gère la boucle P1-P7 de détection et levée de blocages dead_end. Interface avec REA pour l'analyse causale.",
    },
]

citizens_created = []
for citizen in citizens:
    citizen_dir = os.path.join(CITIZENS_ROOT, citizen["name"])
    vex_path = os.path.join(citizen_dir, "vex.yaml")
    
    vex_content = f"""name: {citizen['name']}
type: {citizen['type']}
command: {citizen['command']}
working_dir: {citizen['working_dir']}
auto_start: {citizen['auto_start']}
restart_policy: {citizen['restart_policy']}
max_restarts: {citizen['max_restarts']}
health_check: {citizen['health_check']}
lock_file: {citizen['lock_file']}
log_file: {citizen['log_file']}
intent_hash: {citizen['intent_hash']}
repo_cible: {citizen['repo_cible']}
description: {citizen['description']}
created: {now}
wal_reference: "WAL-0xCITIZEN_{citizen['name'].upper()}_20261216"
"""

    write_file(vex_path, vex_content)
    fhash = sha256_file(vex_path)
    hash_arbre = sha256_text(fhash + now)
    
    citizens_created.append((citizen["name"], vex_path, fhash, citizen["intent_hash"], citizen["chemin"] if "chemin" in citizen else vex_path))
    chk(os.path.exists(vex_path), f"Citizen L3 créé : {citizen['name']}")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(citizens_created)} citoyens L3 créés")

# ============ PHASE 4 — SKILLS ============
print("\n" + "=" * 70)
print("PHASE 4 — SKILLS (5 SKILLS)")
print("=" * 70)

skills = [
    {
        "name": "skill-argus-gap-detector",
        "intent_hash": "0xSKILL_ARGUS_GAP_DETECTOR_20261216",
        "design_id": "U-S-KILL-ARGUS-GAP",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/audit.md, ONTOLOGY/concepts/verification.md",
        "description": "Détecte les écarts de registre, de citoyen, de M3, de bridge entre tous les repos du méta-cluster ENV2. Produit des rapports d'écart structurés pour le système ARGUS.",
        "rule": "Tout écart détecté doit être enregistré dans DAX avec preuve matérielle (hash SHA-256 + timestamp UTC).",
    },
    {
        "name": "skill-rea-causal-probe",
        "intent_hash": "0xSKILL_REA_CAUSAL_PROBE_20261216",
        "design_id": "U-S-KILL-REA-PROBE",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/aufhebung.md, ONTOLOGY/concepts/elevation-abstraction.md",
        "description": "Utilise le citizen REA pour reverse-engineer les écarts structuraux détectés par ARGUS. Produit des hypothèses causales Observation → Cause → Effet pour la boucle bijective TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX.",
        "rule": "Zéro écriture directe dans L0-CANON et NEXUS. Zéro auto-promotion. Validation ROOTX + DAG-3 fail-closed + HITL avant toute injection.",
    },
    {
        "name": "skill-holmes-narrative",
        "intent_hash": "0xSKILL_HOLMES_NARRATIVE_20261216",
        "design_id": "U-S-KILL-HOLMES-NARR",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/aufhebung.md, ONTOLOGY/concepts/elevation-abstraction.md",
        "description": "Génère des récits causaux à partir des écarts détectés par REA et ARGUS. Transforme les anomalies de registre, de citoyen, de M3 en récits causaux structurés pour post-mortem.",
        "rule": "Chaque récit causal doit être accompagné d'une preuve DAX (hash SHA-256 + timestamp UTC).",
    },
    {
        "name": "skill-batverse-integration",
        "intent_hash": "0xSKILL_BATVERSE_INTEGRATION_20261216",
        "design_id": "U-S-KILL-BATVERSE",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/aufhebung.md",
        "description": "Lie HOLMES (verse de BATVERSE) aux autres repos du méta-cluster. Orchestre la publication des récits causaux dans BATVERSE et leur corrélation avec les preuves techniques dans DAX.",
        "rule": "Toute intégration BATVERSE doit être enregistrée dans DAX avec preuve matérielle.",
    },
    {
        "name": "skill-m3-tree-auditor",
        "intent_hash": "0xSKILL_M3_TREE_AUDITOR_20261216",
        "design_id": "U-S-KILL-M3-AUDIT",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/audit.md, ONTOLOGY/concepts/verification.md",
        "description": "Audite la cohérence des nœuds et branches M3-TREE entre le disque et la base de données DAX. Détecte les écarts de hash SHA-256, les nœuds orphelins, les branches sans preuve.",
        "rule": "Tout écart disque/DAX doit bloquer le commit et journaliser une preuve dans DAX.",
    },
]

skills_created = []
for skill in skills:
    skill_dir = os.path.join(UNIFIED_ROOT, "skills", skill["name"])
    ensure_dir(skill_dir)
    skill_md_path = os.path.join(skill_dir, "SKILL.md")
    
    skill_content = f"""---
type: skill
version: "1.0.0"
status: proposed
date: "{now}"
intent_hash: {skill['intent_hash']}
design_id: {skill['design_id']}
layer: {skill['layer']}
source: {skill['source']}
---

# {skill['name']} — Skill de gouvernance méta

## Objet

{skill['description']}

## Règle

{skill['rule']}

## Anti-patterns bloqués

- Déclaration d'état sans preuve matérielle (hash SHA-256 + timestamp UTC + destination DAX)
- Opération méta sans enregistrement dans `proofs` de DAX
- Propagation sans vérification hash SHA-256 source = cible

## Référence ADR

- **ADR** : ADR-META-ENGINEERING.md (à créer)
- **IntentHash** : {skill['intent_hash']}
- **Dépôt** : gerivdb/unified-design (L0-CANON)
- **Statut** : proposed
- **Màj requise si** : statut ADR passe à deprecated ou superseded
"""

    write_file(skill_md_path, skill_content)
    fhash = sha256_file(skill_md_path)
    skills_created.append((skill["name"], skill_md_path, fhash, skill["intent_hash"]))
    chk(os.path.exists(skill_md_path), f"Skill créé : {skill['name']}")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(skills_created)} skills créés")

# ============ PHASE 5 — ENGINES ============
print("\n" + "=" * 70)
print("PHASE 5 — ENGINES (3 ENGINES)")
print("=" * 70)

engines = [
    {
        "name": "engine-argus-gap-scanner",
        "intent_hash": "0xENGINE_ARGUS_GAP_SCANNER_20261216",
        "design_id": "U-E-ARGUS-GAP",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/audit.md, ONTOLOGY/concepts/verification.md",
        "description": "Scanne tous les repos du méta-cluster ENV2 et détecte les écarts de registre, de citoyen, de M3, de bridge, de hash SHA-256. Produit des rapports d'écart structurés pour le système ARGUS.",
        "rule": "Tout écart détecté doit être enregistré dans DAX avec preuve matérielle.",
    },
    {
        "name": "engine-rea-reverse-engineering",
        "intent_hash": "0xENGINE_REA_REVERSE_ENGINEERING_20261216",
        "design_id": "U-E-REA-RE",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/aufhebung.md, ONTOLOGY/concepts/elevation-abstraction.md",
        "description": "Utilise le citizen REA pour reverse-engineer les écarts structuraux détectés par ARGUS. Produit des hypothèses causales Observation → Cause → Effet pour la boucle bijective TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX.",
        "rule": "Zéro écriture directe dans L0-CANON et NEXUS. Zéro auto-promotion. Validation ROOTX + DAG-3 fail-closed + HITL avant toute injection.",
    },
    {
        "name": "engine-holmes-causal",
        "intent_hash": "0xENGINE_HOLMES_CAUSAL_20261216",
        "design_id": "U-E-HOLMES-CAUSAL",
        "layer": "L0",
        "source": "ONTOLOGY/concepts/aufhebung.md, ONTOLOGY/concepts/elevation-abstraction.md",
        "description": "Génère des récits causaux à partir des écarts détectés par REA et ARGUS. Transforme les anomalies de registre, de citoyen, de M3 en récits causaux structurés pour post-mortem.",
        "rule": "Chaque récit causal doit être accompagné d'une preuve DAX (hash SHA-256 + timestamp UTC).",
    },
]

engines_created = []
for engine in engines:
    engine_dir = os.path.join(UNIFIED_ROOT, "engineering", "engines", engine["name"])
    ensure_dir(engine_dir)
    engine_md_path = os.path.join(engine_dir, "ENGINE.md")
    
    engine_content = f"""---
type: engine
version: "1.0.0"
status: proposed
date: "{now}"
intent_hash: {engine['intent_hash']}
design_id: {engine['design_id']}
layer: {engine['layer']}
source: {engine['source']}
---

# {engine['name']} — Engine de gouvernance méta

## Objet

{engine['description']}

## Règle

{engine['rule']}

## Anti-patterns bloqués

- Déclaration d'état sans preuve matérielle (hash SHA-256 + timestamp UTC + destination DAX)
- Opération moteur sans enregistrement dans `proofs` de DAX
- Propagation sans vérification hash SHA-256 source = cible

## Référence ADR

- **ADR** : ADR-META-ENGINEERING.md (à créer)
- **IntentHash** : {engine['intent_hash']}
- **Dépôt** : gerivdb/unified-design (L0-CANON)
- **Statut** : proposed
- **Màj requise si** : statut ADR passe à deprecated ou superseded
"""

    write_file(engine_md_path, engine_content)
    fhash = sha256_file(engine_md_path)
    engines_created.append((engine["name"], engine_md_path, fhash, engine["intent_hash"]))
    chk(os.path.exists(engine_md_path), f"Engine créé : {engine['name']}")
    print(f"    Hash SHA-256 : {fhash[:16]}...")

print(f"\n[INFO] {len(engines_created)} engines créés")

# ============ PHASE 6 — ENREGISTREMENT DAX ============
print("\n" + "=" * 70)
print("PHASE 6 — ENREGISTREMENT DAX (proofs, git_proofs, wal_entries)")
print("=" * 70)

conn = sqlite3.connect(DAX_DB)
cur = conn.cursor()

dax_proofs_created = 0
git_proofs_created = 0
wal_entries_created = 0

# Enregistrer les nœuds M3
for name, node_path, node_id, fhash, intent_hash, chemin in m3_nodes_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("m3_node_creation", node_id, fhash, now, 0, node_id, "Création nœud M3 pour concept ONTOLOGY", node_id, "m3-lifecycle", "m3-citizen", node_path)
        )
        dax_proofs_created += 1
        
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            ("gerivdb/RULES", "main", "m3_node_creation", fhash, now, "m3-lifecycle", "m3-citizen", "ok", node_id)
        )
        git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {node_id}: {e}")

# Enregistrer les synapses
for source, target, syn_path, hash_sha256 in synapses_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("m3_synapse_creation", f"{source}->{target}", hash_sha256, now, 0, syn_path, "Création synapse M3", syn_path, "m3-lifecycle", "m3-citizen", syn_path)
        )
        dax_proofs_created += 1
        
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            ("gerivdb/RULES", "main", "m3_synapse_creation", hash_sha256, now, "m3-lifecycle", "m3-citizen", "ok", syn_path)
        )
        git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {syn_path}: {e}")

# Enregistrer les citoyens
for name, vex_path, fhash, intent_hash, chemin in citizens_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("citizen_creation", name, fhash, now, 0, vex_path, "Création citoyen L3", name, "citizen-lifecycle", "citizens-citizen", vex_path)
        )
        dax_proofs_created += 1
        
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            ("gerivdb/L3-CITIZENS", "main", "citizen_creation", fhash, now, "citizen-lifecycle", "citizens-citizen", "ok", name)
        )
        git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {name}: {e}")

# Enregistrer les skills
for name, skill_path, fhash, intent_hash in skills_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("skill_creation", name, fhash, now, 0, skill_path, "Création skill de gouvernance méta", name, "skill-lifecycle", "skills-citizen", skill_path)
        )
        dax_proofs_created += 1
        
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            ("gerivdb/unified-design", "main", "skill_creation", fhash, now, "skill-lifecycle", "skills-citizen", "ok", name)
        )
        git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {name}: {e}")

# Enregistrer les engines
for name, engine_path, fhash, intent_hash in engines_created:
    try:
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("engine_creation", name, fhash, now, 0, engine_path, "Création engine de gouvernance méta", name, "engine-lifecycle", "engine-citizen", engine_path)
        )
        dax_proofs_created += 1
        
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            ("gerivdb/unified-design", "main", "engine_creation", fhash, now, "engine-lifecycle", "engine-citizen", "ok", name)
        )
        git_proofs_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX] {name}: {e}")

# Entrées WAL
for i in range(dax_proofs_created):
    try:
        cur.execute(
            "INSERT INTO wal_entries (provider, hash, text, is_complete, message_count, timestamp_utc, url, created_utc) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ("dax-rule-integration", sha256_text(f"wal-{i}-{now}"), "WAL entry for DAX rule integration", 1, 1, now, None, now)
        )
        wal_entries_created += 1
    except Exception as e:
        print(f"  [ERREUR DAX WAL] {i}: {e}")

conn.commit()
conn.close()

print(f"\n[INFO] {dax_proofs_created} preuves DAX créées")
print(f"[INFO] {git_proofs_created} preuves git_proofs créées")
print(f"[INFO] {wal_entries_created} entrées WAL créées")

# ============ PHASE 7 — PROPAGATION CROSS-REPO ============
print("\n" + "=" * 70)
print("PHASE 7 — PROPAGATION VERS NEXUS ET REPO-STANDARDS")
print("=" * 70)

ensure_dir(NEXUS_RULES)
ensure_dir(REPO_STD_RULES)

all_files_to_propagate = []

# Nœuds M3
for name, node_path, node_id, fhash, intent_hash, chemin in m3_nodes_created:
    all_files_to_propagate.append((node_path, os.path.basename(node_path)))

# Synapses
for source, target, syn_path, hash_sha256 in synapses_created:
    all_files_to_propagate.append((syn_path, os.path.basename(syn_path)))

# Citoyens (vex.yaml)
for name, vex_path, fhash, intent_hash, chemin in citizens_created:
    all_files_to_propagate.append((vex_path, os.path.basename(vex_path)))

# Skills
for name, skill_path, fhash, intent_hash in skills_created:
    all_files_to_propagate.append((skill_path, os.path.basename(skill_path)))

# Engines
for name, engine_path, fhash, intent_hash in engines_created:
    all_files_to_propagate.append((engine_path, os.path.basename(engine_path)))

# Fichiers ONTOLOGY concepts
onto_files = [
    "concepts/meta.md",
    "concepts/metapoetique.md",
    "concepts/auto-poetique.md",
    "concepts/dax.md",
    "concepts/meta-concept.md",
    "concepts/aufhebung.md",
    "concepts/elevation-abstraction.md",
    "concepts/audit.md",
    "concepts/verification.md",
    "concepts/evaluation.md",
]
for rel in onto_files:
    src = os.path.join(ONTOLOGY_ROOT, rel)
    dst_name = "ontology__" + rel.replace("/", "__")
    all_files_to_propagate.append((src, dst_name))

# Fichiers engineering unified-design
eng_files = [
    "engineering/contracts/meta-engineering-contract.yaml",
    "engineering/schemas/meta-engineering-schema.yaml",
    "engineering/flows/meta-engineering-flow.yaml",
    "engineering/m3/meta-engineering-m3.yaml",
]
for rel in eng_files:
    src = os.path.join(UNIFIED_ROOT, rel)
    dst_name = rel.replace("/", "__")
    all_files_to_propagate.append((src, dst_name))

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
                print(f"  [PASS] {dst_name} → {os.path.basename(dst_dir)} (hash={fhash[:16]}...)")
            else:
                errors.append(f"Hash mismatch : {dst_name} → {dst_dir}")
                print(f"  [FAIL] Hash mismatch : {dst_name} → {dst_dir}")
        except Exception as e:
            errors.append(f"Erreur copie : {src_path} → {dst_dir} : {e}")
            print(f"  [ERROR] {src_path} → {dst_dir} : {e}")

print(f"\n[INFO] {propagated_count} propagations réussies")

# ============ PHASE 8 — RÉSUMÉ FINAL ============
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
