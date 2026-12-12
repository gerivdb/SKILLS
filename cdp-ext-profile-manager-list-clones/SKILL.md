---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_PROFILE_MANAGER_LIST_CLONES_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-profile-manager-list-clones/SKILL.md
---

# Skill - cdp-ext-profile-manager-list-clones

## Objectif

Lister les clones Master-to-Clone gérés par l'extension GERIVDB Profile Manager Cockpit via son API HTTP locale (port 8244).

## Interface

- **Type** : API HTTP locale
- **Endpoint** : `GET http://127.0.0.1:8244/api/clones`
- **Méthode** : GET
- **Authentification** : aucun (localhost)
- **Extension cible** : `chrome-ext-profile-manager` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-profile-manager\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Profile Manager
- `API_URL` : `http://127.0.0.1:8244/api/clones` (canonique, à utiliser tel quel)

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du corps de réponse
- Longueur de la réponse
- URL de l'API appelée
- Liste des clones avec : nom, statut, PID, working_dir, lock_file, log_file

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Profile Manager (port 9222)
2. Vérifier l'URL de l'onglet : `http://127.0.0.1:8244/*`
3. Appeler `GET http://127.0.0.1:8244/api/clones` via fetch dans le contexte de l'onglet
4. Extraire le corps de réponse JSON
5. Calculer le hash SHA-256 et le timestamp UTC
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP

## M3-TREE-ADR

Référence : `chrome-ext-profile-manager/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_PROFILE_MANAGER_LIST_CLONES_20261124`

## Version

1.0.0
