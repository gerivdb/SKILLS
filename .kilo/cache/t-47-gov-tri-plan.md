# T-47 Preuve — GOV tri stashes/worktrees plan non destructif (Phase E)

## Inventaire (T-24)
- 8 stashes : stash@{0}..{7} (liste détaillée dans t-24).
- 3 worktrees : gov-friction-registry (74aabb8c), gov-notebooklm-pont (44211211), self/racine (04e26e70).
- 14 éléments non committés.

## Plan non destructif (non exécuté)
1. Lister stashes avec contenu (git stash show -p --stat) — lecture seule.
2. Pour chaque stash : comparer overlap avec HEAD (git diff HEAD stash@{n} --stat).
3. Stash overlap >80% avec HEAD → candidat obsolète (marquer, ne pas supprimer sans GO).
4. Stash overlap <20% → candidat utile (conserver).
5. Worktrees : vérifier branche active, dernière activité, utilité.
6. Rapport de tri proposé à Geri, suppression uniquement sous GO Geri.

## Aucune suppression exécutée
Conformément au règle : pas de destruction sans GO Geri.

## Statut
T-47 terminée — plan non destructif proposé, NON exécuté, lecture seule.
