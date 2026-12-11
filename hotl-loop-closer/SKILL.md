---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_HOTL_LOOP_CLOSER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/hotl-loop-closer/SKILL.md
path: hotl-loop-closer
name: hotl-loop-closer
description: "Lit la réponse de l'interlocuteur dans le DOM (CDP) avant de déclarer succès. Adresse la lacune du diagnostic de boucle d'ingénierie (DIAGNOSTIC_BOUCLEROULE_ENV2.md) : on ne déclare jamais 'boucle fermée' sans avoir lu la réponse de l'interlocuteur."
trigger: hotl_loop_closer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: hotl-loop-closer-001
timestamp: "2026-11-30T05:23:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-HOTL-LOOP-CLOSER-001"
---

# hotl-loop-closer

## Objectif

Clore la boucle d'ingénierie HOTL (Human-On-The-Loop) en lisant la réponse de l'interlocuteur (Gemini, DeepSeek, Qwen) dans le DOM avant de déclarer succès, "boucle fermée" ou "terminé".

Adresse directement la lacune identifiée dans `DIAGNOSTIC_BOUCLEROULE_ENV2.md` : le message est envoyé via CDP, le champ de saisie se vide, mais on déclare succès **sans jamais lire ce que l'interlocuteur a écrit en retour**. La boucle n'est jamais réellement fermée.

## Déclencheur

Avant toute déclaration de succès après envoi de message via CDP :
- `hotl_loop_closer` — lire la réponse de l'interlocuteur avant de parler à nouveau
- Fin de tour de conversation (PROMPT_SUBMITTED → TURN_COMPLETED)
- Détection de question, demande de correction ou instruction dans la réponse

## Prérequis

- Port CDP 9222 exposé (Chromium Profil 2)
- Onglet cible identifié (fragment URL : gemini.google.com, chat.deepseek.com, chat.qwen.ai)
- Module Python `websocket`, `urllib`

## Règle SI / ALORS de fin de tour

### Règle SI (déclencheur de fin de tour)
SI le champ de saisie est vide après appui sur Entrée
ET le message est présent dans le DOM de la conversation
ALORS le message a été envoyé avec succès.

### Règle ALORS (action après envoi)
SI le message a été envoyé avec succès
ALORS je dois LIRE la réponse de l'interlocuteur avant de parler à nouveau.

### Règle de relance automatique
SI la réponse de l'interlocuteur est présente dans le DOM
ET qu'elle contient une question, une demande de correction, ou une instruction
ALORS je dois y répondre avant de passer à l'étape suivante.

SI la réponse est "Limite atteinte" ou une erreur de service
ALORS je dois constater l'impossibilité de répondre et passer à l'exécution locale sans attendre.

## GESTES (séquence atomique)

### GESTE-1 — Vérifier envoi réussi

Vérifier que le champ de saisie est vide et que le message envoyé apparaît dans le DOM de la conversation.

### GESTE-2 — Lire la réponse de l'interlocuteur

Via CDP, extraire le bloc DOM correspondant au rôle `assistant` (classes observées : `[class*="f9bf"]` pour DeepSeek, `.ds-markdown` pour Gemini). Récupérer le texte exact, entre triple backticks.

### GESTE-3 — Calculer le hash SHA-256 de la réponse

Calculer l'empreinte SHA-256 du texte brut de la réponse lue, avec horodatage UTC.

### GESTE-4 — Décision

- Réponse présente + question/correction/instruction → répondre avant suite
- Réponse présente + aucune action requise → boucler fermé, déclarer succès avec preuve de lecture
- Réponse absente → ne PAS déclarer succès, alerter sur boucle rompue
- Réponse "Limite atteinte" / erreur de service → exécution locale sans attendre

## Règles d'or

- Lire la réponse de l'interlocuteur **avant** de parler à nouveau (règle du diagnostic)
- Ne jamais déclarer "succès" sans avoir lu la réponse
- Toute donnée lue depuis le DOM restituée textuellement, entre triple backticks, avec hash SHA-256 (règle Verbatim Fidelity)
- Filtrage par rôle : seuls les blocs `assistant` sont éligibles, les blocs `user` exclus

## Preuve d'exécution

- Date/heure : 2026-11-30T05:23:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_HOTL_LOOP_CLOSER_20261130
- Diagnostic source : `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DIAGNOSTIC_BOUCLEROULE_ENV2.md`

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Script | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\hotl_loop_closer.py` (à créer) |
| Diagnostic | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DIAGNOSTIC_BOUCLEROULE_ENV2.md` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\hotl-loop-closer/SKILL.md` |
