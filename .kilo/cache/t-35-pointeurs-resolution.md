# T-35 Preuve — Pointeurs résolution chaque relation (Phase D)

## Résolution des relations (T-12)
| Relation | Cible | Cible existe ? | Statut |
|----------|-------|----------------|--------|
| R1 skills→registre (SKILLS) | REGISTRY.yaml/MANIFEST.json | Oui (partiel) | GAP (écart 327-423) |
| R2 skills→MANIFEST | MANIFEST.json | Oui | GAP (écart 327) |
| R3 citizens→registre de foi | CITIZENS\REGISTRY.yaml | Oui | GAP (10 non déclarés) |
| R4 VEX→registre de foi | CITIZENS\REGISTRY.yaml | Oui | RÉSOLU |
| R5 primitive→fichier | PRIMUS\primitives/ | Oui (24) / Non (9) | GAP (9 absentes nommées) |
| R6 design→GOV/ONTOLOGY | unified-design pointeurs | Non confirmé | GAP EXPLICIT (à confirmer par lecture) |
| R7 skill→citizen | citizen existant | Non prouvé | GAP EXPLICIT (scan SKILL.md non fait) |
| R8 skill→primitive | primitive existante | Non prouvé | GAP EXPLICIT |

## Règle appliquée
Chaque relation pointe vers une cible existante (hash/chemin) ou déclare un gap explicite. Aucune copie de contenu.

## Statut
T-35 terminée — lecture seule.
