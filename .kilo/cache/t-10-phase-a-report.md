# T-10 Rapport Phase A — Cartographie prouvée (T-1 à T-10)

## Résumé exécutif
Phase A = lecture seule, aucune création, aucun registre nouveau, aucun fichier dans les dépôts.
Preuves matérielles : hash, HEAD, chemins, compteurs. Rapports individuels T-1..T-9 dans `.kilo\cache\`.

## Relevés prouvés
| Domaine | Mesure clé | Preuve |
|---------|-----------|--------|
| SKILLS disque | 512 SKILL.md (1 niveau) | t-1 |
| REGISTRY.yaml header | total_skills=105 | t-1 (ligne 5) |
| REGISTRY.yaml metadata | total_skills=89 (valid 88/invalid 0) | t-1 (ligne 1521) |
| REGISTRY.yaml -id: | 120 entrées | t-1 |
| MANIFEST.json skills | 185 entrées | t-1 |
| HEAD SKILLS | fc933b8e... | t-1 (12 non committés) |
| CITIZENS déclaré | 98 | t-2 |
| CITIZENS réelles | 108 | t-2 |
| Registre de foi citizens | CITIZENS\REGISTRY.yaml | t-2 |
| vex.yaml sub-manifests | 6 / 190 entry_count | t-2 |
| HEAD VEX | 8557163... | t-2 |
| HEAD CITIZENS | 4ef1a9b... | t-2 |
| PRIMUS déclarées | 33 | t-3 |
| PRIMUS présentes | 24 | t-3 |
| PRIMUS absentes | 9 nommées | t-3 |
| HEAD PRIMUS | 2262111... | t-3 |
| unified-design canonique | L0-CANON\unified-design | t-4 |
| Paradigme 9 | status=proposed | t-4 |
| Doublon L2-PLATFORM | OBSOLETE.md | t-4 |

## Écarts nommés (Phase A)
1. SKILLS disque(512) vs REGISTRY header(105) = 407
2. SKILLS disque(512) vs REGISTRY metadata(89) = 423
3. SKILLS disque(512) vs REGISTRY -id:(120) = 392
4. SKILLS disque(512) vs MANIFEST(185) = 327
5. REGISTRY header(105) vs metadata(89) = 16 (contradiction interne)
6. REGISTRY metadata total_skills(89) vs -id:(120) = 31 (contradiction interne)
7. REGISTRY header(105) vs MANIFEST(185) = 80
8. REGISTRY -id:(120) vs MANIFEST(185) = 65
9. CITIZENS réelles(108) vs déclaré(98) = 10
10. vex entry_count_sum(190) vs citizens déclaré(98) = 92
11. PRIMUS déclarées(33) vs présentes(24) = 9 absentes nommées
12. unified-design doublon L2-PLATFORM obsolète = 1

## Décisions restantes (Phase A)
- Source unique SKILLS à figer (disque 512 ? registre ?) — GO Geri requis avant écriture.
- Résolution contradiction REGISTRY header/metadata — GO Geri.
- Définition "clone illégitime" en attente Geri — pas d'action.

## Stop Phase A
Arrêt de phase noté (contexte plan). Continuation en autonomie vers Phase B (modèle et écarts, lecture seule + conception, aucune création).
