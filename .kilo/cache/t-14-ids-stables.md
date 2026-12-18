# T-14 — IDs stables et corrélation inter-registres (Phase B)

## Format d'ID stable
`<DOMAINE>-<NOM-CANONIQUE>` en majuscules, séparateurs tirets, sans espace. Ex: SKILLS-ACT-PROTOCOL-RUNNER, CITIZENS-ACCESS-GATEKEEPER, PRIMUS-REGISTRY-LOADER, DESIGN-PARADIGME-9.

## Règles anti-collision
1. Un ID appartient à un seul domaine (préfixe de domaine).
2. Un ID ne change pas entre registre et disque (corrélation 1:1 nom↔chemin).
3. Collision détectée si même ID dans deux registres différents d'un même domaine → écart à résoudre avant écriture.

## Corrélation inter-registres (état actuel, non résolu)
- SKILLS : id dans REGISTRY.yaml (120) vs MANIFEST.json (185) vs disque (512) → non corrélé (écarts T-1).
- CITIZENS : name dans REGISTRY.yaml (98/108) → non corrélé avec skills (relation R7 non prouvée).
- PRIMUS : name dans REGISTRY.yaml (33) vs primitives/ (24 présents) → 9 absentes nommées.

## Statut
T-14 terminée — conception, lecture seule. Aucun ID n'est assigné à une nouvelle entité.
