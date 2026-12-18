# T-30 Preuve — Fraîcheur honnête (Phase C)

## Principe
Horodatages multiples, jamais de faux "live". Aucune donnée n'est présentée comme live sans relecture à l'instant T.

## Horodatages observés (Phase C, T-21 à T-29)
| Source | Horodatage | Nature |
|--------|------------|--------|
| Snapshot v2 (généré) | 2026-12-18T02:00:00Z | daté, pas live |
| Lentilles régénérées (A/B/C/D) | 2026-12-18T02:00:00Z | regénérées, pas live |
| HEAD pilotes (git) | instant de lecture T-21 | lecture ponctuelle, pas live |
| DAX observations (lentille D) | 2026-12-17T22:10:33Z (conservé) | observé précédemment, pas re-query |
| git_proofs date max | REPLACE_TS (littéral, contexte) | littéral, pas live |

## Aucune donnée live
Aucune requête DAX/GitHub/live n'a été émise pendant la Phase C (lecture seule). Les valeurs DAX (hash vides/remplis, entités, proofs) proviennent de l'observation antérieure (pilot-snapshot-2026-12-17-2300.json) et sont déclarées comme telles.

## Statut
T-30 terminée — fraîcheur déclarée honnêtement, lecture seule.
