---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_MCP_YAML_VAL_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-yaml-validator/SKILL.md
---

# Skill - mcp-yaml-validator

## Objectif

Valider canoniquement les fichiers YAML de configuration MCP (ex: `config/mcp-servers.yaml` de GATEWAY-MANAGER) avant leur chargement par le gateway. Aucun fichier YAML invalide ne doit être accepté.

## Déclencheur

- Modification d'un fichier `*.yaml` dans le répertoire de configuration MCP.
- Démarrage de GATEWAY-MANAGER (hook de pré-validation).
- Demande manuelle de validation d'un fichier de configuration MCP.

## Entrées

- Chemin vers un fichier YAML de configuration MCP (ex: `config/mcp-servers.yaml`).
- Liste des champs obligatoires attendus (`name`, `command`, `args`, `env`).

## Sorties

- Code de retour 0 si le YAML est valide.
- Code de retour 1 avec détail JSON des erreurs si le YAML est invalide.
- Entrée WAL 0x243 dans `EVIDENCE.md` pour chaque validation.

## Règles Opérationnelles

### 1. Champs obligatoires

Chaque entrée backend dans le YAML doit contenir :
- `name` (string non vide)
- `command` (string non vide ou liste non vide)
- `args` (liste, peut être vide)
- `env` (dictionnaire, peut être vide)

### 2. Structure attendue

```yaml
backends:
  filesystem:
    description: "..."
    enabled: true
    type: stdio
    command: ["node", "server.js"]
    args: []
    env: {}
    servers:
      filesystem:
        name: "MCP Filesystem"
        type: stdio
        status: active
        capabilities: [tools, resources]
        tools: [read, write, list]
```

### 3. Rejet préventif

Si le YAML ne passe pas la validation, GATEWAY-MANAGER doit refuser de démarrer ou de charger la configuration.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `validate_mcp_config.py` | Script de validation YAML MCP |
| `SKILL.md` | Définition du rôle et des permissions |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## IntentHash

`0xSKILL_MCP_YAML_VAL_20261128`

## Permissions Accordées

- Lecture des fichiers `*.yaml` dans `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\config\`.
- Écriture d'entrées WAL dans `EVIDENCE.md`.
