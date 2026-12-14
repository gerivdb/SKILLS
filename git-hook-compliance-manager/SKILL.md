---
name: git-hook-compliance-manager
description: >
  Détecte et corrige automatiquement les fichiers déclenchant les hooks client
  (BRGS, pre-push) avant push. Analyse les causes de rejet (437 fichiers,
  ancestry mismatch) et propose une correction ou un contournement documenté.
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_HOOK_COMPLIANCE_MANAGER_20261212
triggers:
  - "conformité hooks"
  - "git hook compliance manager"
  - "détection hooks bloquants"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_name
    description: "Branche à pousser"
  - type: remote
    description: "Nom du remote (défaut: origin)"
  - type: bypass_if_blocked
    description: "Autoriser --no-verify en dernier recours (vrai/faux, défaut faux)"
outputs:
  - type: hook_detected
    description: "Nom du hook bloquant détecté (si présent)"
  - type: correction_applied
    description: "Correction automatique appliquée (oui/non)"
  - type: push_allowed
    description: "Le push est-il autorisé après correction/contournement"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=push, détection hook)"
tools:
  - python
  - git
governance:
  adr: ADR-GOVERNANCE-GATE
  primitive: git-hook-bypass-primitive
  primitive: git-dax-proof-primitive
  citizen: git-hook-sentinel
  citizen: git-push-sentinel
---
# Skill : Git Hook Compliance Manager

## Description

Détecte les hooks client git bloquants (BRGS, pre-push, etc.) avant un push,
analyse la cause du rejet (trop de fichiers modifiés, ancestry mismatch),
et propose une correction automatique ou, en dernier recours, un contournement
documenté (`--no-verify` avec preuve DAX).

## When to use

- Avant tout `git push` pour anticiper les rejets de hooks client.
- Quand un push est rejeté par un hook (BRGS : "437 fichiers changés",
  "ancestry mismatch").
- Pour décider si un contournement `--no-verify` est justifié et documenté.

## Process

### ÉTAPE-1 — Détecter le hook bloquant

Exécuter `git push origin <branche>` et analyser stderr/stdout pour identifier
le hook rejetant et le message de rejet.

### ÉTAPE-2 — Analyser la cause du rejet

Classification des causes :
- `437 fichiers changés` → réduire le périmètre (commits atomiques, max 3 fichiers)
- `ancestry mismatch` → vérifier la branche upstream, fetch + merge origin/main
- `secrets détectés` → retirer les secrets des fichiers stagés
- `branche non conforme` → renommer selon taxonomie ALFRED

### ÉTAPE-3 — Appliquer la correction automatique

Selon la cause détectée :
- Trop de fichiers → splitter en plusieurs commits atomiques (< 3 fichiers chacun)
- Ancestry mismatch → `git fetch origin` + `git merge origin/main` dans la feature
- Secrets → `git rm --cached <fichier>` + ajouter au .gitignore

### ÉTAPE-4 — Contournement documenté (dernier recours)

Si aucune correction automatique n'est possible et que `bypass_if_blocked` est vrai :
`git push --no-verify origin <branche>` avec justification écrite et preuve DAX.

### ÉTAPE-5 — Enregistrer preuve DAX

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
$hash = <SHA-256 du hook détecté + cause + correction appliquée>
python record_git_proof.py --repo <repo> --branch <branche> --action push --sha256 $hash --timestamp-utc $ts --skill git-hook-compliance-manager --citizen git-hook-sentinel --status ok --details '{"hook":"BRGS","cause":"437 fichiers","correction":"commits atomiques","bypass":false}'
```

## Usage

```powershell
skill-router.ps1 --skill git-hook-compliance-manager --repo SKILLS --branch feat/xxx --bypass-if-blocked $false
```

## Anti-patterns

- Contourner un hook avec `--no-verify` sans analyser la cause du rejet.
- Pousser sans avoir vérifié la conformité des hooks client.
- Oublier l'enregistrement de preuve DAX après détection/correction de hook.

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-hook-bypass-primitive.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-dax-proof-primitive.yaml`
- **Citizen** : `citizens/git-hook-sentinel/`
- **Skill existant** : `git-pre-push-routine`, `git-hook-repairer`
