# T-12 — Relations typées et directionnelles (Phase B)

## Principe
Pointeur plutôt que copie. Chaque relation porte : source, cible, type, direction, statut (résolu / gap explicite).

## Relations identifiées (dérivé T-1..T-6)
| # | Source | Cible | Type | Direction | Statut |
|---|--------|-------|------|-----------|--------|
| R1 | SKILLS disque (512) | REGISTRY.yaml (105/89/120) | indexation | skills → registre | GAP (écart 327–423) |
| R2 | SKILLS disque (512) | MANIFEST.json (185) | indexation | skills → MANIFEST | GAP (écart 327) |
| R3 | CITIZENS réelles (108) | CITIZENS\REGISTRY déclaré (98) | déclaration | citizens → registre | GAP (10 non déclarés) |
| R4 | VEX (orchestrateur) | CITIZENS\REGISTRY.yaml | orchestration | VEX → registre de foi | RÉSOLU |
| R5 | PRIMUS déclarées (33) | primitives/ présents | implémentation | primitive → fichier | GAP (9 absentes nommées) |
| R6 | unified-design (L0-CANON) | GOV/ONTOLOGY | pointage | design → SOT externe | à confirmer par lecture |
| R7 | SKILLS | CITIZENS | consommation | skill → citizen | non prouvé (scan SKILL.md non fait) |
| R8 | SKILLS | PRIMUS | consommation | skill → primitive | non prouvé |

## Règle pointeur
Une relation stocke le chemin/hash de la cible, jamais une copie du contenu. Gap explicite si cible introuvable.

## Statut
T-12 terminée — conception, lecture seule.
