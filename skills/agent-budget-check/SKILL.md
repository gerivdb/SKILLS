---
name: agent-budget-check
description: "Guard budget agent agnostique multi-env : capacité de calcul vérifiée avant délégation, anti-loop, sobriété"
version: "1.0.0"
status: proposed
layer: L4-TOOLS
intent_hash: 0xAGENT_BUDGET_CHECK_20270101
created: "2027-01-01"
scope: ecosystem
triggers:
  - "agent-budget-check"
  - "budget agent"
inputs:
  - type: tache
    description: "Travail à déléguer désigné par pointeur déclaré, périmètre et critère de clôture"
  - type: capacite_environnement
    description: "Limites de l'environnement courant : quota, parallélisme, fluidité, coût, résolues par son descripteur"
outputs:
  - type: decision_budget
    description: "DELEGUER, REDUIRE, DIFFERER ou ESCALADER, avec raisons"
  - type: preuve
    description: "Preuve horodatée et hashée de la décision, puits résolu par environnement"
---

# agent-budget-check — guard budget, agnostique multi-env

Créé le 2027-01-01 pour combler un guard cité par `pr-review-resolver` sans skill dédié. Statut proposed : non canonique sans arbitrage humain et vérification dans l'environnement cible.

## Principe

Avant de déléguer du calcul à un agent, vérifier que l'environnement peut le porter et que le travail vaut son coût. Aucun quota, aucune machine, aucun outil d'un seul environnement dans ce contrat : les limites viennent du descripteur de l'environnement courant.

## Règles

1. **Réserve d'abord.** La capacité réservée aux demandes directes de l'humain ne se consomme pas en travail de fond.
2. **Périmètre borné.** Pas de délégation sans critère de clôture, périmètre verrouillé et coût estimé. Un travail sans détecteur de fin est refusé ou réduit.
3. **Parallélisme selon fluidité.** Le nombre d'agents simultanés suit la fluidité observée de l'environnement, pas un chiffre en dur. Au-delà du seuil fluide, réduire ou différer.
4. **Anti-loop.** Aucun polling par agent sur un état inchangé, aucune relance identique, aucun re-rapport sans changement réel. Réveil sur événement, pas sur horloge, quand c'est possible.
5. **Déport sobre.** Le calcul déterministe va aux scripts et aux environnements qui le portent moins cher, l'agent garde l'arbitrage, la synthèse et la méta-coordination.
6. **Escalade propre.** Budget insuffisant ou incertain : décision explicite avec ce qui débloque, jamais de consommation silencieuse jusqu'à épuisement.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| mesurer la capacité | fluidité des instances locales | quota et parallélisme du runtime | limites de la forge, coût zéro vérifié |
| déléguer | plans de tâches bornés | subagents sur demande | workflows seulement si gratuits et arbitrés |
| surveiller | journal local | hook silencieux, réveil sur changement | notifications de la forge |

## Anti-patterns

- Lancer des agents en boucle sur un état qui ne change pas.
- Consommer la réserve humaine en proactivité de fond.
- Déléguer sans critère de clôture ni estimation.
- Présenter un travail planifié comme un travail en cours.
