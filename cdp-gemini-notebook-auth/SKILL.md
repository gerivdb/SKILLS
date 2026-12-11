---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_NOTEBOOK_AUTH_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-notebook-auth/SKILL.md
---

# Skill - cdp-gemini-notebook-auth

## Objectif

Gérer le dialogue d'autorisation Gemini Notebook ("Let Gemini use 'retrieve relevant chunks' from Gemini Notebook") en cliquant sur le bouton 'Autoriser' / 'Allow' pour permettre l'accès aux carnets NotebookLM et aux notes Keep.

## Déclencheur

Toute mention de : 'autoriser notebook gemini', 'clic autoriser notebook', 'dialogue notebook gemini', 'acceder notebook gemini'.

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte (`cdp-gemini-discover`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Sélecteur du bouton** : `button` ou `div[role="button"]` dont le texte contient 'autoriser', 'allow', 'accepter' ou 'ok'.

## Entrées

- `WS_URL` : URL WebSocket de la cible CDP
- Bibliothèques : `websockets`, `json`, `asyncio`

## Procédure

1. Se connecter en WebSocket à `WS_URL`
2. Évaluer le JS qui parcourt les boutons et clique sur celui dont le libellé contient 'autoriser'/'allow'/'accepter'/'ok'
3. Retourner `NOTEBOOK_AUTH_CLICKED` ou `NO_NOTEBOOK_AUTH_BUTTON`
4. Attendre 2 secondes après le clic pour laisser le dialogue se fermer

## Sortie

```
[NOTEBOOK AUTH] NOTEBOOK_AUTH_CLICKED
```

ou

```
[NOTEBOOK AUTH] NO_NOTEBOOK_AUTH_BUTTON
```

## Références

- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_NOTEBOOK_AUTH_20261124`

## Version

1.0.0
