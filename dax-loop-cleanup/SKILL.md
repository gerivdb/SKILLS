---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_CLEANUP_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-cleanup/SKILL.md
path: dax-loop-cleanup
name: dax-loop-cleanup
description: "Nettoie les fichiers de preuve de test dès qu'un essai est validé, pour éviter l'accumulation de fichiers orphelins."
trigger: dax_loop_cleanup
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-cleanup-001
timestamp: "2026-11-30T06:46:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-CLEANUP-001"
---

# dax-loop-cleanup

## Objectif

Nettoyer les fichiers de preuve de test dès qu'un essai est validé, pour éviter l'accumulation de fichiers orphelins dans `dax_captures/`.

## Déclencheur

`dax_loop_cleanup` — après validation d'un essai de boucle, pour nettoyer les fichiers temporaires.

## Prérequis

- Répertoire `dax_captures/` accessible en écriture

## GESTE (séquence atomique)

### GESTE-1 — Nettoyer les fichiers orphelins

Supprimer les fichiers de preuve temporaires des essais validés, en conservant uniquement les preuves finales.

## Règles d'or

- Les preuves finales doivent être conservées
- Les fichiers temporaires des essais intermédiaires doivent être nettoyés
- Le nettoyage doit être journalisé

## Preuve d'exécution

- Date/heure : 2026-11-30T06:46:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_CLEANUP_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cleanup/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cleanup/dax_loop_cleanup.py` |
