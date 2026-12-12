---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_CTULU_INV_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/ctulu-inventory/SKILL.md
---

# Skill - ctulu-inventory

## Objectif

Inventaire du repo CTULU (D:\DO\WEB\TOOLS\CTULU). CTULU est essentiellement un repo shell (coquille vide) contenant uniquement un répertoire `.githooks`. Cet inventaire documente l'état actuel pour traçabilité dans DAX.

## Déclencheur

- Modification structurelle dans D:\DO\WEB\TOOLS\CTULU.
- Demande d'inventaire du repo CTULU pour synchronisation avec DAX.
- Vérification de l'état du repo CTULU avant intégration dans l'architecture M3.

## Entrées

- Chemin racine : `D:\DO\WEB\TOOLS\CTULU`
- Contenu actuel : répertoire `.githooks` uniquement

## Sorties

- Table `ctulu_inventory` de DAX peuplée (item_name, item_type, path, hash_sha256, size_bytes, last_modified_utc, description, status).
- Entrée WAL 0x243 dans `EVIDENCE.md` pour chaque réinventaire.

## Règles Opérationnelles

### 1. Inventaire idempotent

Chaque exécution vide et repeuple la table `ctulu_inventory` pour garantir la cohérence avec l'état actuel du disque D.

### 2. Repo shell documenté

L'absence de code dans CTULU est documentée comme un état attendu (coquille d'orchestrateur M3 en attente d'implémentation).

## Fichiers

| Fichier | Rôle |
|---------|------|
| `register_ctulu_inventory.py` | Script d'inventaire CTULU → DAX |
| `SKILL.md` | Définition du rôle et des permissions |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## IntentHash

`0xSKILL_CTULU_INV_20261128`

## Permissions Accordées

- Lecture de `D:\DO\WEB\TOOLS\CTULU`.
- Écriture dans la table `ctulu_inventory` de `skills_database.db`.
- Écriture d'entrées WAL dans `EVIDENCE.md`.
