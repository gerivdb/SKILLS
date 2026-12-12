---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_DOM_BRIDGE_INJECT_PROMPT_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-dom-bridge-inject-prompt/SKILL.md
---

# Skill - cdp-ext-dom-bridge-inject-prompt

## Objectif

Injecter un prompt dans l'interface Gemini via l'extension Proxy Synaptic DOM Bridge (content script), en utilisant l'API postMessage `DOMBridgeAPI.injectPrompt()`.

## Interface

- **Type** : API postMessage (extension DOM Bridge)
- **Canal** : `window.postMessage({ source: 'dom-bridge-external', type: 'INJECT_PROMPT', payload: { prompt: ... } }, '*')`
- **Extension cible** : `chromium-dom-bridge` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-dom-bridge\)
- **Cible hôte** : `https://gemini.google.com/app/*`

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Gemini
- `PROMPT` : texte à injecter

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du texte injecté
- Longueur du prompt
- URL de l'onglet Gemini
- Statut de l'injection : `NOTEBOOK_AUTH_CLICKED` / `OK` / `ERROR`

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Gemini (port 9222)
2. Vérifier l'URL de l'onglet : `https://gemini.google.com/app/*`
3. Vérifier que `window.DOMBridgeAPI` est disponible
4. Appeler `window.DOMBridgeAPI.injectPrompt(prompt)` via Runtime.evaluate
5. Attendre 500ms (le content script clique automatiquement sur envoyer)
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **L'extension doit être chargée** : le content script doit être injecté dans l'onglet

## M3-TREE-ADR

Référence : `chromium-dom-bridge/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_DOM_BRIDGE_INJECT_PROMPT_20261124`

## Version

1.0.0
