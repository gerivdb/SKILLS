---
name: adr-governance-gate
description: "Guard gouvernance ADR agnostique multi-env : pattern cross-repo bloqué sans ADR ni arbitrage, proposition jamais canonique"
version: "1.0.0"
status: proposed
layer: L4-TOOLS
intent_hash: 0xADR_GOVERNANCE_GATE_20270101
created: "2027-01-01"
scope: ecosystem
triggers:
  - "adr-governance-gate"
  - "gate gouvernance"
inputs:
  - type: changement
    description: "Changement proposé désigné par pointeur déclaré, dépôts et patterns touchés"
  - type: adr_applicables
    description: "ADR et règles en vigueur couvrant le changement, statut de chacun relu sur la source"
outputs:
  - type: decision_gouvernance
    description: "PASSE, ADR_REQUIS ou ARBITRAGE_HUMAIN, avec raisons et pointeurs"
  - type: preuve
    description: "Preuve horodatée et hashée de la décision, puits résolu par environnement"
---

# adr-governance-gate — guard gouvernance, agnostique multi-env

Créé le 2027-01-01 pour combler un guard cité par `pr-review-resolver` sans skill dédié. Statut proposed : non canonique sans arbitrage humain et vérification dans l'environnement cible. Un document de gate de même nom existe côté gouvernance en statut proposed, décision à définir : ce skill ne le remplace pas, il déclare la capacité.

## Principe

Un changement qui engage un pattern cross-repo, un schéma, une norme ou une canonisation ne passe pas en silence. Aucun dépôt, aucun chemin, aucun outil d'un seul environnement dans ce contrat : les règles applicables sont désignées par pointeurs déclarés.

## Règles

1. **Statut relu, jamais supposé.** Proposition, vérifié, committé, publié, figé sont des états distincts. Publié ne veut pas dire figé, proposé ne vaut pas canonique.
2. **Cross-repo égale ADR ou arbitrage.** Pattern partagé, contrat entre dépôts, schéma, nomenclature : sans ADR applicable en vigueur, décision ADR_REQUIS ou ARBITRAGE_HUMAIN.
3. **Irréversible égale gate humain.** Destruction, suppression, publication, coût, exposition : aucune compensation par score.
4. **Contradiction consignée avant d'agir.** Deux sources qui se contredisent se nomment, la plus récente datée fait foi pour l'état, aucune n'est écrasée en silence.
5. **Pointeur plutôt que copie.** Une règle vit à un endroit canonique déclaré, les autres la pointent avec cible, résolution, validation.
6. **Canonisation humaine.** Un agent propose, prépare et vérifie. Canoniser, figer et arbitrer appartiennent à l'humain.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| relire les règles | copies locales vérifiées | mémoire et pointeurs | dépôts de gouvernance publiés |
| vérifier | atelier de vérification | review indépendante | diff et historique de la forge |
| arbitrer | décision humaine consignée | dossier synthétique présenté | PR et ADR mergés après gate |

## Anti-patterns

- Présenter une proposition comme une norme en vigueur.
- Copier une règle dans plusieurs dépôts au lieu de la pointer.
- Merger un pattern cross-repo sans ADR ni arbitrage nommé.
- Écraser une contradiction entre sources sans la consigner.
