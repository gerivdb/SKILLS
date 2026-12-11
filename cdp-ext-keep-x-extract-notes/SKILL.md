---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_KEEP_X_EXTRACT_NOTES_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-keep-x-extract-notes/SKILL.md
---

# Skill - cdp-ext-keep-x-extract-notes

## Objectif

Extraire les notes Google Keep via l'extension KEEP-X Bridge (content script content_keep.js), en utilisant l'API de lecture des notes Keep.

## Interface

- **Type** : Extraction de contenu DOM (content script)
- **Cible** : `https://keep.google.com/*`
- **Mécanisme** : Lecture des notes Keep via le content script de l'extension
- **Extension cible** : `chrome-ext-keep-x` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-keep-x\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Keep

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du contenu extrait
- Longueur du contenu
- URL de l'onglet Keep
- Liste des notes extraites : titre, contenu, date de création, date de modification

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Keep (port 9222)
2. Vérifier l'URL de l'onglet : `https://keep.google.com/*`
3. Extraire les notes via le content script content_keep.js
4. Formater le résultat en JSON
5. Calculer le hash SHA-256 et le timestamp UTC
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **Surface privée** : Keep nécessite authentification Google

## M3-TREE-ADR

Référence : `chrome-ext-keep-x/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_KEEP_X_EXTRACT_NOTES_20261124`

## Version

1.0.0
