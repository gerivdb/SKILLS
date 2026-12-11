---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_MESSAGE_DIVERSIFIER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-message-diversifier/SKILL.md
path: dax-loop-message-diversifier
name: dax-loop-message-diversifier
description: "Force la variation du message si aucune réponse n'a été reçue, pour éviter l'envoi répétitif identique."
trigger: dax_loop_message_diversifier
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-message-diversifier-001
timestamp: "2026-11-30T06:39:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-MESSAGE-DIVERSIFIER-001"
---

# dax-loop-message-diversifier

## Objectif

Forcer la variation du message si aucune réponse n'a été reçue, pour éviter l'envoi répétitif identique dans une boucle d'ingénierie.

## Déclencheur

`dax_loop_message_diversifier` — avant tout renvoi de message après un envoi sans réponse.

## Prérequis

- Dernier message envoyé disponible
- Contexte de la conversation en cours

## GESTE (séquence atomique)

### GESTE-1 — Diversifier le message

Si aucune réponse n'a été reçue après un envoi, modifier le message (ajouter un suffixe de contexte, reformuler, ou ajouter une mention de relance) avant tout renvoi.

## Règles d'or

- Jamais renvoyer le même message identique sans réponse
- La diversification doit être identifiable (suffixe ou reformulation)
- Chaque tentative de diversification doit être journalisée

## Preuve d'exécution

- Date/heure : 2026-11-30T06:39:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_MESSAGE_DIVERSIFIER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-message-diversifier/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-message-diversifier/dax_loop_message_diversifier.py` |
