---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_CHAT_READ_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-chat-read/SKILL.md
---

# Skill - cdp-chat-read

## Objectif

Lire la réponse d'une interface de chat web (chat playground) via CDP natif (port 9222). Skill canonique pour l'étape de lecture/extraction du workflow chat playground.

## Déclencheur

Toute mention de : 'cdp-chat-read', 'lire réponse chat', 'extraire texte réponse gemini', 'extraire réponse deepseek', 'extraire réponse qwen', 'lecture DOM réponse chat'.

## URL cibles supportées

- `https://gemini.google.com/app/*` — sélecteurs : `model-response`, `.markdown-main-panel`, `.model-response-text`
- `https://chat.deepseek.com/*` — sélecteurs : `[class*="message"]`, `[class*="response"]`, `[class*="markdown"]`
- `https://chat.qwen.ai/*` — sélecteurs : `[class*="message"]`, `[class*="response"]`, `[class*="markdown"]`

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222.
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié.
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP.
- **Polling** : attendre que la réponse soit complète (stabilité de la longueur du texte sur plusieurs polls).
- **Filtrage des bannières** : ignorer `section.gem-banner-container` et autres dialogues d'autorisation.
- **Preuve brute** : timestamp UTC, hash SHA-256 du texte extrait, longueur, URL vérifiée.

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet chat
- `CHAT_TYPE` : `gemini` | `deepseek` | `qwen` | `auto`
- `TIMEOUT_SEC` : durée maximale d'attente (défaut 60)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256 du texte brut, longueur, URL vérifiée, sélecteur utilisé, nombre de model-response trouvés.
- Texte brut complet de la dernière réponse.

## Procédure d'exécution

1. Se connecter en WebSocket CDP.
2. Vérifier l'URL de l'onglet.
3. Poll le DOM pour détecter les conteneurs de réponse.
4. Attendre la stabilité (longueur inchangée sur 2 polls consécutifs).
5. Extraire le texte brut du dernier conteneur de réponse.
6. Retourner la preuve brute.

## Références

- Skill lié : `cdp-chat-inject` (injection du texte avant)
- Skill lié : `cdp-chat-send` (clic envoyer avant)
- Règle territoire : `chromium-profile2-territory-respect.md`
- Règle DOM empiricism : interdiction de supposer un sélecteur sans preuve CDP (`rule-dom-empiricism.md`)

## IntentHash

`0xSKILL_CDP_CHAT_READ_20261124`

## Version

1.0.0
