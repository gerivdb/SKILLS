---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_INJECT_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-inject/SKILL.md
---

# Skill - cdp-gemini-inject

## Objectif

Injecter un texte dans le champ de saisie d'une conversation Gemini ouverte via CDP natif (port 9222). Le texte est mis dans l'input mais n'est pas encore envoyé — c'est le rôle de `cdp-gemini-send`.

## Déclencheur

Toute mention de : 'injecter texte gemini', 'saisie input gemini', 'remplir champ gemini', 'écrire dans input gemini'.

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte (`cdp-gemini-discover`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Sélecteur d'input** : `div.ql-editor` (priorité), puis `textarea`, `[role="textbox"]`, `div[contenteditable="true"]`.
- **Déclenchement React** : dispatch `input` et `change` après modification pour activer le bouton d'envoi.

## Entrées

- `WS_URL` : URL WebSocket de la cible CDP (fourni par `cdp-gemini-discover`)
- `message` : texte à injecter
- Bibliothèques : `websockets`, `json`, `asyncio`

## Procédure

1. Se connecter en WebSocket à `WS_URL`
2. Évaluer le JS qui sélectionne l'input et y place le message
3. Dispatcher `input` et `change` pour notifier React
4. Retourner `TEXT_INJECTED_IN_INPUT` ou `NO_INPUT_FOUND`

## Sortie

```
[INJECTION] TEXT_INJECTED_IN_INPUT
```

ou

```
[ERREUR] Aucun champ de saisie trouvé.
```

## Références

- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_INJECT_20261124`

## Version

1.0.0
