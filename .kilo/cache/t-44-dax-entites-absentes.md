# T-44 Preuve — DAX entités absentes, cause identifiée (Phase E)

## Constat (lentille D T-28)
3 pilotes sans entités DAX (dax_entities=0) : TOPOS, NEXUS, REPO-STANDARDS.
Pilotes avec entités : SKILLS (13), GOVERNANCE-HUB (16), DAX (2), unified-design (7).

## Cause identifiée
- TOPOS, NEXUS, REPO-STANDARDS n'ont aucune entité DAX indexée à l'observation antérieure.
- Cause : ces repos ne sont pas alimentés dans DAX (pas d'entités créées, pas de proofs liés) à la date d'observation.
- Contexte cohérent : "3 pilotes sans entités (TOPOS, NEXUS, REPO-STANDARDS)".

## Pas de création
Aucune entité DAX créée (lecture seule, pas de GO Geri).

## Statut
T-44 terminée — lecture seule, cause identifiée.
