---
name: git-pr-merger
description: >
  Merger une PR sur la branche cible via l'API de la forge, vérifier le
  résultat, et enregistrer la preuve. Agnostique multi-env : capacités
  déclarées, résolution par environnement, gate review verte avant merge.
version: "1.1.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PR_MERGER_20261211
amended: "2027-01-01"
triggers:
  - "merge PR"
  - "merger pull request"
  - "git-pr-merger"
inputs:
  - type: repo
    description: "Dépôt cible désigné par pointeur déclaré (cible, résolution, validation), jamais par chemin absolu machine"
  - type: pr_number
    description: "Numéro de la PR à merger sur la forge"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: verdict_review
    description: "Verdict de review indépendante, vert exigé avant merge, jamais d'auto-approbation"
  - type: capacite_secret_forge
    description: "Accès authentifié à la forge, résolu par l'environnement courant, source jamais nommée ni exposée"
outputs:
  - type: merge_commit_sha
    description: "SHA du commit de merge sur la branche cible"
  - type: merge_status
    description: "Statut du merge (merged, blocked, failed)"
  - type: preuve
    description: "Preuve horodatée et hashée de l'action pr-merge, puits de preuve résolu par environnement"
tools:
  - capacite_http
  - capacite_git
governance:
  adr: ADR-GOVERNANCE-GATE
  design: pr-merge-strategy
  design: git-push-orchestrator
  primitive: git-pr-api-primitive
  primitive: git-proof-primitive
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git PR Merger, agnostique multi-env

## Description

Merger une Pull Request sur la branche cible via l'API de la forge, vérifier le résultat, enregistrer la preuve. Aucun hard code d'environnement dans ce contrat : ni chemin absolu, ni source de secret nommée, ni outil d'un seul environnement. Chaque environnement résout les capacités. Exemples d'implémentations connues, non normatives : ENV2 secret local et preuve DAX, ENV7 bot API et journal hashé, ENV0 bouton humain en dernier recours.

## When to use

- Une fois la PR reviewée, verdict vert d'une review indépendante du producteur.
- Pour intégrer la branche feature sur la branche cible sans push direct.
- Après merge, vérifier que la branche cible est à jour et enregistrer la preuve.

## Process

### ÉTAPE-1 — Vérifier le gate

PR ouverte, mergeable, verdict de review verte relu, aucun veto humain en cours. Sans verdict vert, pas de merge, retour à la résolution.

### ÉTAPE-2 — Merger via l'API de la forge

Appel authentifié par la capacité secret de l'environnement, jamais de secret en clair. En cas de head modifié entre review et merge, re-vérifier le diff avant de retenter, jamais de retry aveugle.

### ÉTAPE-3 — Vérifier le résultat

Relire la branche cible sur la source, HEAD recalculé, contenu mergé relu. Un statut de merge accepté ne vaut pas preuve, seul le contenu relu clôt.

### ÉTAPE-4 — Enregistrer la preuve

Preuve horodatée UTC et hashée de l'action pr-merge, format stable entre environnements : action, dépôt, branche, numéro de PR, SHA de merge, statut, hash, timestamp. Puits de preuve résolu par l'environnement courant.

### ÉTAPE-5 — Nettoyer

Branche source supprimée seulement après test déterministe de branche mergée, type git-merge-safety-gate. Journal et registres mis à jour.

## Anti-patterns

- Merger sans verdict vert de review indépendante, ou s'auto-approuver.
- Hard coder un chemin machine, une source de secret ou un outil d'un seul environnement.
- Pousser directement sur la branche cible.
- Oublier la vérification du contenu après merge ou l'enregistrement de preuve.
- Supprimer une branche sans test déterministe de merge.

## References

- **Pipeline** : `skills/pr-review-resolver/SKILL.md`, version canonique unique
- **Gate nettoyage** : `skills/git-merge-safety-gate/SKILL.md`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
