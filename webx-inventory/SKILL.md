---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_WEBX_INV_20261128
layer: L1-INFRA
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/webx-inventory/SKILL.md
---

# Skill - webx-inventory

## Objectif

Inventaire et documentation de l'absence du repo WEBX. WEBX n'existe pas en tant que repo eigenständique dans l'écosystème ENV2. Cette compétence documente l'absence et les références historiques trouvées (ex: `webxr.js` dans `.TRASH`).

## Déclencheur

- Recherche d'un repo WEBX dans l'écosystème.
- Demande d'inventaire des références WEBX historiques.
- Vérification avant création d'un nouveau repo WEBX.

## Entrées

- Chemin recherché : `${ECOS_WEB}/WEBX` (n'existe pas)
- Références historiques : fichiers `webxr.js` dans `.TRASH`

## Sorties

- Table `webx_inventory` de DAX peuplée (item_name, item_type, path, hash_sha256, size_bytes, last_modified_utc, description, status, repo_exists).
- Entrée WAL 0x243 dans `EVIDENCE.md` pour chaque réinventaire.

## Règles Opérationnelles

### 1. Repo inexistant documenté

L'absence de WEBX est explicitement enregistrée avec `repo_exists = 0` dans la table `webx_inventory`.

### 2. Références historiques

Les fichiers faisant référence à WEBX (ex: `webxr.js` dans `.TRASH`) sont inventoriés comme éléments archivés, pas comme un repo actif.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `register_webx_inventory.py` | Script d'inventaire WEBX → DAX |
| `SKILL.md` | Définition du rôle et des permissions |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## IntentHash

`0xSKILL_WEBX_INV_20261128`

## Permissions Accordées

- Lecture de `${ECOS_WEB}` et de ses sous-répertoires (recherche de références WEBX).
- Écriture dans la table `webx_inventory` de `skills_database.db`.
- Écriture d'entrées WAL dans `EVIDENCE.md`.
