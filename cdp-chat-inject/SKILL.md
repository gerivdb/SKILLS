---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_CHAT_INJECT_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-chat-inject/SKILL.md
---

# Skill - cdp-chat-inject

## Objectif

Injection d'un prompt texte dans la zone de saisie d'une interface de chat web (chat playground) via CDP natif (port 9222). Skill canonique pour l'étape d'injection du workflow chat playground.

## Déclencheur

Toute mention de : 'cdp-chat-inject', 'injecter prompt chat', 'écrire prompt gemini', 'écrire prompt deepseek', 'écrire prompt qwen', 'injection texte saisie chat'.

## URL cibles supportées

- `https://gemini.google.com/app/*` — sélecteur : `div[aria-label="Saisissez un prompt pour Gemini"]`, `rich-textarea div[contenteditable="true"]`, `.ql-editor`
- `https://chat.deepseek.com/*` — sélecteur : `textarea`, `div[contenteditable="true"]`
- `https://chat.qwen.ai/*` — sélecteur : `textarea.message-input-textarea`, `div[contenteditable="true"]`

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222.
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié.
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP (règle territoire Profil 2).
- **Pas de clic sur envoyer** : ce skill ne fait que l'injection. Le clic "Envoyer" appartient au skill `cdp-chat-send`.

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet chat
- `PROMPT` : texte à injecter
- `CHAT_TYPE` : `gemini` | `deepseek` | `qwen` | `auto` (détection par URL)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256 du texte injecté, longueur, URL vérifiée, sélecteur utilisé.
- État : `ok` / `no_input` / `error`.

## Procédure d'exécution

1. Se connecter en WebSocket CDP (`ws://127.0.0.1:9222/devtools/page/<id>`).
2. Vérifier `document.readyState === 'complete'`.
3. Détecter l'URL de l'onglet pour choisir le sélecteur d'entrée.
4. Injecter le texte via `textContent` + événements `input` et `change`.
5. Retourner la preuve brute.

## Références

- Skill lié : `cdp-chat-send` (clic sur le bouton envoyer)
- Skill lié : `cdp-chat-read` (lecture de la réponse)
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_CHAT_INJECT_20261124`

## Version

1.0.0
