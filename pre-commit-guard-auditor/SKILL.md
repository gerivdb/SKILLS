---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_PRE_COMMIT_GUARD_AUDITOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/pre-commit-guard-auditor/SKILL.md
path: pre-commit-guard-auditor
name: pre-commit-guard-auditor
description: "Audite les hooks .githooks/*.ps1 pour détecter les motifs invalides (ex: comparaison %an nom auteur avec motif email, regex dangereux, chemins relatifs). Produit un rapport d'anomalies et un correctif proposé."
trigger: pre_commit_guard_auditor
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: pre-commit-guard-auditor-001
timestamp: "2026-11-30T05:24:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-PRE-COMMIT-GUARD-AUDITOR-001"
---

# pre-commit-guard-auditor

## Objectif

Auditer les hooks de pré-commit (`.githooks/*.ps1`) pour détecter les motifs invalides qui bloquent faussement tous les commits ou laissent passer des commits étrangers.

Détecte notamment :
- Comparaison de `%an` (nom auteur, ex: `gerivdb`) avec un motif d'email (`gerivdb@users.noreply.github.com`) → ne matche jamais, bloque tout
- Patterns `-replace` dangereux avec `""` ou `$&` (règle PowerShell Regex Safety)
- Chemins relatifs non absolus (règle Explicit Path Compliance)
- Appels interactifs `pwsh -Command` / `powershell -File` (règle Shell-Only)

## Déclencheur

- `pre_commit_guard_auditor` — audit des hooks avant tout commit
- Échec répété de pre-commit avec `GIT_HISTORY_FOREIGN` ou motifs similaires
- Ajout ou modification d'un hook `.githooks/*.ps1`

## Prérequis

- Accès en lecture au répertoire `.githooks/` du dépôt cible
- PowerShell 7+ pour analyser les scripts .ps1

## GESTES (séquence atomique)

### GESTE-1 — Lister les hooks

```powershell
Get-ChildItem -LiteralPath "<repo>\.githooks\*.ps1" -Name
```

### GESTE-2 — Détecter motif invalide auteur vs email

Rechercher dans chaque `.ps1` :
- `%an` utilisé avec `-match` ou `-notmatch` contre un motif contenant `@` (email)
- Remplacement proposé : utiliser `%ae` (email auteur) ou comparer le nom avec un motif de nom (`^gerivdb$`)

### GESTE-3 — Détecter patterns PowerShell dangereux

- `-replace 'pattern', '""'` → risque de suppression
- `-replace` en chaîne sans vérification intermédiaire
- `pwsh -Command` / `powershell -File` sans `-WindowStyle Hidden`

### GESTE-4 — Rapport d'anomalies

Produire un rapport listant :
- Fichier hook, ligne, motif détecté, sévérité, correctif proposé

## Règles d'or

- Un hook qui bloque tous les commits est aussi grave qu'un hook qui n'en bloque aucun
- Toute anomalie détectée doit avoir un correctif proposé avant validation
- L'audit doit être répété après chaque modification de hook

## Preuve d'exécution

- Date/heure : 2026-11-30T05:24:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_PRE_COMMIT_GUARD_AUDITOR_20261130
- Anomalie corrigée : `.githooks/pre-commit.ps1` ligne 50 (`%an` → motif `^gerivdb$`)
- Commit correctif : `045af96`

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Script audit | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\pre_commit_guard_auditor.py` (à créer) |
| Hook audité | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\.githooks\pre-commit.ps1` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pre-commit-guard-auditor/SKILL.md` |
