---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXT_SHARD_OMNIVISION_LIST_SHARDS_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-shard-omnivision-list-shards/SKILL.md
---

# Skill - cdp-ext-shard-omnivision-list-shards

## Objectif

Lister les shards ENV6 (A-H) et leur statut via l'API HTTP locale de l'extension ENV6 Shard Omnivision (port 8243).

## Interface

- **Type** : API HTTP locale
- **Endpoint** : `GET http://127.0.0.1:8243/api/shards`
- **Méthode** : GET
- **Authentification** : aucun (localhost)
- **Extension cible** : `chrome-ext-shard-omnivision` (D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-shard-omnivision\)

## Entrées

- `WS_URL` : URL WebSocket CDP de l'onglet Omnivision
- `API_URL` : `http://127.0.0.1:8243/api/shards` (canonique, à utiliser tel quel)

## Sorties (preuve brute)

- Timestamp UTC
- Hash SHA-256 du corps de réponse
- Longueur de la réponse
- URL de l'API appelée
- État des shards ENV6 : nom (A-H), statut (ALLUMÉ/ÉTEINT), PID, port, uptime

## Procédure d'exécution

1. Se connecter en WebSocket CDP à l'onglet Omnivision (port 9222)
2. Vérifier l'URL de l'onglet : `http://127.0.0.1:8243/*`
3. Appeler `GET http://127.0.0.1:8243/api/shards` via fetch dans le contexte de l'onglet
4. Extraire le corps de réponse JSON
5. Calculer le hash SHA-256 et le timestamp UTC
6. Retourner la preuve brute

## Contraintes

- **Attach-only** : se connecter à une cible CDP déjà découverte sur le port 9222
- **Zéro script inline** : tout passe par ce skill canonique
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Vérification d'URL** : confirmer l'URL de l'onglet avant toute opération CDP

## M3-TREE-ADR

Référence : `chrome-ext-shard-omnivision/ADR/M3-TREE-ADR.md`

## IntentHash

`0xSKILL_EXT_SHARD_OMNIVISION_LIST_SHARDS_20261124`

## Version

1.0.0
