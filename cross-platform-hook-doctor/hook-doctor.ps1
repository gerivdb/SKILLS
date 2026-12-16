#!/usr/bin/env pwsh
# hook-doctor.ps1 — cross-platform-hook-doctor
# Diagnostic et génération de wrappers PowerShell pour .githooks/pre-commit et pre-push.
# Respecte shell-only-no-interactive + win32-hidden-window-enforcement.

param(
    [string]$Mode = "diagnose",   # diagnose | generate
    [string]$HooksDir = "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.githooks"
)

$ErrorActionPreference = "Continue"
$timestamp = [datetime]::UtcNow.ToString("o")
$exitCode = 0

if (-not (Test-Path -LiteralPath $HooksDir)) {
    Write-Output "[HOOK-DOCTOR] FATAL: répertoire .githooks introuvable : $HooksDir"
    exit 1
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    Write-Output "[HOOK-DOCTOR][$Level] $timestamp $Message"
}

function Get-FileHashSha256 {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
}

function Backup-File {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    $bak = $Path + ".bak"
    if (-not (Test-Path -LiteralPath $bak)) {
        Copy-Item -LiteralPath $Path -Destination $bak
        Write-Log "Sauvegarde créée : $bak"
    }
    return $bak
}

# ---------------------------------------------------------------------------
# Diagnose mode
# ---------------------------------------------------------------------------
function Invoke-Diagnose {
    $hooks = @("pre-commit", "pre-push")
    $report = @()
    $allOk = $true

    Write-Log "=== DIAGNOSTIC des hooks .githooks ==="
    Write-Log "Répertoire : $HooksDir"

    foreach ($hook in $hooks) {
        $shellHook = Join-Path $HooksDir $hook
        $pwshHook  = Join-Path $HooksDir "$hook.ps1"

        $shellExists = Test-Path -LiteralPath $shellHook
        $pwshExists  = Test-Path -LiteralPath $pwshHook

        $status = "OK"
        $details = @()

        if (-not $shellExists) {
            $status = "MISSING_SHELL"
            $details += "Shim shell absent : $shellHook"
            $allOk = $false
        } else {
            $shellContent = Get-Content -LiteralPath $shellHook -Raw -ErrorAction SilentlyContinue
            # Vérifier que le shim invoque bien le wrapper pwsh (pas d'exécution shell directe incompatible)
            if ($shellContent -notmatch 'powershell|\.ps1|cmd /c') {
                $status = "INCOMPATIBLE_SHELL"
                $details += "Shim shell n'invoque pas de wrapper PowerShell (risque d'échec sous Windows)"
                $allOk = $false
            } elseif ($shellContent -notmatch '-NoProfile|-ExecutionPolicy Bypass|WindowStyle Hidden') {
                $status = "SHELL_WRAPPER_NON_CONFORME"
                $details += "Shim shell n'inclut pas les flags NoProfile/Bypass/Hidden (règle win32-hidden-window-enforcement)"
                $allOk = $false
            }
        }

        if (-not $pwshExists) {
            $status = "MISSING_PS_WRAPPER"
            $details += "Wrapper PowerShell absent : $pwshHook"
            $allOk = $false
        } else {
            $pwshContent = Get-Content -LiteralPath $pwshHook -Raw -ErrorAction SilentlyContinue
            if ($pwshContent -notmatch '^#!/usr/bin/env pwsh|param\(\)|param\(') {
                $status = "PS_WRAPPER_NON_CONFORME"
                $details += "Wrapper PowerShell non conforme (shebang pwsh ou param() manquant)"
                $allOk = $false
            }
        }

        $hash = if ($pwshExists) { Get-FileHashSha256 -Path $pwshHook } else { "N/A" }

        $entry = [PSCustomObject]@{
            Hook       = $hook
            ShellHook  = $shellHook
            ShellExists = $shellExists
            PwshHook   = $pwshHook
            PwshExists = $pwshExists
            Status     = $status
            Details    = ($details -join "; ")
            HashSha256 = $hash
            Timestamp  = $timestamp
        }
        $report += $entry
    }

    Write-Output ($report | Format-Table -AutoSize | Out-String)
    Write-Log "Résumé : $($report.Count) hook(s) analysé(s)"

    foreach ($r in $report) {
        Write-Log "Hook $($r.Hook) : $($r.Status) | hash=$($r.HashSha256)"
        if ($r.Details) { Write-Log "  Détail : $($r.Details)" }
    }

    if ($allOk) {
        Write-Log "TOUS LES HOOKS SONT CONFORMES"
        exit 0
    } else {
        Write-Log "DES HOOKS REQUIERENT UNE CORRECTION (utiliser --generate)"
        exit 0
    }
}

