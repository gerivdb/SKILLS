---
name: session-closeout
description: "Clôture de session agnostique multi-env : vérification finale, nettoyage testé, journal, mémoire, rapport d'état exact"
version: "1.0.0"
status: proposed
layer: L4-TOOLS
intent_hash: 0xSESSION_CLOSEOUT_20270101
created: "2027-01-01"
scope: ecosystem
triggers:
  - "session-closeout"
  - "clôture de session"
  - "closeout"
inputs:
  - type: perimetre
    description: "Travail à clôturer désigné par pointeur déclaré (PR, plan, session, chantier)"
  - type: preuves
    description: "Preuves produites pendant la session, hashes, exit codes, verdicts"
outputs:
  - type: rapport_cloture
    description: "État exact final, fait, pas fait, écarts, prochain geste et son propriétaire"
  - type: preuve
    description: "Preuve horodatée et hashée de la clôture, puits résolu par environnement"
---

# session-closeout — clôture de session, agnostique multi-env

Créé le 2027-01-01 pour combler une pièce citée par `pr-review-resolver` sans skill dédié. Statut proposed : non canonique sans arbitrage humain et vérification dans l'environnement cible.

## Principe

Clôturer, c'est prouver l'état final et laisser le système propre et lisible pour le prochain, quel que soit l'environnement. Aucun chemin machine, aucune source de secret, aucun outil d'un seul environnement dans ce contrat.

## Process

### ÉTAPE-1 — Vérifier l'état final sur la source

Relire l'état réel, pas le déclaré : contenu mergé relu, HEAD recalculé, tests rejoués ou écarts nommés. Déclaré, actif, progresse et prouvé sont quatre états distincts, seul prouvé clôt.

### ÉTAPE-2 — Nettoyer avec test, jamais à l'aveugle

Branches supprimées seulement après test déterministe de branche mergée, type git-merge-safety-gate. Fichiers temporaires et copies de travail rangés ou nommés comme restes assumés. Aucune suppression de contenu unique sans arbitrage humain.

### ÉTAPE-3 — Journaliser

Entrée de journal horodatée UTC et hashée : périmètre, décisions, preuves, écarts, gates restants. Le journal est le puits de preuve de l'environnement courant, format stable entre environnements.

### ÉTAPE-4 — Mettre à jour mémoire et registres, ou nommer l'écart

Ce qui doit survivre à la session est consigné là où le prochain le lira, mémoire, registre, roadmap. Si un registre est généré par un autre environnement, ne pas l'éditer à la main : nommer la régénération due et son propriétaire.

### ÉTAPE-5 — Rapport d'état exact

Fait, pas fait, écarts, et le seul prochain geste avec son propriétaire, en phrases complètes. Aucune chute floue du type en attente sans dire de quoi ni de qui. Un travail bloqué nomme ce qui le débloque.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| vérifier | tests locaux, disque | contenu relu par API | HEAD et diff de la forge |
| nettoyer | branches locales, WAL | test branche mergée | suppression après test |
| journaliser | journal local, preuve hashée | mémoire, journal hashé | commits, PR fermées |
| rapporter | rapport de plan | message d'état exact | description de PR à jour |

## Anti-patterns

- Déclarer terminé sur un statut accepté sans contenu relu.
- Supprimer une branche ou un fichier sans test ni arbitrage.
- Laisser un écart connu non nommé pour la session suivante.
- Re-rapporter un état inchangé en boucle.
- Éditer à la main un registre généré par un autre environnement.
