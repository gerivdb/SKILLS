# T-43 Preuve — DAX hash vides, cause identifiée (Phase E)

## Constat (contexte + lentille D régénérée T-28)
5 pilotes avec DAX hash vide : DAX, TOPOS, NEXUS, REPO-STANDARDS, unified-design.
2 pilotes avec DAX hash rempli : SKILLS (f2dbe60d...), GOVERNANCE-HUB (bac16039...).

## Cause identifiée
- Phase E en lecture seule : aucune re-query DAX, aucun calcul de hash frais.
- Les valeurs DAX proviennent de l'observation antérieure (pilot-snapshot-2026-12-17-2300.json, date 2026-12-17T22:10:33Z).
- Les 5 pilotes à hash vide n'avaient pas de hash DAX calculé à l'observation antérieure (DAX non indexé pour ces repos, ou proofs absents).
- git_proofs date max = REPLACE_TS (littéral, contexte) → pas de timestamp réel exploitable.

## Pas de faux "live"
Les hash vides sont déclarés comme "observés vides à la date antérieure", pas comme état actuel live.

## Statut
T-43 terminée — lecture seule, cause identifiée, aucune réparation exécutée.
