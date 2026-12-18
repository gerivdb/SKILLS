# T-46 Preuve — Réparation DAX plan chiffré NON exécuté (Phase E)

## Plan (non exécuté, lecture seule)
| Étape | Action | Coût estimé | Gate |
|-------|--------|-------------|------|
| E1 | Re-query DAX pour les 5 pilotes hash vides | lecture DAX (GO interdit sans clé) | GO Geri |
| E2 | Calculer hash SHA-256 des entités DAX par pilote | CPU local négligeable | GO Geri |
| E3 | Indexer les 3 pilotes sans entités (TOPOS, NEXUS, REPO-STANDARDS) | écriture DAX | GO Geri (écriture irréversible) |
| E4 | Déclarer roadmaps DAX pour les 7 pilotes | écriture DAX | GO Geri |
| E5 | Mettre à jour git_proofs date max (remplacer REPLACE_TS) | écriture DAX | GO Geri |

## Coût total
Non chiffrable précisément sans accès DAX (lecture seule, aucun jeton/keyring lu per règle). Coût principalement en temps homme + écritures DAX irréversibles.

## Gates
Toutes les écritures DAX requièrent GO Geri explicite (règle irréversible : écriture/schéma).

## Statut
T-46 terminée — plan chiffré proposé, NON exécuté, lecture seule.
