# SKILL — cross-platform-hook-doctor

## Description
Compétence L4 de diagnostic et réparation des hooks Git multiplateforme. Génère des wrappers PowerShell propres pour `.githooks/pre-commit` et `.githooks/pre-push`, supprimant le besoin de `--no-verify` sous Windows.

## Rôle
Détecte les hooks `.githooks/` incompatibles Windows/PowerShell et génère des wrappers `pwsh` natifs (sans interface graphique, `-WindowStyle Hidden`, `-NoProfile -ExecutionPolicy Bypass`) pour que les hooks s'exécutent de manière fiable sur tous les systèmes.

## Capacités exposées
- `diagnose` — Liste les hooks et signale ceux sans wrapper pwsh / incompatibles
- `generate` — Génère `.githooks/pre-commit.ps1` et `.githooks/pre-push.ps1`, met à jour les shims shell

## Déclencheurs (invoke_when)
- `diagnose` — Quand un hook Git échoue silencieusement sous Windows
- `generate` — Avant tout `git commit` / `git push` nécessitant les hooks de gouvernance
- `cross-platform-hook-doctor` — Hook `.githooks` manquant son wrapper pwsh

## Dépendances
- `.githooks/pre-commit` (shim shell existant)
- `.githooks/pre-push` (shim shell existant)
- `.githooks/pre-commit.ps1` (wrapper PowerShell — généré par ce skill)
- `.githooks/pre-push.ps1` (wrapper PowerShell — généré par ce skill)
- Règle `shell-only-no-interactive` (pas de `pwsh -Command` interactif)

## Règles de gouvernance
- Aucun appel interactif (`pwsh -Command`, `powershell -Command` interdit) — utiliser `cmd /c powershell -NoProfile -ExecutionPolicy Bypass -File ...`
- Pas de fenêtre console visible pour les sous-processus (règle `win32-hidden-window-enforcement`)
- Sauvegarde `.bak` de tout hook existant avant écrasement
- Hash SHA-256 + timestamp UTC sur chaque wrapper généré (preuve matérielle)

## Fichiers
- `hook-doctor.ps1` — Script de diagnostic + génération de wrappers
- `.githooks/pre-commit.ps1` (généré) — Wrapper PowerShell du pre-commit
- `.githooks/pre-push.ps1` (généré) — Wrapper PowerShell du pre-push
- `.githooks/pre-commit` (shim shell mis à jour) — Invoque le wrapper ps1 via `cmd /c`

## Gouvernance
- Préfixe de commit `[HOOK]` pour toute modification de hook
- ADR : ADR-HOOK-DOCTOR
- IntentHash : 0xHOOK_DOCTOR_20261215
