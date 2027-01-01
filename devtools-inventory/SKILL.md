---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_DEVTOOLS_INV_20261128
layer: L1-INFRA
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/devtools-inventory/SKILL.md
---

# Skill - devtools-inventory

## Objectif

Inventaire et gestion du repo DevTools (${DEVTOOLS_HUB}). Scanne les répertoires et fichiers clés de l'écosystème de développement central et les enregistre dans la table `devtools_inventory` de DAX.

## Déclencheur

- Modification structurelle dans ${DEVTOOLS_HUB} (ajout/suppression de répertoires ou scripts).
- Demande d'inventaire du hub DevTools pour synchronisation avec DAX.
- Vérification de cohérence entre le disque C (Outils) et le disque D (Écosystème).

## Entrées

- Chemin racine : `${DEVTOOLS_HUB}`
- Répertoires prioritaires : bin, scripts, agents, automation, bus, channels, chromium, CURX, data, DOCS, ecosystem-1, ECOSYSTEM-2, ego-lite, GOVERNANCE-HUB, logs, metrics, models, Modules, artifacts, backups, baselines, benchmarks, chat-logs
- Fichiers prioritaires : ecos.ps1, ecos-health.ps1, scripts .ps1 dans bin

## Sorties

- Table `devtools_inventory` de DAX peuplée (item_name, item_type, path, stratum, hash_sha256, size_bytes, last_modified_utc, description, status).
- Entrée WAL 0x243 dans `EVIDENCE.md` pour chaque réinventaire.

## Règles Opérationnelles

### 1. Inventaire idempotent

Chaque exécution vide et repeuple la table `devtools_inventory` pour garantir la cohérence avec l'état actuel du disque C.

### 2. Échantillonnage des scripts .ps1

Les 50 premiers scripts .ps1 du dossier `bin/` sont inventoriés individuellement avec leur hash SHA-256.

### 3. Stratège L1-INFRA

Tous les éléments DevTools sont classés sous la strate L1-INFRA (infrastructure transverse).

## Fichiers

| Fichier | Rôle |
|---------|------|
| `register_devtools_inventory.py` | Script d'inventaire DevTools → DAX |
| `SKILL.md` | Définition du rôle et des permissions |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## IntentHash

`0xSKILL_DEVTOOLS_INV_20261128`

## Permissions Accordées

- Lecture de `${DEVTOOLS_HUB}` et de ses sous-répertoires.
- Écriture dans la table `devtools_inventory` de `skills_database.db`.
- Écriture d'entrées WAL dans `EVIDENCE.md`.
