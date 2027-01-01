---
name: pr-review-resolver
description: "Review + resolve PR agnostique multi-env : capacités déclarées, métamapping par environnement, gate avant merge, nettoyage"
version: "2.0.0"
intent_hash: 0xPR_REVIEW_RESOLVE_UNIVERSAL_20260730
amended: "2027-01-01"
scope: ecosystem
guards:
  - agent-budget-check
  - adr-governance-gate
  - checkout-canonicality
---

# pr-review-resolver — Skill transverse universel, agnostique multi-env

Version canonique unique. Le doublon historique `TRANSVERSE/pr-review-resolver/` est un pointeur vers ce fichier, pas une copie.

## Principe

Ce skill déclare des capacités, jamais un chemin machine, une source de secret, un outil d'un seul environnement ou une identité en dur. Chaque environnement résout les capacités via son descripteur. Un environnement doit pouvoir être quitté sans perdre la chaîne.

## Déclencheur

Commande utilisateur : `review résoud PR` ou `review résoud PR #<num>`, ou demande équivalente dans n'importe quel environnement.

## Pipeline orchestré, en capacités

1. **analyser_diff** — diff relu en entier, écarts nommés, verdict structuré. Implémentations connues : diffscope-review en ENV2, review sceptique indépendante du producteur en ENV7, diff PR en ENV0.
2. **gate_merge** — merge seulement si verdict vert et checks informatifs relus. Implémentations connues : pr-lifecycle-gate et KIVA en ENV2, verdict VERT/ROUGE en ENV7, checks de la forge en ENV0, jamais vérité à eux seuls.
3. **resoudre_conflits** — si le merge est bloqué, amendement sur la branche puis re-review après correction prouvée, jamais de force-push silencieux. Implémentation connue : merge-conflict-resolver.
4. **prouver** — preuve horodatée et hashée de chaque étape. Implémentations connues : DAX git_proofs en ENV2, journal et mémoire hashés en ENV7, commits et HEAD recalculé en ENV0.
5. **nettoyer** — branches et session fermées après test déterministe de branche mergée, type git-merge-safety-gate. Implémentation connue : session-closeout en ENV2.

Écarts nommés au 2027-01-01 : les trois guards ci-dessous sont cités sans SKILL.md trouvé sous ces noms dans ce repo, skills dédiés à créer ou références à retirer, arbitrage Geri. pr-lifecycle-gate et session-closeout, cités sans skill, ont été créés en statut proposed le 2027-01-01 dans skills/pr-lifecycle-gate/ et skills/session-closeout/, non canoniques sans vérification ENV2. Registres générés à régénérer dans leur environnement propriétaire, non édités à la main.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| analyser_diff | diffscope-review | review sceptique indépendante | diff PR |
| gate_merge | KIVA, pr-lifecycle-gate | verdict VERT/ROUGE | checks informatifs |
| resoudre_conflits | merge-conflict-resolver local | amendement bot sur branche | interface forge |
| merger | git-pr-merger | bot API, review verte | bouton humain, dernier recours |
| prouver | DAX git_proofs | journal hashé, mémoire | HEAD main recalculé |
| nettoyer | session-closeout, WAL | test branche mergée | suppression après test |

## Portée

Tous les dépôts de l'écosystème, quel que soit l'environnement d'exécution. Le dépôt cible est désigné par pointeur déclaré, cible, résolution, validation, jamais par chemin absolu machine. Le secret d'accès à la forge est une capacité résolue par l'environnement, jamais nommée ici, jamais exposée.

## Guards appliqués, en capacités

- **budget_agent** : vérifier la capacité de calcul avant délégation, selon les limites de l'environnement courant.
- **gate_gouvernance** : bloquer si le merge impacte un pattern cross-repo sans ADR ni arbitrage.
- **canonicalite_checkout** : vérifier que la copie de travail est la copie canonique déclarée pour cet environnement.
- Jamais d'auto-approbation : l'auteur d'une PR ne la valide pas seul, la review est indépendante du producteur.
- Gates seulement sur l'irréversible, veto humain conservé.
