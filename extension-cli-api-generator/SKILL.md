---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXTENSION_CLI_API_GENERATOR_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/extension-cli-api-generator/SKILL.md
---

# Skill - extension-cli-api-generator

## Objectif

Générer automatiquement les skills canoniques pour chaque primitive d'extension Chromium, à partir d'une définition YAML. Élimine la rédaction manuelle répétitive et garantit la cohérence de l'architecture CLI/API.

## Déclencheur

Toute mention de : 'extension-cli-api-generator', 'générer skill extension', 'créer skill primitive', 'extension skill generator'.

## Entrée : définition YAML

```yaml
extension:
  name: "nom-extension"
  display_name: "Nom Affiché"
  description: "Description de l'extension"
  stratum: "L4-TOOLS"
  local_path: "D:\DO\WEB\TOOLS\...\extension\"
  interface_type: "CLI" | "API"
  interface_url: "http://127.0.0.1:PORT" | "ws://127.0.0.1:PORT" | "postMessage"
  authentification_requise: true | false
  type_auth: "Google Auth" | "GitHub Auth" | "aucun"
  
primitives:
  - name: "nom-primitive"
    display_name: "Nom de la primitive"
    description: "Description de la primitive"
    type: "command" | "endpoint"
    cli_command: "commande CLI" | null
    api_endpoint: "GET /endpoint" | null
    api_method: "GET" | "POST" | "PUT" | "DELETE" | null
    inputs:
      - nom: "param1"
        type: "string"
        required: true
    outputs:
      - "timestamp_utc"
      - "hash_sha256"
      - "longueur"
      - "url_verifiee"
    wal_reference: "WAL-0x243-..."
```

## Sortie

Pour chaque primitive définie, le generator produit un skill canonique dans :

```
D:\DO\WEB\TOOLS\SKILLS\cdp-ext-<nom_extension>-<primitive>/
  SKILL.md
  impl/cdp_ext_<nom_extension>_<primitive>.py
```

## Règles de génération

1. **Nom du skill** : `cdp-ext-<extension>-<primitive>` (kebab-case)
2. **IntentHash** : `0xSKILL_EXT_<EXTENSION>_<PRIMITIVE>_YYYYMMDD`
3. **WAL** : Référence WAL-0x243 pour traçabilité
4. **M3-TREE-ADR** : Chaque skill doit avoir son M3-TREE-ADR associé
5. **Preuve brute** : Chaque implémentation produit timestamp UTC, hash SHA-256, longueur, URL/endpoint

## Exemple de skill généré

```markdown
# Skill - cdp-ext-profile-manager-list-clones

## Objectif
Lister les clones Master-to-Clone via l'API HTTP :8244 de l'extension Profile Manager.

## Interface
- Type : API
- Endpoint : GET http://127.0.0.1:8244/api/clones
- Authentification : aucun (localhost)

## Entrées
- WS_URL : URL WebSocket CDP de l'onglet Profile Manager
- API_URL : http://127.0.0.1:8244/api/clones

## Sortie
- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL vérifiée
- Liste des clones avec leur statut
```

## IntentHash

`0xSKILL_EXTENSION_CLI_API_GENERATOR_20261124`

## Version

1.0.0
