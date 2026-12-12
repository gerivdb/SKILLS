---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_CDP_TIMEOUT_HANDLER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-cdp-timeout-handler/SKILL.md
path: dax-cdp-timeout-handler
name: dax-cdp-timeout-handler
description: "Gerit les depassements de delai (greater than 10 s) sur HP Z600 (SSE4.2). Gere l'attente de reponse CDP avec un timeout borné et journalise chaque tentative."
trigger: dax_cdp_timeout_handler
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-cdp-timeout-handler-001
timestamp: "2026-11-30T06:20:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-CDP-TIMEOUT-HANDLER-001"
---

# dax-cdp-timeout-handler

## Objectif

Gérer les dépassements de délai (supérieur à 10 s) sur la station HP Z600 (dual Xeon E5620, SSE4.2). Gére l'attente de réponse CDP avec un timeout borné et journalise chaque tentative.

## Déclencheur

`dax_cdp_timeout_handler` — lors de toute attente de réponse CDP qui pourrait dépasser 10 secondes.

## Prérequis

- Port CDP 9222 exposé
- Python 3.x avec module `websocket`

## GESTES (séquence atomique)

### GESTE-1 — Définir le timeout borné

Délai maximum d'attente de réponse : 30 secondes, avec vérification toutes les 2 secondes.

### GESTE-2 — Journaliser chaque tentative

Enregistrer pour chaque tentative : heure de début, heure de fin, durée, statut (succès/échec/timeout).

### GESTE-3 — Décision en cas de timeout

- Réponse reçue avant timeout → poursuivre la boucle
- Timeout atteint → lever une erreur explicite, ne pas déclarer succès, journaliser la cause

## Règles d'or

- Délai envoi → lecture cible : < 10 s sur HP Z600
- Timeout absolu : 30 s
- Toute tentative doit être journalisée (UTC, durée, statut)
- Un timeout n'est jamais un succès

## Preuve d'exécution

- Date/heure : 2026-11-30T06:20:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_CDP_TIMEOUT_HANDLER_20261130
- Exemple validé : test chronométré, délai envoi→lecture 8781 ms (< 10 s), total 10138 ms

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-timeout-handler/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-cdp-timeout-handler/dax_cdp_timeout_handler.py` |