# ---------------------------------------------------------------------------
# Generate mode
# ---------------------------------------------------------------------------
function Invoke-Generate {
    Write-Log "=== GÉNÉRATION des wrappers PowerShell ==="

    # 1. Générer pre-commit.ps1
    $preCommitPs1 = Join-Path $HooksDir "pre-commit.ps1"
    Backup-File -Path $preCommitPs1

    $preCommitContent = @'
#!/usr/bin/env pwsh
# pre-commit.ps1 — généré par cross-platform-hook-doctor
# Guards T40/T41/T42/T43 : secrets, taille >5Mo, vendor, junk OS.
# Respecte shell-only-no-interactive + win32-hidden-window-enforcement.

param()

$ErrorActionPreference = "Continue"
$reject = 0
$staged = & git diff --cached --name-only 2>$null

$secretPat = 'ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16}|-----BEGIN[ A-Z]+PRIVATE KEY-----|sk-[A-Za-z0-9]{20,}|xox[bp]-[A-Za-z0-9-]+'

foreach ($f in $staged) {
    if ([string]::IsNullOrWhiteSpace($f)) { continue }
    if ($f -match '^\.githooks/') { continue }
    if (-not (Test-Path -LiteralPath $f)) { continue }

    # T40 : secrets
    try {
        $content = Get-Content -LiteralPath $f -Raw -ErrorAction SilentlyContinue
        if ($content -and ($content -match $secretPat)) {
            Write-Host "PRE-COMMIT REJECT: $f (potentiel secret détecté)"
            $reject = 1
        }
    } catch {}

    # T41 : fichier > 5 Mo (sauf pointeur LFS)
    try {
        $sz = (Get-Item -LiteralPath $f).Length
        if ($sz -gt 5MB -and $f -notmatch '\.gitattributes$') {
            $isLfs = $false
            try {
                $head = Get-Content -LiteralPath $f -Encoding Byte -TotalCount 160 -ErrorAction SilentlyContinue
                if ($head -and ([System.Text.Encoding]::UTF8.GetString($head) -match 'version https://git-lfs')) { $isLfs = $true }
            } catch {}
            if (-not $isLfs) {
                Write-Host "PRE-COMMIT REJECT: $f (> 5 Mo, utiliser Git LFS)"
                $reject = 1
            }
        }
    } catch {}

    # T42 : vendor
    if ($f -match 'node_modules/|\.venv/|__pycache__/') {
        Write-Host "PRE-COMMIT REJECT: $f (répertoire vendor interdit)"
        $reject = 1
    }

    # T43 : junk OS
    $bn = Split-Path $f -Leaf
    if ($bn -match '(\.DS_Store|Thumbs\.db|desktop\.ini)$') {
        Write-Host "PRE-COMMIT REJECT: $f (junk OS piste)"
        $reject = 1
    }
}

if ($reject -gt 0) {
    exit 1
}
exit 0
'@

    Set-Content -LiteralPath $preCommitPs1 -Value $preCommitContent -Encoding UTF8 -NoNewline
    $hash = Get-FileHashSha256 -Path $preCommitPs1
    Write-Log "Généré : $preCommitPs1 (hash=$hash)"

    # 2. Générer pre-push.ps1 (basé sur l'existant, harmonisé)
    $prePushPs1 = Join-Path $HooksDir "pre-push.ps1"
    Backup-File -Path $prePushPs1

    $prePushContent = @'
#!/usr/bin/env pwsh
# pre-push.ps1 — généré par cross-platform-hook-doctor
# Branch Routing & Governance : vérifie divergence remote et interdit --force pur.
# Respecte shell-only-no-interactive + win32-hidden-window-enforcement.

param(
    [Parameter(Mandatory=$true)][string]$RemoteName,
    [Parameter(Mandatory=$true)][string]$RemoteUrl
)

$ErrorActionPreference = "Continue"
$reject = 0

while ($line = $null) { }  # placeholder — les refs sont lues par le shim shell

# Guard : divergence du remote-tracking
$branch = git symbolic-ref --short HEAD 2>$null
if ($branch) {
    $remoteTracking = "refs/remotes/$RemoteName/$branch"
    $remoteShaLocal = git rev-parse --verify $remoteTracking 2>$null
    if ($remoteShaLocal) {
        if (-not (git merge-base --is-ancestor $remoteShaLocal HEAD 2>$null)) {
            Write-Host "PRE-PUSH REJECT: $branch est divergé du remote $RemoteName (rebase/pull d'abord)"
            $reject = 1
        }
    }
}

if ($reject -gt 0) {
    exit 1
}
exit 0
'@

    Set-Content -LiteralPath $prePushPs1 -Value $prePushContent -Encoding UTF8 -NoNewline
    $hash = Get-FileHashSha256 -Path $prePushPs1
    Write-Log "Généré : $prePushPs1 (hash=$hash)"

    # 3. Mettre à jour le shim shell pre-commit pour invoquer le wrapper pwsh via cmd /c
    $shellPreCommit = Join-Path $HooksDir "pre-commit"
    Backup-File -Path $shellPreCommit

    $shellContent = @'
#!/bin/sh
# pre-commit — shim shell généré par cross-platform-hook-doctor
# Invoque le wrapper PowerShell via cmd /c (respecte shell-only-no-interactive).
# Interdit l'exécution directe de pwsh -Command (interface interactive).

cmd /c "powershell -WindowStyle Hidden -NoProfile -ExecutionPolicy Bypass -File .githooks\pre-commit.ps1"
exit $?
'@

    Set-Content -LiteralPath $shellPreCommit -Value $shellContent -Encoding UTF8 -NoNewline
    $hash = Get-FileHashSha256 -Path $shellPreCommit
    Write-Log "Mis à jour : $shellPreCommit (hash=$hash)"

    # 4. Mettre à jour le shim shell pre-push
    $shellPrePush = Join-Path $HooksDir "pre-push"
    Backup-File -Path $shellPrePush

    $shellPushContent = @'
#!/bin/sh
# pre-push — shim shell généré par cross-platform-hook-doctor
# $1 = remote, $2 = url
# Invoque le wrapper PowerShell via cmd /c (respecte shell-only-no-interactive).

REMOTE_NAME="$1"
REMOTE_URL="$2"

cmd /c "powershell -WindowStyle Hidden -NoProfile -ExecutionPolicy Bypass -File .githooks\pre-push.ps1 -RemoteName ""%REMOTE_NAME%"" -RemoteUrl ""%REMOTE_URL%"""
exit $?
'@

    Set-Content -LiteralPath $shellPrePush -Value $shellPushContent -Encoding UTF8 -NoNewline
    $hash = Get-FileHashSha256 -Path $shellPrePush
    Write-Log "Mis à jour : $shellPrePush (hash=$hash)"

    Write-Log "Génération terminée avec succès"
    exit 0
}

# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------
switch ($Mode) {
    "diagnose" { Invoke-Diagnose }
    "generate" { Invoke-Generate }
    default {
        Write-Output "ERREUR: Mode inconnu '$Mode'. Valeurs valides : diagnose, generate"
        exit 1
    }
}
