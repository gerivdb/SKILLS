---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_PERSISTENT_QUEUE_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-persistent-queue/SKILL.md
path: dax-loop-persistent-queue
name: dax-loop-persistent-queue
description: "File locale persistante horodatée UTC pour reprendre proprement une tâche interrompue sans HITL. Chaque entrée est journalisée avec identifiant de tâche, statut, horodatage UTC, hash SHA-256 et étape courante."
trigger: dax_loop_persistent_queue
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-persistent-queue-001
timestamp: "2026-11-30T17:28:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-PERSISTENT-QUEUE-001"
---

# dax-loop-persistent-queue

## Objectif

Fournir une file locale persistante horodatée UTC permettant de reprendre proprement une tâche interrompue sans HITL. Chaque entrée est journalisée avec : identifiant de tâche, statut, horodatage UTC, hash SHA-256 du contenu et étape courante.

## Déclencheur

`dax_loop_persistent_queue` — gestion de la file de tâches persistante pour la reprise sans HITL.

## Prérequis

- Répertoire `dax_captures/` accessible en écriture sur ENV2

## GESTE (séquence atomique)

### GESTE-1 — Enfile une tâche

Ajoute une entrée dans le fichier `dax_captures/task_queue.jsonl` avec :
- `task_id` : identifiant unique de la tâche
- `contenu` : description de la tâche
- `statut` : `en_cours`
- `horodatage_utc` : ISO-8601
- `hash_sha256` : empreinte du contenu

### GESTE-2 — Reprend une tâche

Marque une tâche en cours comme `en_cours_repris` avec un nouvel horodatage UTC de reprise.

### GESTE-3 — Consulte le statut

Affiche le statut actuel d'une tâche (en_cours, en_cours_repris, termine).

### GESTE-4 — Marque terminée

Marque une tâche comme `termine` avec un horodatage de fin UTC.

## Règles d'or

- Chaque entrée est horodatée en UTC (ISO-8601)
- Chaque entrée possède un hash SHA-256 de son contenu
- Le fichier de file est en format JSONL (append-only)
- Aucune suppression d'entrée historique

## Preuve d'exécution

- Date/heure : 2026-11-30T17:28:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_PERSISTENT_QUEUE_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-persistent-queue/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_loop_persistent_queue.py` |
