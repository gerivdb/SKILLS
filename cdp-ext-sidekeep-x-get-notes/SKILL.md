---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_SIDEKEEP_X_GET_NOTES_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-sidekeep-x-get-notes/SKILL.md
---

# Skill - cdp-ext-sidekeep-x-get-notes

## Objectif

Récupérer les notes via l'extension Sidekeep-X (barre latérale souveraine pour Keep), en utilisant le sidePanel et les règles declarativeNetRequest.

## Interface

- **Type** : Extraction via sidePanel (content script + side panel)
- **Cible** : `https://keep.google.com/*`
- **Mécanisme** : Lecture des notes via le side panel Sidekeep-X
- **Extension cible** : `sidekeep-x` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\sidekeep-x\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Keep

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du contenu extrait
- Longueur du contenu
- URL de l'onglet Keep
- État du side panel : ouvert/fermé, règles declarativeNetRequest actives

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Keep (port 9222)
2. Vérifier l'URL de l'onglet : `https://keep.google.com/*`
3. Activer le side panel Sidekeep-X si nécessaire
4. Extraire les notes affichées dans le side panel
5. Calculer le hash SHA-256 et le timestamp UTC
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP
- **Surface privée** : Keep nécessite authentification Google

## M3-TREE-ADR

Référence : `sidekeep-x/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_SIDEKEEP_X_GET_NOTES_20261124`

## Version

1.0.0
