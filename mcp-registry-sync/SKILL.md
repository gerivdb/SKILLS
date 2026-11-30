---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-28"
intent_hash: 0xSKILL_MCP_REG_SYNC_20261128
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/mcp-registry-sync/SKILL.md
---

# Skill - mcp-registry-sync

## Objectif

Synchronise en temps réel le registre des serveurs MCP entre GATEWAY-MANAGER (disque C, port 9000) et la table `mcp_servers` de DAX (disque D). Interroge l'endpoint de découverte du gateway toutes les 5 minutes et met à jour le statut (`active`/`inactive`) et l'horodatage `last_seen_utc` dans DAX.

## Déclencheur

- Boucle de polling toutes les 300 secondes (5 minutes).
- Déclenchement manuel via `sync_daemon.py --once`.

## Entrées

- Endpoint de découverte MCP : `GET http://127.0.0.1:9000/backends` (ou `GET /mcp/registry` si disponible).
- Table `mcp_servers` dans `skills_database.db` (DAX).

## Sorties

- Mise à jour du champ `status` (`actif`/`inactif`) dans `mcp_servers`.
- Mise à jour du champ `last_seen_utc` avec l'horodatage UTC du dernier contact réussi.
- Entrée WAL 0x243 dans `EVIDENCE.md` pour chaque cycle de synchronisation.

## Règles Opérationnelles

### 1. Fréquence de polling

Le daemon boucle avec `time.sleep(300)` entre chaque cycle de synchronisation.

### 2. Mise à jour incrémentale

Seuls les serveurs déjà présents dans `mcp_servers` sont mis à jour. De nouveaux serveurs découverts par le gateway peuvent être insérés s'ils n'existent pas encore.

### 3. Détection de panne

Si le gateway ne répond pas (connexion refusée), tous les serveurs sont marqués `inactif` avec un horodatage de dernière tentative.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `sync_daemon.py` | Daemon de synchronisation MCP → DAX |
| `SKILL.md` | Définition du rôle et des permissions |
| `citizen.yaml` | Enregistrement dans DAX (table `citizens`) |

## IntentHash

`0xSKILL_MCP_REG_SYNC_20261128`

## Permissions Accordées

- Lecture HTTP sur `http://127.0.0.1:9000` (endpoints de découverte MCP).
- Écriture dans la table `mcp_servers` de `skills_database.db`.
- Écriture d'entrées WAL dans `EVIDENCE.md`.
