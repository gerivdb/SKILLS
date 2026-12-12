---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_PROXY_V2_SEND_WEBSOCKET_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-proxy-v2-send-websocket/SKILL.md
---

# Skill - cdp-ext-proxy-v2-send-websocket

## Objectif

Envoyer un message via le WebSocket local de l'extension Proxy Synaptic DOM Bridge v2 (port 8796).

## Interface

- **Type** : API WebSocket locale
- **Endpoint** : `ws://localhost:8796`
- **Extension cible** : `chromium-proxy-v2` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-proxy-v2\)
- **Cible hôte** : `https://gemini.google.com/app/*` + `http://127.0.0.1:8796/*`

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Gemini
- `WS_LOCAL` : `ws://localhost:8796` (serveur ENV2)
- `MESSAGE` : message à envoyer via le WebSocket local

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du message envoyé
- Longueur du message
- URL de l'onglet Gemini
- Statut de l'envoi : `OK` / `ERROR`

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Gemini (port 9222)
2. Vérifier l'URL de l'onglet : `https://gemini.google.com/app/*`
3. Vérifier que le content script proxy-v2 est injecté
4. Ouvrir une connexion WebSocket vers `ws://localhost:8796` depuis le contexte de l'onglet
5. Envoyer le message
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **Le serveur local doit être démarré** : `ws://localhost:8796` doit être accessible

## M3-TREE-ADR

Référence : `chromium-proxy-v2/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_PROXY_V2_SEND_WEBSOCKET_20261124`

## Version

1.0.0
