# T-50 Preuve — Risques et coûts chaque réparation (Phase E)

## Réparations identifiées (T-20, T-46, T-47, T-48) — non exécutées

| Réparation | Risque | Coût | Gate |
|------------|--------|------|------|
| Aligner REGISTRY.yaml skills (header/metadata/-id) | incohérence registre si partiel | faible (édition texte) | GO Geri |
| Resynchroniser SKILLS registres vers disque 512 | surdéclaration si disque contient du bruit | moyen (scan 512 SKILL.md) | GO Geri |
| Déclarer 10 citizens orphelins | surdéclaration citizens | faible | GO Geri |
| Indexer 3 pilotes DAX sans entités | écriture DAX irréversible | moyen | GO Geri |
| Calculer hash 5 pilotes DAX vide | lecture DAX (accès restreint) | moyen | GO Geri + accès DAX |
| Déclarer roadmaps 7 pilotes | écriture DAX | faible | GO Geri |
| Tri GOV stashes (8) / worktrees (3) | suppression d'utile si mal trié | moyen (audit overlap) | GO Geri |
| Tri DevTools (665 sous-catégorie) | suppression de fichiers utiles | élevé (513k fichiers) | GO Geri |
| Gestion clone hors strate SKILLS | perte de données si clone diverge utile | moyen | GO Geri + définition Geri |

## Risque global
Exécuter des écritures sans GO Geri = violation de la règle irréversible. Coût du non-exécution = écarts persistants (registres incohérents).

## Statut
T-50 terminée — risques/coûts listés, aucune réparation exécutée.
