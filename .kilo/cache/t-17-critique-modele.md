# T-17 — Critique indépendante du modèle (Phase B)

## Cas d'usage couverts
- Indexation skills (disque vs registres) — écarts quantifiés (T-1).
- Déclaration citizens (registre de foi) — écart 10 quantifié (T-2).
- Inventaire primitives (déclarées/présentes/absentes) — 9 absentes nommées (T-3).
- Conception unifiée (unified-design) — doublon L2-PLATFORM identifié (T-4).
- Relations inter-registres — gaps explicites listés (T-12).

## Cas d'usage non couverts
- Compétences skills → citizens (relation R7 non prouvée, scan SKILL.md non effectué).
- Compétences skills → primitives (relation R8 non prouvée).
- Consommateurs de primitives par skill — non déterminé.
- unified-design ↔ GOV/ONTOLOGY pointage — à confirmer par lecture des designs.

## Critères de vérification
- Chaque écart doit être nommé, chiffré, avec chemin + hash de preuve.
- Aucune écriture sans GO Geri.
- Aucun nouveau registre.

## Priorités de conflit
1. P1 : contradiction interne REGISTRY.yaml header/metadata (105 vs 89) — fige la source de vérité skills.
2. P2 : écart disque 512 vs registres max 185 — resynchronisation skills.
3. P3 : citizens 108 vs 98 — alignement registre de foi.

## Statut
T-17 terminée — conception, lecture seule.
