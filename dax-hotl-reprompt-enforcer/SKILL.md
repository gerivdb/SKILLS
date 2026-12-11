---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_HOTL_REPROMPT_ENFORCER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-hotl-reprompt-enforcer/SKILL.md
path: dax-hotl-reprompt-enforcer
name: dax-hotl-reprompt-enforcer
description: "Maintient la relance sans HITL et le rappel de reponse/verification/relance entre les executions. Interdit toute cloture sans preuve de lecture de la reponse de l'interlocuteur."
trigger: dax_hotl_reprompt_enforcer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-hotl-reprompt-enforcer-001
timestamp: "2026-11-30T06:19:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-HOTL-REPROMPT-ENFORCER-001"
---

# dax-hotl-reprompt-enforcer

## Objectif

Maintenir la relance sans HITL (Human-On-The-Loop) et le rappel systématique de réponse/vérification/relance entre les exécutions. Interdit toute clôture sans preuve de lecture de la réponse de l'interlocuteur.

## Déclencheur

`dax_hotl_reprompt_enforcer` — à chaque fin de tour de boucle, pour imposer la lecture de la réponse avant toute nouvelle action.

## Prérequis

- Dernier message envoyé disponible
- Dernière réponse DOM lue (avec hash SHA-256 et UTC)

## GESTES (séquence atomique)

### GESTE-1 — Vérifier la preuve de lecture

Confirmer qu'un bloc de réponse a été lu dans le DOM (hash SHA-256 présent, horodatage UTC présent).

### GESTE-2 — Rappeler l'obligation de réponse/vérification/relance

Avant toute nouvelle action, afficher le rappel : « répondre, vérifier la réponse, relancer entre les exécutions ».

### GESTE-3 — Bloquer la clôture prématurée

Si aucune preuve de lecture n'est présente, bloquer toute déclaration de succès ou de « boucle fermée ».

## Règles d'or

- Interdiction de déclarer succès sans preuve de lecture
- Relance automatique du tour suivant sans copier-coller HITL (sauf blocage réel vérifié)
- Rappel explicite à chaque réponse de répondre, vérifier et relancer

## Preuve d'exécution

- Date/heure : 2026-11-30T06:19:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_HOTL_REPROMPT_ENFORCER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-hotl-reprompt-enforcer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-hotl-reprompt-enforcer/dax_hotl_reprompt_enforcer.py` |
