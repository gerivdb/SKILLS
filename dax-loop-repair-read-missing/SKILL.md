---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIR_READ_MISSING_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repair-read-missing/SKILL.md
path: dax-loop-repair-read-missing
name: dax-loop-repair-read-missing
description: "Répare une boucle incomplète en relisant la réponse de l'interlocuteur dans le DOM quand un envoi a eu lieu sans lecture, et écrit une preuve de lecture associée (hash SHA-256 + UTC)."
trigger: dax_loop_repair_read_missing
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repair-read-missing-001
timestamp: "2026-11-30T06:35:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIR-READ-MISSING-001"
---

# dax-loop-repair-read-missing

## Objectif

Réparer une boucle d'ingénierie incomplète en relisant la réponse de l'interlocuteur dans le DOM quand un envoi de message a eu lieu sans lecture associée.

## Déclencheur

`dax_loop_repair_read_missing` — après détection d'une rupture par `dax-loop-rupture-detector`, pour relire la réponse manquante.

## Prérequis

- Chromium lancé avec CDP port 9222 sur ENV2
- Onglet cible ouvert
- Fichier de preuve d'envoi sans lecture associée

## GESTES (séquence atomique)

### GESTE-1 — Identifier la rupture

Localiser le fichier de preuve d'envoi sans fichier de lecture associé (même timestamp).

### GESTE-2 — Relire la réponse dans le DOM

Se reconnecter au CDP de l'onglet cible, extraire le dernier bloc de réponse dans le DOM, calculer hash SHA-256 + UTC.

### GESTE-3 — Écrire la preuve de lecture

Créer un fichier `*.read.proof.json` associé au fichier d'envoi, contenant : réponse lue, hash SHA-256, horodatage UTC, référence au fichier d'envoi source.

## Règles d'or

- Une réparation doit toujours produire une preuve (hash SHA-256 + UTC) ou échouer explicitement
- Ne jamais déclarer "réparé" sans preuve de lecture effective
- Le fichier de preuve de lecture doit être lié au fichier d'envoi source

## Preuve d'exécution

- Date/heure : 2026-11-30T06:35:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIR_READ_MISSING_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-read-missing/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-read-missing/dax_loop_repair_read_missing.py` |
