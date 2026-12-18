# T-29 Preuve — Corrélation IDs RM- et méta-gestion (Phase C)

## Table IDs RM- (10 déclarés)
| ID | Domaine | Entité | Type |
|----|---------|--------|------|
| RM-01 | SKILLS | pilot-SKILLS | pilote |
| RM-02 | GOVERNANCE-HUB | pilot-GOVERNANCE-HUB | pilote |
| RM-03 | DAX | pilot-DAX | pilote |
| RM-04 | TOPOS | pilot-TOPOS | pilote |
| RM-05 | NEXUS | pilot-NEXUS | pilote |
| RM-06 | REPO-STANDARDS | pilot-REPO-STANDARDS | pilote |
| RM-07 | unified-design | pilot-unified-design | pilote |
| RM-08 | GATE | gate-G1 | gate |
| RM-09 | GATE | gate-VALIDATION | gate |
| RM-10 | GATE | gate-DAX-INDEX | gate |

## Corrélation
- 7 pilotes (RM-01..RM-07) ↔ 7 têtes de repo relevées (T-21) : corrélé 100 %.
- 3 gates (RM-08..RM-10) ↔ 3 nodes gate layer 3 (lentille B) : corrélé 100 %.
- Tous les IDs RM- déclarés ont une entité correspondante : zéro orphelin parmi les RM-.

## Orphelins déclarés
- Parmi les IDs RM- : 0 orphelin (chaque ID RM- est lié à un pilote ou une gate).
- Meta-gestion : pas de registre RM- séparé ; les RM- sont portés par les lentilles (A, B, C, D) et le snapshot v2.

## Statut
T-29 terminée — lecture seule, preuves produites.
