---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIR_AUTO_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repair-auto/SKILL.md
path: dax-loop-repair-auto
name: dax-loop-repair-auto
description: "Réparation automatique en chaîne de toutes les ruptures de boucle détectées dans un dossier de captures. Relit chaque réponse manquante, écrit une preuve de lecture associée (hash SHA-256 + UTC) pour chaque rupture."
trigger: dax_loop_repair_auto
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repair-auto-001
timestamp: "2026-11-30T06:37:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIR-AUTO-001"
---

# dax-loop-repair-auto

## Objectif

Réparer automatiquement en chaîne toutes les ruptures de boucle détectées dans un dossier de captures. Pour chaque envoi sans lecture associée, le skill relit la réponse de l'interlocuteur dans le DOM, calcule le hash SHA-256 et l'horodatage UTC, et écrit un fichier de preuve de lecture lié au fichier d'envoi source.

## Déclencheur

`dax_loop_repair_auto` — réparation en chaîne après détection de ruptures par `dax-loop-rupture-detector`.

## Prérequis

- Chromium lancé avec CDP port 9222 sur ENV2
- Onglet cible ouvert
- Fichiers de preuve dans `dax_captures/`

## GESTES (séquence atomique)

### GESTE-1 — Scanner toutes les ruptures

Lister tous les fichiers de preuve d'envoi sans fichier de lecture associé.

### GESTE-2 — Réparer chaque rupture

Pour chaque rupture : se reconnecter au CDP, relire la dernière réponse dans le DOM, calculer hash SHA-256 + UTC, écrire le fichier `*.read.proof.json` associé.

### GESTE-3 — Rapport de réparation

Produire un rapport listant : fichiers scannés, réparés, déjà réparés (skippés), échecs, avec horodatage UTC pour chaque réparation.

## Règles d'or

- Chaque réparation doit produire une preuve (hash SHA-256 + UTC) ou échouer explicitement
- Les fichiers déjà réparés sont skippés (pas de doublon)
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:37:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIR_AUTO_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-auto/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-auto/dax_loop_repair_auto.py` |
