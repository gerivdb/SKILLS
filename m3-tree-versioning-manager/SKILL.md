---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_M3_TREE_VER_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/m3-tree-versioning-manager/SKILL.md
---

# Skill - m3-tree-versioning-manager

## Objectif

Gère la cohérence des versions entre les branches M3 (DEEP-X, GEM-X, QWX, Sidekeep-X). Garantit qu'une modification dans une branche est synchronisée avec le tronc `M3SynapticBridge` et propagée aux autres branches selon le schéma de compatibilité.

## Déclencheurs

- Publication d'une nouvelle version d'une extension M3 (ex: GEM-X v2.0.0).
- Détection d'une dérive de version entre branches (ex: DEEP-X v0.4.4 vs GEM-X v2.0.0).
- Demande de synchronisation forcée entre le tronc et une branche spécifique.

## Entrées

- Version déclarée dans chaque `manifest.json` de branche.
- Contrat `M3SynapticBridge v1.0.0-M3` (tronc commun).
- Matrice de compatibilité inter-provider.

## Sorties

- Entrée dans la table `m3_branches` de DAX (branch_id, tree_id, branch_type, created_utc).
- Rapport de divergence si versions incompatibles.
- Proposition de merge ou de rétroversion.

## Règles Opérationnelles

### 1. Un tronc, plusieurs branches

Le tronc `ENV3-M3-CORE` définit le contrat immuable. Chaque branche (DEEP-X, GEM-X, QWX, Sidekeep-X) doit respecter l'interface `window.SynapticBridge` telle que déclarée dans le tronc.

### 2. Validation de compatibilité

Avant toute publication de version, le skill vérifie que la branche est compatible avec le tronc actuel. Si incompatibilité, la publication est bloquée avec code `BRANCH_INCOMPATIBLE`.

### 3. Traçabilité WAL

Chaque changement de version génère une entrée WAL 0x243 avec hash SHA-256 du fichier `manifest.json` modifié.

## IntentHash

`0xSKILL_M3_TREE_VER_20261128`
