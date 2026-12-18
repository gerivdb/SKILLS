# Plan Kilo ENV2 — cache causal intégré, géométrie, Rhai, benchmark

Mode demandé par Geri: plans/tâches, pas code fourni par Muse. Kilo implémente en ENV2. Base validée v0.5: 37 concepts corpus, 7 externes, 58 relations, 35 accept, 2 reject_blocked, 7 needs_external_proof, 116 ms Z600.

## Gates globales
- ENV2 vérifie; propositions externes non canoniques.
- Aucun push/merge/suppression/processus résident sans autorisation Geri explicite.
- Commits atomiques locaux seulement si Geri autorise intégration; sinon branche/worktree/temp.
- Chaque phase: tests positifs/négatifs, rapport chiffres, fichiers touchés, hashes, rollback.
- Ne jamais inventer définition externe; REF-042 etc restent needs_external_proof tant que source absente.
- Suite C et changements préexistants préservés, diff vérifié avant/après.

## Phase A — intégration propre tranche 1 (tâches 1-12)
1 Inventaire KG-CAUSAL branche/HEAD/status/fichiers préexistants.
2 Choisir emplacement module cache selon architecture repo.
3 Définir ADR courte périmètre/non-objectifs.
4 Porter parser v0.5 sans changer sémantique validée.
5 Schéma SQLite versionné + migrations idempotentes.
6 CLI build/check/reuse/search/stats JSON stable.
7 Codes sortie 0/2/3 documentés.
8 Tests headers réels, récursion, accents, doublon, BLOCKED, externes.
9 Test corpus39 golden: 37+7, verdicts exacts.
10 Comparaison validateur Rhai fichier par fichier.
11 Documentation usage/limites.
12 Rapport intégration + proposition commit atomique, stop avant push.

## Phase B — modèle assertions et preuves (13-24)
13 Inventaire champs réels cause/effet/gate/limite/action/rule/seuil/boucle.
14 Table assertions source/champ/valeur/indent/hash.
15 Relations typées seulement identifiants explicites.
16 Assertions libres conservées sans fausse relation.
17 Table proofs kind/locator/hash/exit/checked_utc.
18 Qualité preuve: déclarée, fichier, hash vérifié, exit vérifié.
19 Statuts normalisés mapping sans perdre brut.
20 Verdicts accept/needs_proof/reject_blocked/needs_external_proof/reject_capture.
21 Règles promotion explicites et testées.
22 Audit journal build/check/reuse payload hash.
23 Détection drift source hash/LCLOCK/version.
24 Rebuild incrémental par hash, mesure gain.

## Phase C — recherche et réemploi contexte (25-36)
25 FTS5 titre/def/ctx/assertions.
26 Recherche exacte REF/alias/collision suffixe.
27 Sous-graphe depth/budget tokens.
28 Ranking relations/statut/preuve/récence LCLOCK.
29 Export compact pointeurs REF sans recopier tout.
30 Export verbose audit.
31 Détection contradictions statut/cause/effet.
32 Voisinage inverse citeurs REF-042.
33 Chemins courts entre concepts.
34 Composantes connexes, ponts, hubs.
35 Cache requêtes fréquentes + invalidation hash.
36 Benchmark 20 questions répétées tokens/temps/qualité.

## Phase D — géométrie légère legacy (37-50)
37 Inventaire embeddings disponibles ENV2, coûts RAM/CPU.
38 Baseline TF-IDF/char ngrams stdlib sans modèle.
39 Vecteurs sparse normalisés concepts.
40 Similarité cosinus top-k.
41 Quantification int8/float16 si gain mesuré.
42 Clustering déterministe seuil.
43 Centroïdes et rayon/densité.
44 Stabilité clusters rebuild/bootstrap.
45 Concepts proches mais statuts opposés.
46 Drift embedding après modification fiche.
47 Symboles candidats clusters stables seulement.
48 Règles cooccurrence pondérées.
49 Invariants triangles/cliques/cycles/composantes.
50 Rapport géométrie: précision manuelle échantillon, faux positifs, coût Z600.

## Phase E — Rhai prover/routing (51-62)
51 Extraire règles verdict en Rhai versionné.
52 Entrée JSON payload réel, aucun défaut permissif.
53 Sortie JSON unique + exit 0/2/3.
54 Règles can_reuse/promote/route.
55 Routing N0 déterministe, N1 géométrie, N2 LLM local, N3 externe, N4 Geri.
56 Tests Rhai positifs/négatifs/timeout/JSON invalide.
57 Intégration dispatcher/implementer fail-closed.
58 Audit règle version/payload hash/verdict.
59 Comparaison Python miroir vs Rhai 100%.
60 Mesure latence Rhai Z600.
61 Documentation limites: Rhai prouve règles, pas vérité sémantique.
62 Gate production à la demande, aucun citizen résident one-shot.

## Phase F — benchmark et décision (63-72)
63 Corpus gelé hash + questions gelées.
64 Baseline sans cache.
65 Baseline FTS/graphe.
66 Baseline géométrie.
67 Baseline Rhai routing.
68 Mesures tokens, latence, RAM, DB, erreurs définition, contradictions.
69 Ablations profondeur/budget/seuils.
70 Rapport gains/pertes et risques.
71 Proposition intégration main/push séparée.
72 Décision Geri: intégrer, itérer, ou archiver prototype.

## Livrable Kilo par phase
Rapport court: tâches faites, tests exacts, chiffres, écarts, commits locaux éventuels, fichiers touchés, risques, prochaine gate. Stop aux gates architecture/push/production.
