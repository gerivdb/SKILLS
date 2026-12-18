# T-36 Preuve — Hash/HEAD chaque entité pilote (Phase D)

## Pilotes (7)
| Pilote | RM | HEAD | Branche | Chemin |
|--------|----|------|---------|--------|
| SKILLS | RM-01 | fc933b8e718eb13ba2685697fa0b314df43e3ba2 | main | L4-TOOLS\SKILLS |
| GOVERNANCE-HUB | RM-02 | 04e26e7060b8050a0204b96ceecfe03aff18d8db | main | L0-CANON\GOVERNANCE-HUB |
| DAX | RM-03 | d1c707002efbb31b982d8af47e4cfd5a6434f3a9 | main | L1-INFRA\DAX |
| TOPOS | RM-04 | 3ecc761c6800852510a82b8f4d5fb6e46cafbf71 | feat/r-rapide-recherche-env2-20261202 | L1-INFRA\TOPOS |
| NEXUS | RM-05 | f229788a8bd3f6cf8da9cf86233111c93f61d13f | feat/distribution-dispatcher | L1-INFRA\NEXUS |
| REPO-STANDARDS | RM-06 | 691c4015981c3718dcafea5bc80f91f7b649202c | main | L0-CANON\REPO-STANDARDS |
| unified-design | RM-07 | 1a35cc34d96a155356ce48c19472bb15eb3f9e58 | main | L0-CANON\unified-design |

## Gates
| Gate | RM | Pointeur | Statut |
|------|----|----------|--------|
| gate-G1 | RM-08 | layer 3, resolved=false | GAP (non résolu) |
| gate-VALIDATION | RM-09 | layer 3, resolved=false | GAP (non résolu) |
| gate-DAX-INDEX | RM-10 | layer 3, resolved=false | GAP (non résolu) |

## Entités pilotes choisies (T-31..T-34)
| Entité | Type | HEAD repo | Hash fichier |
|--------|------|-----------|--------------|
| citizen-skill-binder | skill | fc933b8e (SKILLS) | 35E4B945...869A (SKILL.md) |
| access-gatekeeper | citizen | 4ef1a9b0 (CITIZENS) | registre 316F9328...56D2 |
| benchmark_latency.py | primitive | 22621111 (PRIMUS) | 1226E69F...8DFB |
| PARADIGME-9-... | design | 1a35cc34 (unified-design) | EC4355E6...80FF |

## Statut
T-36 terminée — lecture seule.
