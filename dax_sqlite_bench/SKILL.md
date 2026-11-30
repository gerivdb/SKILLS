# M3 Skill — DAX SQLite Benchmark
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xSKILL_DAX_SQLITE_BENCH_20261125

## Définition
Benchmarque l'exploitation des skills dans SQLite sur ENV2 (HP Z600) : création de base DAX, index couvrants natifs, table FTS5, EXPLAIN QUERY PLAN, mesure de latence indexé vs LIKE. Rapport JSON conforme au gabarit de preuve ENV2 → ENV3.

## Prérequis
- Python 3 avec module sqlite3
- skills-index.json existant dans D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\
- Écriture autorisée dans D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\

## GESTES (séquence atomique)
### GESTE-1 — Créer la base DAX et charger les skills
### GESTE-2 — Créer index couvrants + table FTS5
### GESTE-3 — EXPLAIN QUERY PLAN sur index composites
### GESTE-4 — Mesure latence indexé vs LIKE
### GESTE-5 — Test recherche FTS5
### GESTE-6 — Rapport JSON preuve ENV2→ENV3

## Paramètres d'entrée
| Paramètre | Type | Description |
|-----------|------|-------------|
| db_path | string | Chemin absolu vers la base SQLite cible |
| skills_index_path | string | Chemin absolu vers skills-index.json |

## Résultat de sortie
Rapport JSON avec : explain_query_plan, using_covering_index, latency (indexed vs like), fts5_results, proof_records (gabarit ENV2→ENV3).

## Règles d'or
- skill-citizen-prealable : exploitation des skills canoniques existants
- explicit-path-compliance : chemins absolus uniquement
- proof-recalculation : hash SHA-256 + timestamp UTC sur chaque preuve
- slm-fragmented-approach : une action = un outil = un résultat vérifiable
- bdcp-kiva-workflow : pas de réseau direct, exécution locale uniquement

## Preuve d'exécution
- Horodatage UTC sur chaque preuve
- Hash SHA-256 de chaque état avant/après
- exit_code = 0 pour succès
- WAL seal : WAL-0x243

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax_sqlite_bench\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax_sqlite_bench\impl\dax_sqlite_bench.py` |
| Base d'essai | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\dax_bench.db` |

## Hash de ce skill
Horodatage: 2026-11-25T01:XX:XXZ | WAL: 0x243 | IntentHash: 0xSKILL_DAX_SQLITE_BENCH_20261125