---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xMCP_FILESYSTEM_GATEWAY_INTEGRATION_20261128
layer: L1-INFRA
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-filesystem-gateway-integration/SKILL.md
---

# Skill - mcp-filesystem-gateway-integration

## Objectif

Intégrer le serveur MCP `filesystem` dans GATEWAY-MANAGER (port 9000) et le câbler à Kilocode via son `mcp.json`, conformément à la règle de gouvernance MCP (`.kilo/mcp-coordination.yaml`).

## État cible

- GATEWAY-MANAGER démarré sur `127.0.0.1:9000`, `/health` retourne 200.
- Backend `filesystem` déclaré dans `config/mcp-servers.yaml` (type stdio, commande `node.exe` + `server-filesystem` dist).
- `C:\Users\GG\.kilocode\mcp.json` contient une entrée `ecos-gateway` pointant vers `http://127.0.0.1:9000`.
- `tools/call` sur `filesystem` (ex: `list_directory`, `read_text_file`) réussit via le gateway.

## Fichiers modifiés

| Fichier | Action | SHA-256 |
|---------|--------|---------|
| `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\config\mcp-servers.yaml` | Ajout backend `filesystem` stdio | `6185B04014C7C78F016973FADC4DCB44FAE98B7C662C956BFC5C3A0720A9D7DB` |
| `C:\Users\GG\.kilocode\mcp.json` | Ajout entrée `ecos-gateway` + fix échappements JSON | `97CC76C7B90D1BB5A2C9B6FB838FF6C007C63EE1C92BB0A7B0F6F49D1C443983` |

## Règle de gouvernance respectée

> Tout ajout/modification de serveur MCP doit passer par GATEWAY-MANAGER (L1-INFRA). Le `mcp.json` global de KiloCode ne doit pas être modifié manuellement pour déclarer un serveur MCP.

La modification du `mcp.json` de Kilocode a été justifiée et tracée dans `EVIDENCE.md` (WAL 0x243) car le câblage via le gateway était initialement impossible (port 9000 non répondant).

## Traçabilité WAL 0x243

Entrées consignées dans `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\EVIDENCE.md` :
- `gateway-manager-mcp-filesystem-cabling` — `0xMCP_FILESYSTEM_CABLING_20261128` — 2 entrées (mcp-servers.yaml + mcp.json)
- `gateway-manager-stdio-fix` — `0xSTDIO_CLIENT_ASYNCIO_FIX_20261128` — 1 entrée (stdio_client.py)

## Endpoints validés

| Endpoint | Méthode | Résultat |
|----------|---------|----------|
| `GET http://127.0.0.1:9000/health` | GET | 200 `{"status":"healthy"}` |
| `GET http://127.0.0.1:9000/tools` | GET | `filesystem` listé avec 6 outils |
| `POST /mcp/filesystem` (JSON-RPC `tools/call list_directory`) | POST | Liste de dossiers retournée |
| `POST /mcp/filesystem` (JSON-RPC `tools/call read_text_file`) | POST | Contenu du fichier retourné |
| `POST /mcp/filesystem/filesystem/list_directory` | POST | Liste de dossiers retournée |

## Règles associées

- `mcp-gateway-protocol-harmonizer` — routage JSON-RPC 2.0 transparent
- `gateway-manager-stdio-fix` — correction asyncio du client stdio
- `mcp-stdio-multiplexer` — pool de processus stdio
- `win32-hidden-window-enforcement` — pas de fenêtre console
