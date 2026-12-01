---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_M3_BRANCH_DIFF_INSPECTOR_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-m3-branch-diff-inspector/SKILL.md
---

# M4 Skill — CDP M3-Branch Diff Inspector (M3-Branch)

## Définition

Compare **deux snapshots SYNDOM** d'une même conversation pour isoler uniquement :
- Les **nouveaux nœuds** apparus entre deux passes
- Les **réponses régénérées** (même fragment, texte différent)
- Les **branches parallèles** (forks dans l'arbre)

Produit un rapport de diff incrémental prêt à alimenter **M3-Branch-versioning**.

**Contraintes fortes** :
- Lecture seule via CDP (port 9222, Profil 2)
- Une seule passe de comparaison par exécution, pas de boucle infinie
- Hash SHA-256 calculé côté **ENV2 (Python)**, jamais par le LLM
- Timeout 30s max, arrêt si erreur
- Fragment d'URL lu depuis le DOM observé, jamais deviné (règle `cdp-conversation-isolation`)

## Prérequis

- Chromium Profil 2, port CDP 9222 actif sur 127.0.0.1
- Deux fichiers de snapshot SYNDOM (YAML ou JSON) produits par `cdp-syndom-multiplexer`
- Python avec modules `json`, `hashlib`, `argparse`, `pathlib`

## GESTES (séquence atomique)

### GESTE-1 — Charger les deux snapshots
Lire snapshot A (référence) et snapshot B (nouveau) depuis le disque.

### GESTE-2 — Diff des nœuds d'arbre
Comparer `tree_nodes[]` par `node_id` :
- Nœuds présents dans B mais absents dans A → **nouveaux nœuds**
- Nœuds présents dans A mais absents dans B → **nœuds supprimés**
- Nœuds présents dans les deux mais avec `hash_sha256` différent → **nœuds modifiés**

### GESTE-3 — Diff des points de bifurcation
Comparer `branch_points[]` par `branch_id` :
- Nouvelles bifurcations → **branches parallèles détectées**

### GESTE-4 — Calcul du hash de diff (côté ENV2)
```
diff_hash = sha256(json.dumps(diff_result, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-5 — Export rapport de diff (YAML/JSON)

## Tables produites

### Table 1 — m3_branch_diff
| Colonne | Type | Description |
|---------|------|-------------|
| diff_id | TEXT | Identifiant du diff |
| fragment | TEXT | Fragment d'URL de la conversation |
| node_id | TEXT | Identifiant du nœud concerné |
| change_type | TEXT | `added` / `removed` / `modified` / `branch_parallel` |
| old_hash | TEXT | Hash avant (null si added) |
| new_hash | TEXT | Hash après (null si removed) |
| old_text | TEXT | Texte avant (tronqué) |
| new_text | TEXT | Texte après (tronqué) |
| utc_extraction | TEXT | Horodatage UTC |
| hash_sha256 | TEXT | Hash de l'enregistrement |

### Table 2 — m3_branch_summary
| Colonne | Type | Description |
|---------|------|-------------|
| summary_id | TEXT | Identifiant du résumé |
| fragment | TEXT | Fragment d'URL |
| total_new_nodes | INTEGER | Nombre de nœuds nouveaux |
| total_modified_nodes | INTEGER | Nombre de nœuds modifiés |
| total_removed_nodes | INTEGER | Nombre de nœuds supprimés |
| total_parallel_branches | INTEGER | Nombre de branches parallèles |
| diff_hash | TEXT | Hash SHA-256 du diff complet |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `extract_branch_diff.py` | Implémentation comparaison snapshots (Python) |
| `m3_branch_diff_tables.yaml` | Schéma des tables M3-Branch |

## Exemple d'utilisation

```powershell
python extract_branch_diff.py --snapshot-a syndom_export_pass1.yaml --snapshot-b syndom_export_pass2.yaml --output branch_diff.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-m3-branch-diff-inspector` doit être déclaré dans `vex.yaml` pour l'orchestration.
