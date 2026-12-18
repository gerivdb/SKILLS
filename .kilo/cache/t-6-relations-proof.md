# T-6 Preuve — Relations (Phase A)

## sources
T-1 (SKILLS), T-2 (CITIZENS), T-3 (PRIMUS), T-4 (unified-design).

## skills <-> citoyens
- skills disque 512 ; aucun registre ne les couvre tous (max 185 MANIFEST). Orphelins skills (non indexés dans aucun registre) >= 512 − 185 = 327 (borne inférieure, à affiner T-17/T-20).
- citoyens réelles 108 vs déclaré 98 → 10 citoyens sans déclaration dans le registre de foi (orphelins de déclaration).
- citizens.yaml existe dans L0-CANON\unified-design et dans PRIMUS — sources multiples à réconcilier (pas de nouveau registre).

## primitives <-> skills
- PRIMUS 33 déclarées, 9 absentes nommées (registry-loader, phi-calc, workflow-runner, dag-query, meta-detector, meta-planner, meta-executor, meta-trace, S0-meta-detection).
- Consommateurs skills→primitives : non prouvés par lecture directe des SKILL.md (pas encore scannés) → à marquer "non déterminé sans lecture ciblée".

## unified-design <-> repos
- unified-design canonique dans L0-CANON (designs/, engineering/, meta-design.yaml, paradigmes/PARADIGME-9...).
- Doublon L2-PLATFORM\unified-design marqué OBSOLETE.md → ne pas copier, pointer vers L0-CANON.
- unified-design pointe vers GOV/ONTOLOGY (à confirmer par lecture des designs, pas de copie).

## Écarts nommés (T-6)
1. skills orphelins de registre : >= 327 (512 disque − 185 MANIFEST max)
2. citizens orphelins de déclaration : 10 (108 réelles − 98 déclaré)
3. primitives absentes sans consommateur prouvé : 9 (nommées)
4. unified-design doublon L2-PLATFORM : 1 (obsolète)

## Statut
T-6 terminée — analyse dérivée des mesures, lecture seule.
