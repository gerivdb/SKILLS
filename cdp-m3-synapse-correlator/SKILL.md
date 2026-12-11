---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_M3_SYNAPSE_CORRELATOR_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-m3-synapse-correlator/SKILL.md
---

# M4 Skill — CDP M3-Synapse Correlator (Pont DOM ↔ Bus/WAL)

## Définition

Corréle les nœuds extraits par `cdp-syndom-multiplexer` avec :
- Les identifiants de shards (`shard_id`, `corridor_logic`, `fragment`)
- Les traces `m3-synaptic-trace`
- Les tables DAX (registre d'intégrité, IntentHash)

Produit un **graphe de corrélation synaptique** prêt pour ingestion dans DAX et WAL 0x243.

**Contraintes fortes** :
- Lecture seule (pas d'injection de message, pas de modification DOM)
- Une seule passe, pas de boucle infinie, timeout 30s
- Hash SHA-256 côté **ENV2 (Python)**, jamais par le LLM
- Fragment d'URL lu depuis les données observées, jamais deviné (règle `cdp-conversation-isolation`)
- Respect de `chromium-runtime-invariants` (Profil 2, pas de headless)

## Prérequis

- Fichier de sortie de `cdp-syndom-multiplexer` (YAML ou JSON)
- Optionnel : fichier de traces `m3-synaptic-trace` (WAL 0x243)
- Python avec modules `json`, `hashlib`, `argparse`, `pathlib`

## GESTES (séquence atomique)

### GESTE-1 — Charger le graphe SYNDOM
Lire `tree_nodes[]`, `branch_points[]`, `synapse_edges[]`, `extensions[]` depuis le snapshot.

### GESTE-2 — Corréler cible CDP ↔ fragment d'URL
Pour chaque `synapse_edge` de type `cdp_target_url` :
- Extraire le fragment d'URL depuis l'URL observée
- Lier `target_id` → `fragment`

### GESTE-3 — Corréler fragment ↔ nœud AX
Pour chaque nœud `tree_nodes` contenant un fragment dans son texte :
- Créer une arête `fragment_ax_node`

### GESTE-4 — Corréler nœud ↔ shard/corridor
Appliquer la table de correspondance connue :
- Fragment `bae6bd6aab4e9ecf` → corridor `#clawx-dombridge-kilo1`, shard `G`, provider `gemini`
- Fragment `dc74e7b18d0c7f05` → corridor DOM reverse engineering, shard `G`

### GESTE-5 — Corréler ↔ m3-synaptic-trace
Lier chaque événement de trace au nœud AX et au fragment concerné.

### GESTE-6 — Hash SHA-256 (côté ENV2)
```
correlation_hash = sha256(json.dumps(correlation, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-7 — Export tables (YAML/JSON)

## Tables produites

### Table 1 — m3_synapse_correlation
| Colonne | Type | Description |
|---------|------|-------------|
| correlation_id | TEXT | Identifiant de la corrélation |
| target_id | TEXT | ID de la cible CDP |
| fragment | TEXT | Fragment d'URL de conversation |
| ax_node_id | TEXT | ID du nœud AX corrélé |
| shard_id | TEXT | Identifiant du shard (ex: G) |
| corridor | TEXT | Corridor d'isolation (ex: #clawx-dombridge-kilo1) |
| provider | TEXT | Provider (ex: gemini, deepseek, qwen) |
| extension_id | TEXT | ID de l'extension associée |
| trace_ref | TEXT | Référence vers m3-synaptic-trace |
| correlation_type | TEXT | Type de corrélation |
| hash_sha256 | TEXT | Hash de l'enregistrement |
| utc_extraction | TEXT | Horodatage UTC |

### Table 2 — m3_synapse_summary
| Colonne | Type | Description |
|---------|------|-------------|
| summary_id | TEXT | Identifiant du résumé |
| total_correlations | INTEGER | Nombre de corrélations établies |
| total_fragments | INTEGER | Nombre de fragments distincts |
| total_shards | INTEGER | Nombre de shards distincts |
| total_corridors | INTEGER | Nombre de corridors distincts |
| correlation_hash | TEXT | Hash SHA-256 de l'ensemble |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `correlate_synapse.py` | Implémentation corrélation synaptique (Python) |
| `m3_synapse_correlation_tables.yaml` | Schéma des tables |

## Exemple d'utilisation

```powershell
python correlate_synapse.py --syndom syndom_export.yaml --output synapse_correlation.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-m3-synapse-correlator` doit être déclaré dans `vex.yaml`.
