---
name: git-pre-push-routine
description: >
  Routine d'audit pré-push récurrente à exécuter en début de chaque session
  de travail. Vérifie le dirty state, l'ahead/behind par branche vs origin/main,
  la conformité taxonomie ALFRED, et l'enregistrement des preuves DAX.
version: "1.0.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PRE_PUSH_ROUTINE_20261211
triggers:
  - "audit pré-push"
  - "routine pré-push récurrente"
  - "vérifier branches avant session"
  - "git pre-push audit"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: remote_name
    description: "Nom du remote (défaut: origin)"
outputs:
  - type: audit_report
    description: "Rapport d'audit pré-push avec état de chaque branche"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=pre-push-audit)"
tools:
  - powershell
  - git
  - python
artifacts:
  - path: .kilo/plans/pre-push-audit-<timestamp>.txt
    format: txt
governance:
  adr: ADR-GIT-UPSTREAM-REMEDIATION
  design: git-upstream-remediation
  design: git-push-orchestrator
  design: git-remote-sync-manager
  primitive: git-ahead-behind-audit
  primitive: git-branch-taxonomy-validate
  primitive: git-dirty-state-check
  citizen: git-upstream-sentinel
  citizen: git-push-sentinel
---
# Skill : Git Pre-Push Routine (Audit Récurrent)

## Description

Routine d'audit pré-push récurrente à exécuter en début de chaque session de travail.
Vérifie que le dépôt est dans un état propre avant toute opération de push ou de merge.

## When to use

- En début de chaque session de travail sur un repo git
- Avant toute opération de push, merge, rebase
- En routine de prévention pour détecter les régressions (branche sans upstream, dirty state)

## Process

### ÉTAPE-0 — Gate post-mortem de vérification du sync (obligatoire avant toute routine pré-push)
Avant toute opération de push, merge ou rebase, exécuter le gate post-mortem de vérification du dernier sync remote :

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\scripts\post-mortem-verify-sync.ps1" -Repo "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" -ExpectedDirty 2
```

Si le gate retourne `exit 1` (statut `BLOQUÉ`), arrêter la routine pré-push et classer les entrées non committées (commit Phase 8, stash, ou maintien en working tree documenté). Le push ne peut intervenir que lorsque le gate retourne `exit 0` (PASS) ou que le nombre d'entrées restantes est documenté et accepté (PASS avec 2 known keep : `cdp-manifest-auto-fixer`, `mcp-google-appscript`).

### ÉTAPE-1 — Vérification dirty state (bloquant)

```powershell
$status = git status --short
if ($status) {
    Write-Output "BLOQUANT: Dépôt dirty détecté avant opération sérieuse"
    $status | ForEach-Object { Write-Output "  $_" }
    Write-Output "Action requise : committer ou stash les changements avant de continuer."
    exit 1
}
Write-Output "OK: Dépôt propre (pas de changements non commités)"
```

**Exception** : `interception-log.txt` est ignoré (généré par le hook ECOS). Il ne doit pas bloquer.

### ÉTAPE-2 — Fetch origin

```powershell
git fetch origin
```

### ÉTAPE-3 — Audit ahead/behind par branche vs origin/main

```powershell
$out = @()
foreach ($b in (git branch --format='%(refname:short)')) {
    $ahead = (git rev-list --count origin/main..$b 2>$null).Trim()
    $behind = (git rev-list --count $b..origin/main 2>$null).Trim()
    $track = (git for-each-ref --format='%(upstream:short)' refs/heads/$b 2>$null).Trim()
    if (-not $track) { $track = "(aucun)" }
    $out += "{0,-50} | ahead={1,-5} behind={2,-5} | track={3}" -f $b, $ahead, $behind, $track
}
$timestamp = (Get-Date).ToUniversalTime().ToString("yyyyMMdd-HHmmss")
$out | Out-File -FilePath ".kilo/plans/pre-push-audit-$timestamp.txt" -Encoding UTF8
$out | Write-Output
```

### ÉTAPE-4 — Vérification conformité taxonomie ALFRED

```powershell
$pattern = '^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$'
$nonConformes = @()
foreach ($b in (git branch --format='%(refname:short)')) {
    if ($b -notmatch $pattern -and $b -notin @('main','dev')) {
        $nonConformes += $b
    }
}
if ($nonConformes.Count -gt 0) {
    Write-Output "ATTENTION: Branches non conformes à la taxonomie ALFRED :"
    $nonConformes | ForEach-Object { Write-Output "  $_" }
    Write-Output "Ces branches seront bloquées par Guard 6 au pre-push."
} else {
    Write-Output "OK: Toutes les branches sont conformes à la taxonomie ALFRED"
}
```

### ÉTAPE-5 — Détection proactive des hooks BRGS et correction auto avant push

```powershell
# Détecter les hooks client susceptibles de bloquer le push (BRGS, pre-push)
$pushTest = git push --dry-run origin $(git branch --show-current) 2>&1
if ($pushTest -match 'BRGS|hook|rejected|437|ancestry mismatch') {
    Write-Output "Hook bloquant détecté : tentative de correction auto"
    # Correction : réduire le périmètre si trop de fichiers, ou merger origin/main en cas d'ancestry mismatch
    $fileCount = (git diff --cached --name-only | Measure-Object -Line).Count
    if ($fileCount -gt 3) {
        Write-Output "ATTENTION: Plus de 3 fichiers stagés — committer par lots de 3 max avant push"
    }
    if ($pushTest -match 'ancestry mismatch') {
        Write-Output "Ancestry mismatch détecté — exécuter git fetch origin puis git merge origin/main avant push"
    }
} else {
    Write-Output "OK: Aucun hook bloquant détecté avant push"
}
```

### ÉTAPE-6 — Enregistrement preuve DAX

```powershell
$hash = (Get-FileHash -LiteralPath ".kilo/plans/pre-push-audit-$timestamp.txt" -Algorithm SHA256).Hash
$ts = (Get-Date).ToUniversalTime().ToString("o")
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch $(git branch --show-current) --action pre-push-audit --sha256 $hash --timestamp-utc $ts --skill git-pre-push-routine --citizen git-upstream-sentinel --status ok --details '{"dirty_state":"CLEAN","report_file":"pre-push-audit-$timestamp.txt"}'
```

## Usage

```powershell
# Exécuter en début de session
powershell -ExecutionPolicy Bypass -File .kilo/plans/pre-push-routine.ps1

# Ou invoquer via le skill router
skill-router.ps1 --skill git-pre-push-routine --repo SKILLS
```

## Anti-patterns

- Pousser sans avoir vérifié le dirty state (perte de changements non commités)
- Pousser sans avoir vérifié l'ahead/behind (divergence non détectée)
- Pousser une branche non conforme à la taxonomie ALFRED (bloqué par Guard 6)
- Oublier l'enregistrement de preuve DAX (échec silencieux non auditable)

## References

- **Design** : `designs/git-upstream-remediation/design.yaml`
- **Design** : `designs/git-push-orchestrator/design.yaml`
- **Primitive** : `primitives/git-ahead-behind-audit.yaml`
- **Primitive** : `primitives/git-branch-taxonomy-validate.yaml`
- **Primitive** : `primitives/git-dirty-state-check.yaml`
- **Citizen** : `citizens/git-upstream-sentinel/citizen.yaml`
- **Citizen** : `citizens/git-push-sentinel/citizen.yaml`
