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