---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_DEEPSEEK_EXPORTER_GET_STATUS_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-deepseek-exporter-get-status/SKILL.md
---

# Skill - cdp-ext-deepseek-exporter-get-status

## Objectif

Récupérer le statut de l'extension DeepSeek Exporter (upstream) via son API HTTP locale.

## Interface

- **Type** : API HTTP locale
- **Endpoint** : `GET http://127.0.0.1:8810/api/export/status`
- **Méthode** : GET
- **Authentification** : aucun (localhost)
- **Extension cible** : `deepseek-exporter-upstream/chrome` (D:\DO\WEB\TOOLS\L6-WORK\deepseek-exporter-upstream\chrome\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet DeepSeek
- `API_URL` : `http://127.0.0.1:8810/api/export/status` (canonique, à utiliser tel quel)

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du corps de réponse
- Longueur de la réponse
- URL de l'API appelée
- État de l'exportateur DeepSeek : conversations exportées, formats (MD/JSON/TXT), derniers exports, erreurs

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet DeepSeek (port 9222)
2. Vérifier l'URL de l'onglet : `https://chat.deepseek.com/*`
3. Appeler `GET http://127.0.0.1:8810/api/export/status` via fetch dans le contexte de l'onglet
4. Extraire le corps de réponse JSON
5. Calculer le hash SHA-256 et le timestamp UTC
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP

## M3-TREE-ADR

Référence : `deepseek-exporter-upstream/chrome/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_DEEPSEEK_EXPORTER_GET_STATUS_20261124`

## Version

1.0.0
