---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_ENV6_BRIDGE_INJECT_PROMPT_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-env6-bridge-inject-prompt/SKILL.md
---

# Skill - cdp-ext-env6-bridge-inject-prompt

## Objectif

Injecter un prompt dans une conversation DeepSeek via l'extension ENV6 Bridge (content script content_deepseek.js), en utilisant l'injection multi-shard.

## Interface

- **Type** : Injection de contenu DOM (content script)
- **Cible** : `https://chat.deepseek.com/a/chat/s/*`
- **Mécanisme** : Injection directe de texte dans la zone de saisie DeepSeek via le content script de l'extension
- **Extension cible** : `chrome-ext-env6-bridge` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-env6-bridge\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet DeepSeek
- `PROMPT` : texte à injecter

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du texte injecté
- Longueur du prompt
- URL de l'onglet DeepSeek
- Statut de l'injection : `OK` / `ERROR`

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet DeepSeek (port 9222)
2. Vérifier l'URL de l'onglet : `https://chat.deepseek.com/a/chat/s/*`
3. Injecter le texte dans la zone de saisie via Runtime.evaluate
4. Détecter le bouton envoyer et cliquer
5. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **Surface privée** : DeepSeek nécessite authentification (Google/GitHub)

## M3-TREE-ADR

Référence : `chrome-ext-env6-bridge/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_ENV6_BRIDGE_INJECT_PROMPT_20261124`

## Version

1.0.0
