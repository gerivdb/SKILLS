---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_CHAT_SEND_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-chat-send/SKILL.md
---

# Skill - cdp-chat-send

## Objectif

Cliquer sur le bouton "Envoyer" d'une interface de chat web (chat playground) via CDP natif (port 9222). Skill canonique pour l'étape d'envoi du workflow chat playground.

## Déclencheur

Toute mention de : 'cdp-chat-send', 'cliquer envoyer chat', 'clic bouton envoyer gemini', 'clic bouton envoyer deepseek', 'clic bouton envoyer qwen', 'submit prompt chat'.

## URL cibles supportées

- `https://gemini.google.com/app/*` — sélecteur : `button[aria-label="Envoyer un message"]`
- `https://chat.deepseek.com/*` — sélecteur : bouton envoyer (à détecter empiriquement)
- `https://chat.qwen.ai/*` — sélecteur : bouton envoyer (à détecter empiriquement)

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222.
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié.
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP.
- **Prérequis** : le skill `cdp-chat-inject` doit avoir été exécuté avant (zone de saisie remplie).
- **Détection dynamique** : si le sélecteur statique ne matche pas, scanner tous les boutons visibles et non désactivés pour trouver celui contenant "envoyer" / "send" ou un icône d'envoi.

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet chat
- `CHAT_TYPE` : `gemini` | `deepseek` | `qwen` | `auto`
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL vérifiée, sélecteur utilisé, état du clic (`ok` / `no_btn` / `disabled` / `error`).
- Si `ok` : le message est envoyé, la génération commence.

## Procédure d'exécution

1. Se connecter en WebSocket CDP.
2. Vérifier l'URL de l'onglet.
3. Essayer le sélecteur statique connu pour le chat type.
4. Si échec : scanner dynamiquement les boutons visibles non désactivés.
5. Cliquer sur le bouton trouvé.
6. Retourner la preuve brute.

## Références

- Skill lié : `cdp-chat-inject` (injection du texte avant envoi)
- Skill lié : `cdp-chat-read` (lecture de la réponse après envoi)
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_CHAT_SEND_20261124`

## Version

1.0.0
