# T-20 — Primitives sans consommateur, doublons, réparations (Phase B)

## Primitives sans consommateur
- Primitives déclarées : 33
- Primitives absentes (nommées) : 9 — registry-loader, phi-calc, workflow-runner, dag-query, meta-detector, meta-planner, meta-executor, meta-trace, S0-meta-detection
- Primitives présentes : 24
- Consommateurs skills→primitives prouvés : 0 (relation R8 non prouvée)
- Primitives sans consommateur prouvé (borne inf.) : 24 (toutes les présentes, à ce stade)

## Preuves primitives manquantes
Les 9 absentes sont prouvées par usage uniquement (nommées dans le contexte plan comme absentes du répertoire primitives/). Aucune n'est présente sur disque. Pas de tentative de recréation (attend GO Geri).

## Doublons / homonymies
- MANIFEST.json : 10 noms dupliqués (détecté T-1) : agent-manager-ui-semantic-map(2), citizen-skill-binder(2), git-merge-safety-gate(2), git-worktree-reality-checker(2), kilo-worktree-operator(2), m3-casis-intercharts(2), m3-notebook-workspace-registrar(3), pending-tab-sentinel(2), self-healing-orchestrator(2), strata-boundary-enforcer(2).
- REGISTRY.yaml : contradiction header(105) vs metadata(89) vs -id:(120).
- unified-design doublon L2-PLATFORM (OBSOLETE.md).

## Compteurs source unique proposée
Source unique = disque physique (SKILLS 512, CITIZENS réelles 108, PRIMUS déclarées 33). Registres à resynchroniser vers le disque (écritures en attente de GO Geri).

## Designs
Pointer vers GOV/ONTOLOGY, ne pas copier (unified-design canonique L0-CANON ; doublon L2-PLATFORM obsolète).

## Réparation bornée chiffrée (non exécutée)
| Réparation | Écritures listées | Gate final |
|------------|-------------------|------------|
| Aligner REGISTRY.yaml header/metadata | modifier lignes total_skills | GO Geri |
| Resynchroniser SKILLS registres vers disque 512 | maj REGISTRY.yaml + MANIFEST.json | GO Geri |
| Déclarer 10 citizens orphelins | maj CITIZENS\REGISTRY.yaml | GO Geri |
| Marquer 9 primitives absentes | maj PRIMUS REGISTRY.yaml | GO Geri |
| Supprimer doublons MANIFEST (10 noms) | maj MANIFEST.json | GO Geri |

## Statut
T-20 terminée — conception, lecture seule. Aucune écriture exécutée.
