---
name: pr-lifecycle-gate
description: "Gate de cycle de vie PR agnostique multi-env : verdict de review indépendante, checks relus, veto, merge seulement si vert"
version: "1.0.0"
status: proposed
layer: L4-TOOLS
intent_hash: 0xPR_LIFECYCLE_GATE_20270101
created: "2027-01-01"
scope: ecosystem
triggers:
  - "pr-lifecycle-gate"
  - "gate PR"
  - "peut-on merger"
inputs:
  - type: pr
    description: "Pull request désignée par pointeur déclaré (dépôt, numéro, résolution, validation)"
  - type: verdict_review
    description: "Verdict structuré d'une review indépendante du producteur, vert ou rouge, avec preuves recalculées"
  - type: etat_checks
    description: "État des checks automatiques de la forge ou de l'environnement, informatifs, jamais vérité à eux seuls"
outputs:
  - type: decision_gate
    description: "MERGE, RESOUDRE ou GATE_HUMAIN, avec raisons et preuves"
  - type: preuve
    description: "Preuve horodatée et hashée de la décision, puits résolu par environnement"
---

# pr-lifecycle-gate — gate de cycle de vie PR, agnostique multi-env

Créé le 2027-01-01 pour combler une pièce citée par `pr-review-resolver` sans skill dédié. Statut proposed : non canonique sans arbitrage humain et vérification dans l'environnement cible.

## Principe

Ce skill déclare une capacité, décider si une PR peut avancer, jamais un chemin machine, une source de secret ou un outil d'un seul environnement. Chaque environnement résout la lecture d'état, les checks et la preuve.

## Cycle de vie

```text
ouverte
  -> review indépendante
       rouge -> résoudre, amendement, re-review
       vert  -> gate
                  veto humain -> arrêt, décision consignée
                  irréversible non arbitré -> gate humain
                  sinon -> MERGE
  -> vérification contenu après merge
  -> session-closeout
```

## Règles du gate

1. **Review indépendante obligatoire.** L'auteur d'une PR ne la valide pas seul. Sans verdict vert relu, décision RESOUDRE.
2. **Checks informatifs.** Un check vert ne remplace pas la review, un check rouge bloque jusqu'à explication prouvée, jamais de contournement silencieux.
3. **Head stable.** Si le head a changé depuis la review, le verdict est périmé, re-review du delta.
4. **Irréversible égale gate humain.** Destruction, suppression, publication, schéma, coût, exposition : décision GATE_HUMAIN avec dossier synthétique, aucune compensation par score.
5. **Veto conservé.** Un veto humain arrête le cycle à tout moment, consigné avec sa raison.
6. **Preuve de décision.** Chaque décision est horodatée UTC, hashée, avec verdict, checks relus et head exact.
7. **Pas de boucle.** Deux cycles rouge sans progrès nouveau : escalade humaine, pas de relance identique.

## Métamapping

| Capacité | ENV2 | ENV7 | ENV0 |
|---|---|---|---|
| lire l'état PR | API forge, copie locale | API bot | interface forge |
| checks | KIVA local | checks relus, verdict structuré | checks de la forge |
| décider | gate local, arbitrage humain | verdict VERT/ROUGE | protection de branche |
| prouver | preuve locale hashée | journal hashé, mémoire | HEAD recalculé |

## Anti-patterns

- Merger sur checks verts sans review indépendante.
- S'auto-approuver, ou faire approuver par le producteur sous un autre nom.
- Retenter un merge bloqué sans avoir résolu la cause.
- Présenter un statut accepté comme une preuve de contenu.
