---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_MCP_MESH_VAL_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-gateway-mesh-validator/SKILL.md
---

# Skill - mcp-gateway-mesh-validator

## Objectif

Valide les endpoints MCP Filesystem nouvellement débloqués via GATEWAY-MANAGER (port 9000). Vérifie que le routage JSON-RPC 2.0 fonctionne correctement entre Kilocode et le serveur filesystem stdio.

## Déclencheurs

- Modification de `config/mcp-servers.yaml` dans GATEWAY-MANAGER.
- Modification de `C:\Users\GG\.kilocode\mcp.json`.
- Échec d'un appel `tools/call` via le gateway MCP.
- Nouveau serveur MCP déclaré dans la configuration.

## Entrées

- Configuration `.mcp.json` de Kilocode et de GATEWAY-MANAGER.
- Fichier `config/mcp-servers.yaml` du gateway.
- Résultats des appels `tools/list` et `tools/call` sur `http://127.0.0.1:9000`.

## Sorties

- Entrée dans la table `mcp_servers` de DAX (server_name, backend_type, url, status, hash_sha256).
- Rapport de santé des endpoints MCP (`GET /health`, `GET /tools`, `POST /mcp/filesystem`).
- Alerte si le gateway ne répond pas sur le port 9000.

## Règles Opérationnelles

### 1. Règle de gouvernance MCP

Tout ajout/modification de serveur MCP doit passer par GATEWAY-MANAGER. Le `mcp.json` global de Kilocode ne doit pas être modifié manuellement sans justification tracée dans EVIDENCE.md (WAL 0x243).

### 2. Validation bout en bout

Chaque serveur MCP enregistré doit passer par une sonde synthétique :
```json
{"jsonrpc": "2.0", "method": "tools/list", "params": {}, "id": 1}
```
Si la sonde échoue, le serveur est marqué `inactif` dans DAX.

### 3. Pas de fenêtre console

Sur Windows, tout processus stdio MCP doit utiliser `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` (règle `win32-hidden-window-enforcement`).

## IntentHash

`0xSKILL_MCP_MESH_VAL_20261128`
