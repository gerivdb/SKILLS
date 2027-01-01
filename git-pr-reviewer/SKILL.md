---
name: git-pr-reviewer
description: >
  Ouvrir une PR via l'API de la forge, inspecter les diffs, valider que les
  conflits sont résolus, et enregistrer la preuve. Agnostique multi-env :
  capacités déclarées, résolution par environnement.
version: "1.1.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PR_REVIEWER_20261211
amended: "2027-01-01"
triggers:
  - "open PR"
  - "ouvrir pull request"
  - "git-pr-reviewer"
inputs:
  - type: repo
    description: "Dépôt cible désigné par pointeur déclaré (cible, résolution, validation), jamais par chemin absolu machine"
  - type: branch_name
    description: "Nom de la branche feature source de la PR"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: capacite_secret_forge
    description: "Accès authentifié à la forge, résolu par l'environnement courant, source jamais nommée ni exposée"
outputs:
  - type: pr_number
    description: "Numéro de la PR ouverte sur la forge"
  - type: pr_url
    description: "URL de la PR ouverte"
  - type: pr_status
    description: "Statut de la PR (open, merged, closed)"
  - type: preuve
    description: "Preuve horodatée et hashée des actions pr-create et pr-review, puits de preuve résolu par environnement"
tools:
  - capacite_http
  - capacite_git
governance:
  adr: ADR-GOVERNANCE-GATE
  design: pr-review-resolver-design
  design: git-push-orchestrator
  primitive: git-pr-api-primitive
  primitive: git-proof-primitive
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git PR Reviewer, agnostique multi-env

## Description

Ouvrir une Pull Request via l'API de la forge, inspecter les diffs, valider la résolution des conflits, enregistrer la preuve. Support multi-repo : le nom du dépôt provient du registre des dépôts connus, pas de saisie manuelle, et le dépôt est désigné par pointeur, pas par chemin machine.

Aucun hard code d'environnement dans ce contrat : ni chemin absolu, ni source de secret nommée, ni outil d'un seul environnement. Chaque environnement résout les capacités : accès forge authentifié, lecture d'état git local si elle existe, puits de preuve. Exemples d'implémentations connues, non normatives : ENV2 secret local et preuve DAX, ENV7 bot API et journal hashé, ENV0 interface forge et HEAD recalculé.

## When to use

- Avant tout merge sur la branche cible, ouvrir une PR depuis la branche feature.
- Inspecter les diffs de la PR pour valider la résolution des conflits.
- Enregistrer la preuve après ouverture de PR et après review.

## Process

### ÉTAPE-1 — Vérifier l'état propre, si l'environnement a une copie locale

Si une copie de travail locale existe, vérifier qu'elle est propre avant ouverture de PR, bloquant sinon. Si l'environnement travaille uniquement par API, vérifier que la branche distante est à jour et le déclarer.

### ÉTAPE-2 — Vérifier la branche

Récupérer l'état distant, vérifier que la branche source existe et diverge de la cible comme attendu.

### ÉTAPE-3 — Ouvrir la PR via l'API de la forge

Appel authentifié par la capacité secret de l'environnement, jamais de secret en clair dans un fichier, un log ou un message. Corps de PR : intention, périmètre, preuves, gate.

### ÉTAPE-4 — Review PR

Inspecter la liste des fichiers et le diff complet, vérifier l'état mergeable, nommer les écarts. La review est indépendante du producteur, verdict structuré vert ou rouge, jamais d'auto-approbation.

### ÉTAPE-5 — Enregistrer la preuve

Preuve horodatée UTC et hashée des actions pr-create et pr-review, déposée dans le puits de preuve de l'environnement courant. Le format de preuve est stable entre environnements : action, dépôt, branche, numéro de PR, statut, hash, timestamp.

## Anti-patterns

- Hard coder un chemin machine, une source de secret ou un outil d'un seul environnement dans le contrat.
- Ouvrir une PR sans avoir vérifié l'état propre ou son équivalent API.
- Ouvrir une PR sans avoir inspecté les diffs.
- Oublier l'enregistrement de preuve.
- Présenter une implémentation d'environnement comme la vérité des autres.

## References

- **Design** : `designs/pr-review-resolver-design/`
- **Design** : `designs/git-push-orchestrator/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
- **Pipeline** : `skills/pr-review-resolver/SKILL.md`, version canonique unique
