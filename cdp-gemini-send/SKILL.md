---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_SEND_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-send/SKILL.md
---

# Skill - cdp-gemini-send

## Objectif

Valider l'envoi d'un message injecté dans Gemini en cliquant sur le bouton d'envoi (send) de l'interface. Cette étape est indispensable : sans elle, le texte reste dans l'input sans être transmis (problème observé : "texte posé sur le paillasson").

## Déclencheur

Toute mention de : 'envoyer message gemini', 'clic bouton send gemini', 'valider envoi gemini', 'soumettre input gemini'.

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte (`cdp-gemini-discover`).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Sélecteur du bouton send** : `button` ou `div[role="button"]` dont l'aria-label, title ou texte contient 'send' ou 'envoyer'.
- **Bouton non désactivé** : vérifier que `!b.disabled` avant le clic.

## Entrées

- `WS_URL` : URL WebSocket de la cible CDP
- Bibliothèques : `websockets`, `json`, `asyncio`

## Procédure

1. Se connecter en WebSocket à `WS_URL`
2. Évaluer le JS qui parcourt les boutons et clique sur celui dont le libellé contient 'send'/'envoyer'
3. Retourner `SEND_BUTTON_CLICKED` ou `NO_SEND_BUTTON`

## Sortie

```
[ENVOI] SEND_BUTTON_CLICKED
```

ou

```
[ATTENTION] Aucun bouton d'envoi trouvé
```

## Références

- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_SEND_20261124`

## Version

1.0.0
