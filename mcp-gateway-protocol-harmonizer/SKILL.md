---
type: SKILL
version: "1.1.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_MGPH_20261103
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-gateway-protocol-harmonizer/SKILL.md
---

# Skill - mcp-gateway-protocol-harmonizer

## Objectif

Harmoniser et garantir l'interopérabilité entre les clients MCP (qui utilisent le protocole JSON-RPC 2.0 sur HTTP avec les méthodes `initialize`, `tools/list`, `tools/call`) et le routeur de passerelle multi-transports du GATEWAY-MANAGER (gérant les backends sous-jacents en `stdio`, `http` ou `mcp` direct).

## Déclencheurs

- Réponses HTTP 400 (*Bad Request*) ou HTTP 501 (*Not Implemented*) lors de l'appel d'un client MCP sur `POST /mcp/{backend_id}`.
- Déclaration d'un nouveau backend MCP dans `config/mcp-servers.yaml` (ex: `jupyter-ai`, `filesystem`).
- Script de test client (ex: `test_jupyter_mcp.py`, KiloCode, Claude Code) échouant à lister les outils d'un backend enregistré.
- `tools/call` retournant `{"error":"","status":"error"}` sur un backend stdio (symptôme du bug asyncio corrigé v1.1.0).

## Entrées

- Configuration du backend (`config/mcp-servers.yaml` ou registre dynamique).
- Routeur FastAPI du serveur (`src/gateway_manager/server.py`).
- Routeur de transport stdio (`src/gateway_manager/stdio_client.py` — corrigé v1.1.0).

## Sorties

- Routage JSON-RPC 2.0 transparent pour tout backend quel que soit son type (`stdio`, `http`, `mcp`).
- Réponses conformes aux spécifications MCP 2024-11-05 (`protocolVersion`, `tools`, `content`).
- Processus stdio lancés sans fenêtre console visible (règle `win32-hidden-window-enforcement`).

## Règles Opérationnelles

### 1. Universalité de l'endpoint `/mcp/{backend_id}`

L'endpoint de passerelle `POST /mcp/{backend_id}` ne doit jamais rejeter arbitrairement une requête sous prétexte que le backend est de type `stdio` ou `http`. Il doit agir comme un pont de traduction :
- Si la méthode JSON-RPC est `initialize` : répondre avec les capacités serveur standard (`protocolVersion: 2024-11-05`, `capabilities: {tools: {}}`).
- Si la méthode JSON-RPC est `tools/list` : retourner la liste des outils déclarés du backend, formatés selon le schéma MCP (`name`, `description`, `inputSchema`).
- Si la méthode JSON-RPC est `tools/call` : extraire `params.name` et `params.arguments` et relayer l'appel au gestionnaire de transport adéquat (`stdio_router` ou client HTTP).

### 2. Gestion des backends stdio (v1.1.0)

Le `StdioMCPClient` a été réécrit pour résoudre un conflit de boucle d'événements asyncio dans le contexte uvicorn/FastAPI :
- `subprocess.Popen` remplace `asyncio.create_subprocess_exec` (évite le conflit de event loop).
- `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` sur Windows (pas de fenêtre console — règle `win32-hidden-window-enforcement`).
- Les opérations I/O bloquantes (`stdin.write`, `stdout.readline`, `stderr.read`, `process.wait`) s'exécutent via `loop.run_in_executor()` pour ne pas bloquer l'event loop uvicorn.
- Les erreurs détaillées (traceback complet) sont propagées dans les logs et la réponse JSON.

### 3. Validation par sonde synthétique

Toujours vérifier un endpoint proxy avec un payload JSON-RPC minimal avant de déclarer l'intégration fonctionnelle :
```python
payload = {"jsonrpc": "2.0", "method": "tools/list", "params": {}, "id": 1}
```

### 4. Gestion gracieuse des backends non encore démarrés

Si le processus sous-jacent (ex: proxy stdio Jupyter ou serveur upstream) n'est pas actif, le gateway doit retourner une liste d'outils configurés sans crasher et signaler l'état dans les logs.
