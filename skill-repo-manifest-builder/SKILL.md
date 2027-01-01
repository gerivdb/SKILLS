---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-03"
intent_hash: 0xSKILL_REPO_MANIFEST_BUILDER_20261203
layer: L4-TOOLS
stratum: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: L4-TOOLS/SKILLS/skill-repo-manifest-builder/SKILL.md
path: skill-repo-manifest-builder
name: skill-repo-manifest-builder
description: "Construit le manifeste d'un gros dossier (ex. ${DEVTOOLS_HUB}) en lecture seule : dossiers racines, types de fichiers dominants, hash SHA-256 du manifeste. Aucune modification de fichier."
trigger: repo_manifest_build
anti_triggers: []
gericode_version: "1.0"
shard_id: G
turn_counter: 1
uuid: skill-repo-manifest-builder-001
timestamp: "2026-12-03T00:00:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-REPO-MANIFEST-BUILDER-001"
---

# skill-repo-manifest-builder — Constructeur de manifeste de gros dossier

## Objectif

Construire un manifeste complet et déterministe d'un gros dossier (ex. `${DEVTOOLS_HUB}`) en **lecture seule** : liste des dossiers racines, types de fichiers dominants, hash SHA-256 du manifeste. Aucune modification, déplacement ou suppression de fichier n'est effectuée.

## Déclencheur

`repo_manifest_build` — demande de construction de manifeste pour un gros dossier cible.

## Prérequis

- Le chemin cible est fourni explicitement (règle `explicit-path-compliance`).
- Le chemin existe sur le filesystem (vérification `Test-Path`).
- Le mode est lecture seule (aucune écriture sur le dossier cible).

## GESTE (séquence atomique)

### GESTE-1 — Preflight du chemin

Vérifier que le chemin fourni correspond exactement à l'instruction utilisateur et existe physiquement.

### GESTE-2 — Scan des dossiers racines

Lister tous les dossiers à la racine du cible (depth 1 uniquement) sans récursion.

### GESTE-3 — Détection des types de fichiers dominants

Pour chaque dossier racine, compter les extensions de fichiers dominantes (échantillon depth 2 pour éviter la surcharge).

### GESTE-4 — Calcul du hash SHA-256 du manifeste

Concaténer les métadonnées du manifeste et calculer le hash SHA-256.

### GESTE-5 — Rapport de sortie

Produire un rapport JSON avec : `target`, `depth`, `root_folders`, `dominant_extensions`, `manifest_sha256`, `utc`, `exit_code`.

## Règles d'or

- **Zéro modification** : aucun `Move-Item`, `Remove-Item`, `Set-Content` sur le dossier cible.
- **Logging** : `logging.getLogger(__name__)`, pas de `print()`.
- **IntentHash** : présent en frontmatter (0xSKILL_REPO_MANIFEST_BUILDER_20261203).
- **Preuve fraîche** : `exit_code`, `sha256`, `utc` dans le rapport (contrat GEN-084/085).

## Preuve d'exécution

Rapport JSON de sortie avec :
- `target`: chemin absolu du dossier cible
- `manifest_sha256`: hash SHA-256 du manifeste
- `utc`: horodatage ISO-8601
- `exit_code`: 0 si succès, 1 si échec

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `${ECOS_ROOT}/L4-TOOLS/SKILLS/skill-repo-manifest-builder/SKILL.md` |
| Script | `${ECOS_ROOT}/L4-TOOLS/SKILLS/skill-repo-manifest-builder/build_manifest.py` |
