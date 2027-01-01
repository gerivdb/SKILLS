---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSTDIO_CLIENT_ASYNCIO_FIX_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/gateway-manager-stdio-fix/SKILL.md
---

# Skill - gateway-manager-stdio-fix

## Objectif

Corriger le conflit de boucle d'événements asyncio dans `StdioMCPClient` qui empêchait `tools/call` de fonctionner sur les backends stdio via le gateway GATEWAY-MANAGER (port 9000).

## Problème

`tools/call` retournait `{"error":"","status":"error"}` pour tout backend stdio (ex: `filesystem`) invoqué via le gateway uvicorn/FastAPI. La cause racine était l'utilisation de `asyncio.create_subprocess_exec` directement dans le contexte asyncio de uvicorn, créant un conflit de event loop.

## Fichier corrigé

`${ECOS_ROOT}/L1-INFRA/GATEWAY-MANAGER/src/gateway_manager/stdio_client.py` (SHA-256: `90FE1B67EDC87EA71DA4D793D3B83F063B86FF59EFC8C3B46DA8C385084F2BC4`)

## Correction apportée

### 1. Remplacement de `asyncio.create_subprocess_exec` par `subprocess.Popen`

Le spawn du subprocess est maintenant fait via `subprocess.Popen` (synchrone) exécuté dans un executor (`loop.run_in_executor`), évitant tout conflit avec l'event loop uvicorn.

### 2. Pas de fenêtre console (règle `win32-hidden-window-enforcement`)

`subprocess.Popen` utilise `creationflags=CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` sur Windows, garantissant qu'aucune fenêtre console ne s'affiche.

### 3. I/O bloquante dans un executor

Toutes les opérations bloquantes (`stdin.write`, `stdout.readline`, `stderr.read`, `process.wait`) sont encapsulées dans des méthodes statiques synchrones et appelées via `loop.run_in_executor()`, préservant la réactivité de l'event loop asyncio.

### 4. Propagation détaillée des erreurs

Les exceptions sont capturées avec `traceback.format_exc()` et le traceback complet est inclus dans la réponse JSON et les logs, permettant un diagnostic précis.

## Tests validés

| Test | Endpoint | Résultat |
|------|----------|----------|
| `list_directory` sur `${ECOS_WEB}` | `POST /mcp/filesystem` (JSON-RPC) | ✅ Liste de dossiers retournée |
| `read_text_file` sur README.md | `POST /mcp/filesystem` (JSON-RPC) | ✅ Contenu du fichier retourné |
| `list_directory` sur `${DEVTOOLS_HUB}` | `POST /mcp/filesystem/filesystem/list_directory` | ✅ Liste de dossiers retournée |

## Règles associées

- `win32-hidden-window-enforcement` — pas de fenêtre console pour les sous-processus Windows
- `mcp-gateway-protocol-harmonizer` — routage JSON-RPC 2.0 transparent
- `mcp-stdio-multiplexer` — pool de processus stdio persistants
