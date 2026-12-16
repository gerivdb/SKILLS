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