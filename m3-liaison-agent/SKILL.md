---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-04"
intent_hash: 0xSKILL_M3_LA_20261104
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: m3-liaison-agent/SKILL.md
---

# Skill - m3-liaison-agent

## Objectif

Agent de liaison temporaire et proactif instancié par conversation NotebookLM ouverte.
Son rôle est de tenir une conversation au courant des évolutions de ses conversations
liées dans le graphe CASIS, et inversement, sans aucune intervention manuelle. Il agit
comme un messager éphémère entre les conversations actives durant leur durée de vie.

## Déclencheur

- Création d'une nouvelle conversation NotebookLM (cold start via m3-omni-notebook-bridge).
- Ouverture d'une conversation existante déjà indexée dans le M3-Tree.
- Fermeture d'une conversation (l'agent doit s'auto-détruire).
- Détection d'un nouveau lien CASIS entre la conversation hôte et une autre conversation active.

## Entrées

- Identifiant de la conversation hôte (conversation_id).
- Identifiant du workspace cible (workspace_id).
- Liste des conversations liées via le graphe CASIS (linked_conversation_ids).
- Horodatage d'ouverture et de dernière activité.
- Seuil de fraîcheur des données à propager (TTL en secondes).

## Sorties

- Agent de liaison spawné et enregistré dans le registry des conversations actives.
- Mises à jour poussées de la conversation hôte vers ses liées (et inversement).
- Journalisation des relais (source, cible, horodatage, type de mise à jour).
- Auto-destruction propre de l'agent à la fermeture de la conversation hôte.
- Code retour 0 si agent actif, 1 si aucun lien à relayer, 2 si echec de spawn.

## Règles opérationnelles

### 1. Spawn à froid (cold start)

À la création ou l'ouverture d'une conversation, instancier immédiatement un agent de
liaison dédié. L'agent est lié à la conversation hôte pour toute sa durée de vie.

### 2. Surveillance continue

L'agent interroge périodiquement le graphe CASIS et l'entrepôt BigQuery pour détecter
les modifications survenues dans les conversations liées depuis son dernier relais.

### 3. Relai bidirectionnel

Si la conversation hôte est modifiée, l'agent pousse l'information vers chacune de
ses conversations liées actives. Si une conversation liée est modifiée, l'agent en
informele la conversation hôte.

### 4. Détection de pertinence (TQL)

L'agent n'interroge que les conversations liées directement dans le graphe CASIS (arêtes
de type reference, suite, contradiction, approfondissement). Aucune diffusion en
broadcast à toutes les conversations.

### 5. Auto-destruction

À la fermeture de la conversation hôte (ou expiration du TTL d'activité), l'agent se
supprime lui-même du registry des conversations actives et cesse tout relai.

### 6. Journalisation

Chaque création d'agent, chaque relai et chaque destruction est consignée avec
conversation_id, cible, horodatage et statut.
