---
type: SKILL
version: "1.1.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_MSM_20261103
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-stdio-multiplexer/SKILL.md
---

# Skill - mcp-stdio-multiplexer

## Objectif

Pool et réutilise les processus stdio MCP persistants sans saturer la table des descripteurs sous Windows. Garantit une gestion efficace des connexions stdio entre le gateway et les backends MCP, sans ouvrir de fenêtre console visible.

## Déclencheur

- Ouverture d'un nouveau processus stdio MCP pour un backend.
- Saturation de la table des descripteurs de fichiers sous Windows.
- Processus stdio MCP orphelins qui consomment des ressources.
- `tools/call` retournant `{"error":"","status":"error"}` sur un backend stdio (conflit asyncio résolu v1.1.0).

## Entrées

- Identifiant du backend MCP (ex: `jupyter-ai`, `filesystem`).
- Chemin vers l'exécutable stdio MCP.
- Paramètres de lancement du processus.

## Sorties

- Processus stdio MCP réutilisé depuis le pool, ou nouveau processus créé.
- Rapport d'utilisation des descripteurs de fichiers.
- Code retour 0 si processus disponible, 1 si échec de création, 2 si pool plein.

## Règles Opérationnelles

### 1. Pool de processus persistants

Les processus stdio MCP sont maintenus dans un pool et réutilisés pour plusieurs requêtes, évitant la surcharge de création/destruction.

### 2. Pas de fenêtre console (règle win32-hidden-window-enforcement)

Tout processus stdio lancé sur Windows doit utiliser `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` via `subprocess.Popen` (jamais `asyncio.create_subprocess_exec` seul dans un contexte uvicorn).

### 3. Limite de descripteurs sous Windows

Le nombre de processus simultanés est limité pour ne pas saturer la table des descripteurs de fichiers Windows (par défaut : 10 processus concurrents).

### 4. Exécution I/O dans un executor

Les opérations bloquantes (`stdin.write`, `stdout.readline`, `stderr.read`, `process.wait`) s'exécutent via `loop.run_in_executor()` pour éviter de bloquer l'event loop asyncio du gateway.

### 5. Nettoyage des processus orphelins

Les processus stdio MCP inactifs depuis plus de 5 minutes sont arrêtés pour libérer les ressources.

### 6. Refus si pool plein

Si le pool est plein et qu'aucun processus n'est disponible, la demande est refusée avec un message d'erreur indiquant d'attendre ou d'augmenter la limite.

### 7. Santé des processus

Avant de relayer une requête, le skill vérifie que le processus stdio cible est toujours vivant (health check via `process.poll()`).
