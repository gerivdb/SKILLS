# <# chemin doré BDCP : push → PR → merge → nettoyage #>
# Ce script automatise le chemin doré pour les pushes sur branches feat/*.
# Prérequis : le clapet BDCP doit être ouvert (mot-clé prononcé une fois par session).
# Aucun HITL n'est requis pour les opérations sur feat/* (zone verte).

param(
    [Parameter(Mandatory=$true)]
    [string]$BranchName,

    [Parameter(Mandatory=$true)]
    [string]$RepoRoot,

    [Parameter(Mandatory=$true)]
    [string]$RepoOwner,

    [Parameter(Mandatory=$true)]
    [string]$RepoName,

    [Parameter(Mandatory=$true)]
    [string]$CommitMessage,

    [Parameter(Mandatory=$false)]
    [string]$BaseBranch = "main"
)

$ErrorActionPreference = "Stop"

Write-Host "[GOLDEN-PATH] Étape 1/6 — Vérification de la branche courante" -ForegroundColor Cyan
$currentBranch = git -C $RepoRoot branch --show-current
if ($currentBranch -ne $BranchName) {
    Write-Host "[GOLDEN-PATH] Création/switch sur la branche $BranchName" -ForegroundColor Cyan
    git -C $RepoRoot checkout -b $BranchName 2>$null || git -C $RepoRoot checkout $BranchName
}

Write-Host "[GOLDEN-PATH] Étape 2/6 — Ajout des fichiers et commit" -ForegroundColor Cyan
git -C $RepoRoot add -A
git -C $RepoRoot commit -m $CommitMessage

Write-Host "[GOLDEN-PATH] Étape 3/6 — Push vers origin (sans --force)" -ForegroundColor Cyan
git -C $RepoRoot push -u origin $BranchName

Write-Host "[GOLDEN-PATH] Étape 4/6 — Création de la PR via API GitHub directe" -ForegroundColor Cyan
$token = cmd /c "C:\gh\bin\gh.exe auth token"
$body = @{
    title = $CommitMessage
    head = $BranchName
    base = $BaseBranch
    body = "Chemin doré BDCP — push feat/* automatisé, pas de HITL requis."
} | ConvertTo-Json

$prResponse = Invoke-RestMethod -Uri "https://api.github.com/repos/$RepoOwner/$RepoName/pulls" -Method Post -Headers @{"Authorization"="token $token"; "Accept"="application/vnd.github.v3+json"} -Body $body
$prNumber = $prResponse.number
$prHtmlUrl = $prResponse.html_url
Write-Host "[GOLDEN-PATH] PR #$prNumber créée : $prHtmlUrl" -ForegroundColor Green

Write-Host "[GOLDEN-PATH] Étape 5/6 — Merge de la PR via API GitHub directe" -ForegroundColor Cyan
Invoke-RestMethod -Uri "https://api.github.com/repos/$RepoOwner/$RepoName/pulls/$prNumber/merge" -Method Put -Headers @{"Authorization"="token $token"; "Accept"="application/vnd.github.v3+json"}
Write-Host "[GOLDEN-PATH] PR #$prNumber merger" -ForegroundColor Green

Write-Host "[GOLDEN-PATH] Étape 6/6 — Nettoyage de la branche" -ForegroundColor Cyan
git -C $RepoRoot checkout $BaseBranch
git -C $RepoRoot branch -d $BranchName
git -C $RepoRoot push origin --delete $BranchName

Write-Host "[GOLDEN-PATH] Chemin doré terminé avec succès." -ForegroundColor Green
