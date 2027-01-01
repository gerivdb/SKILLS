---
name: checkout-canonicality
description: "Guard canonicalité agnostique multi-env : copie de travail canonique déclarée, doublons et clones divergents nommés avant d'agir"
version: "1.0.0"
status: proposed
layer: L4-TOOLS
intent_hash: 0xCHECKOUT_CANONICALITY_20270101
created: "2027-01-01"
scope: ecosystem
triggers:
  - "checkout-canonicality"
  - "copie canonique"
inputs:
  - type: depot
    description: "Dépôt cible désigné par pointeur déclaré (cible, résolution, validation)"
  - type: copie_de_travail
    description: "Copie où l'action aura lieu, désignée par le descripteur de l'environnement, jamais par chemin en dur dans ce contrat"
outputs:
  - type: decision_canonicalite
    description: "CANONIQUE, DOUBLON_NOMME ou BLOQUE, avec preuves d'état"
  - type: preuve
    description: "Preuve horodatée et hashée de la vérification, puits résolu par environnement"
---

# checkout-canonicality — guard canonicalité, agnostique multi-env

Créé le 2027-01-01 pour combler un guard cité par `pr-review-resolver` sans skill dédié. Statut proposed : non canonique sans arbitrage humain et vérification dans l'environnement cible.

## Principe

Avant d'écrire, vérifier que la copie de travail est bien la copie canonique déclarée pour cet environnement, et qu'aucun doublon divergent ne captera le travail. Aucun chemin machine en dur : la copie canonique est déclarée par le descripteur de l'environnement, ce skill déclare la vérification.

## Règles

1. **Canonique déclarée, pas devinée.** Chaque environnement déclare sa copie canonique par dépôt. Sans déclaration, décision BLOQUE jusqu'à arbitrage.
2. **État relu avant écriture.** Branche, HEAD, état propre ou sale, avance ou retard sur la source distante, recalculés au moment d'agir, jamais copiés d'un rapport antérieur.
3. **Doublons nommés.** Clone hors strate, copie de secours, miroir : chaque doublon connu est nommé avec son état, aucun n'est supprimé sans arbitrage humain.
4. **Introuvable ne veut pas dire inexistant.** Deux routes indépendantes avant de conclure à une absence, existence dans la source de vérité distinguée de présence à l'endroit inspecté.
5. **Écriture au bon endroit.** Branche et PR sur la forge, jamais d'écriture directe sur la branche principale, jamais de travail perdu dans une copie non canonique.
6. **Divergence consignée.** Si la copie locale et la source publiée divergent, l'écart est nommé avant toute action qui l'aggraverait.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| déclarer la canonique | racines déclarées du poste | descripteur du runtime | dépôt publié de la forge |
| vérifier l'état | état git local relu | API de la forge, HEAD recalculé | branches et historique publiés |
| traiter un doublon | tri daté, arbitrage humain | pointeur superseded, archivage | archivage réversible, jamais suppression silencieuse |

## Anti-patterns

- Écrire dans la première copie trouvée sans vérifier sa canonicalité.
- Supprimer un doublon divergent sans arbitrage.
- Conclure à l'absence d'un fichier après une seule route de recherche.
- Faire confiance à un HEAD rapporté sans le recalculer.
