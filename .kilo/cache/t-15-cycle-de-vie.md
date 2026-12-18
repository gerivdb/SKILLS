# T-15 — Cycle de vie (Phase B)

## Cycle (aucune création, conception uniquement)
capture → proposition → vérifié ENV2 → committé ENV2 → publié ENV0 → figé

| Étape | Sens | Preuve requisée | LECTURE SEULE actuelle |
|-------|------|-----------------|------------------------|
| capture | relevé de l'existant | hash/HEAD/chemin | T-1..T-9 faits |
| proposition | proposition de création/modification | ID stable, écart nommé | T-14, T-20 (écrits) |
| vérifié ENV2 | validation sur ENV2 (local HP Z600) | test compilé/passé | non fait (pas de GO exécution) |
| committé ENV2 | git commit sur ENV2 local | code de sortie git | non fait (écriture, attend GO) |
| publié ENV0 | git push vers remote ENV0 (distinct exposition interface) | code de sortie push | INTERDIT sans GO Geri irréversible |
| figé | gel de version, plus de modification | tag + hash figé | non fait |

## Distinction
Publié ENV0 = git push vers remote ENV0. Distinct de l'exposition interface (mise à disposition UI/CDP), qui est une étape ultérieure non couverte ici.

## Statut
T-15 terminée — conception, lecture seule. Aucune étape committé/publié/figé exécutée.
