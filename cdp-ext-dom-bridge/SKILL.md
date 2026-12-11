---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_DOM_BRIDGE_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-dom-bridge/SKILL.md
---

# Skill - cdp-ext-dom-bridge

## Objectif

Reference et documente l'extension Chromium **Proxy Synaptic DOM Bridge - Gemini** (manifest v3). Permet l'injection de prompts, l'extraction de réponses et la traçabilité WAL 0x243 entre l'interface Gemini et l'essaim ENV2/ENV3.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-dom-bridge\`
- Cible hôte : `https://gemini.google.com/app/*`
- Port local associé : aucun (pas de background service worker dans v1)

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | Proxy Synaptic DOM Bridge - Gemini |
| Version | 1.0.0 |
| Manifest version | 3 |
| Permissions | activeTab, scripting, storage |
| Host permissions | https://gemini.google.com/* |
| Content script | content.js + styles.css sur gemini.google.com/app/* |
| Background | Aucun (v1) |

## Declencheur

Toute mention de : 'dom-bridge gemini', 'extension dom bridge', 'injection prompt gemini', 'extraction reponse gemini', 'wal 0x243'.

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur `https://gemini.google.com/app/*` (port 9222).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié.
- **Injection via postMessage** : le content script écoute les messages `dom-bridge-external` de type `INJECT_PROMPT`.
- **Sélecteurs cibles** : inputBox `div[aria-label="Saisissez un prompt pour Gemini"]`, sendButton `button[aria-label="Envoyer un message"]`, réponses via `model-response` / `.markdown-main-panel`.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Gemini
- `PROMPT` : texte à injecter
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256 de la réponse extraite, longueur, URL verifiée.
- État du pont via `window.__bridgeState` (generating, lastResponse, cycle, ready).

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-dom-bridge\`
- Content script : `content.js`
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_EXT_DOM_BRIDGE_20261124`

## Version

1.0.0
