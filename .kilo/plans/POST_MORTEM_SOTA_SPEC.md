# POST_MORTEM_SOTA_SPEC — Spécification Canonique des Routines Post-Mortem

**Statut :** draft  
**Version :** 1.0.0  
**Date :** 2026-12-14  
**Propriétaire :** GOVERNANCE-HUB / standards  
**IntentHash :** 0xPOST_MORTEM_SOTA_SPEC_20261214

---

## 1. Contexte & Problème Résolu

Une routine post-mortem (`post-mortem-verify-sync.ps1`) déclarait un dépôt « working tree propre » alors que Kilo Desktop / VS Code Source Control détectait 24 changements non commités à l'intérieur de deux submodules trackés (`cdp-manifest-auto-fixer`, `mcp-google-appscript`).

**Cause racine :** `git status --porcelain` au niveau du dépôt parent agrège tout le contenu d'un submodule en une seule entrée (` M <submodule>`). Le gate ne filtre que ce niveau parent et ignore l'intérieur des submodules, créant un angle mort.

**Effet « vendre la peau de l'ours » :** confusion entre « 0 dirty hors submodules dans le repo parent » et « 0 changement dans l'espace de travail ».

---

## 2. Méta-Engineering (Principes Premiers & Invariants)

### M-1 — Zéro assertion déclarative
Un état « propre », « synchronisé » ou « OK » n'est jamais déclaré par un texte ou un compteur agrégé. Il est **démontré** par une chaîne causale fermée :

```
Observation → Invariant → Preuve → Verdict
```

### M-2 — Bijection État Réel ↔ État Rapporté
Si un outil tiers (IDE, Desktop) voit `N` fichiers modifiés et le gate en voit `0`, l'invariant de bijection est violé → le système s'auto-invalide (`INTEGRITY_DRIFT`), jamais `OK`.

### M-3 — Fail-Closed par défaut
Toute dépendance absente, timeout, submodule non inspectable, ou exception non classifiée produit `DEFER` / `ESCALATE`, jamais `allow` ou `OK`.

### M-4 — Séparation stricte des périmètres
Chaque vérification appartient à un périmètre clair : **Repo Parent** vs **Submodules / Worktrees** vs **Environnement**. On ne somme pas des pommes et des poires dans un seul `ExpectedDirty`.

### M-5 — Vérification nominative et hashée
Tolérer une exception exige de vérifier **le nom exact**, **le type** (gitlink `160000` vs untracked) et **le delta attendu**. Un compteur `-ExpectedDirty` seul est interdit.

---

## 3. Taxonomie de Verdicts (4 États)

| État | Signification | Action requise |
|------|---------------|----------------|
| `PASS` | 0 écart, 0 exception. Tout est nominal. | Continuer |
| `PASS_WITH_EXCEPTIONS` | 0 écart hors baseline nominativement prouvée. Affiche explicitement le détail des exceptions. | Continuer avec documentation |
| `DEFER` | Dépendance externe indisponible (remote, JEVX, submodule introuvable). | Reprise requise |
| `BLOCKED` | Écart réel détecté (fichier non autorisé, divergence ahead/behind, violation d'invariant). | Nettoyer, rollback, ou alerte |

---

## 4. Mécanique d'Inspection (Engineering)

### 4.1. Inspection récursive bornée (Zero Blind-Spot)

Le gate doit inspecter **le repo parent + chaque submodule / worktree déclaré** :

```powershell
# Exemple d'inspection structurée
$parentDirty = git -C $Repo status --porcelain | Measure-Object -Line
foreach ($sub in $DeclaredSubmodules) {
    $subDirty = git -C "$Repo/$sub" status --porcelain | Measure-Object -Line
    # Résultat vecteur structuré, jamais scalaire agrégé
}
```

Résultat attendu : vecteur structuré, ex. :

```json
{
  "parent_dirty": 0,
  "submodules": {
    "cdp-manifest-auto-fixer": 18,
    "mcp-google-appscript": 6
  },
  "remote": { "ahead": 0, "behind": 0 }
}
```

### 4.2. Vérification nominative des exceptions (Anti-masquage)

Chaque entrée « keep » doit être vérifiée par son nom exact, son type git et son delta attendu :

```powershell
foreach ($k in $ExpectedKeep) {
    $entry = $statusLines | Where-Object { $_ -match "^( M| M|\?\?)\s+$k" }
    if (-not $entry) { → BLOCKED (exception attendue absente) }
    # Vérifier que le submodule existe bien en tant que gitlink (mode 160000)
    $type = git ls-files --stage "$k" | Select-Object -First 1
    if ($type -notmatch "160000") { → BLOCKED (type inattendu) }
}
```

### 4.3. Preuves négatives obligatoires

Chaque routine LOOPX / M3 Loop doit être accompagnée :
1. D'au moins **1 preuve positive** (`PASS` nominal vérifié).
2. D'au moins **1 preuve négative** (rejet prouvé sur injection de faute : fichier dirty imprévu, remote down, submodule manquant).

---

## 5. Design UX / DX (Progressive Disclosure)

### 5.1. Hiérarchie de l'information

1. **Ligne 1 :** Verdict + Hash de preuve SHA-256 + Timestamp UTC.
2. **Ligne 2 :** Delta exact par périmètre (Parent / Submodules / Remote).
3. **Détails :** Uniquement les anomalies (top 20), jamais de bruit sur ce qui est nominal.

### 5.2. Exemple de sortie correcte

```
[POST-MORREM] STATUT: PASS_WITH_EXCEPTIONS | hash=abc123... | ts=2026-12-14T23:15:00Z
[POST-MORREM] Delta: parent_dirty=0 | submodules={cdp-manifest-auto-fixer:18, mcp-google-appscript:6} | remote={ahead:0, behind:0}
[POST-MORREM] Exceptions: 2 submodules keep — 24 fichiers internes non commités (documentés)
```

Jamais : « working tree propre » quand des fichiers existent réellement dans les sous-dépôts.

---

## 6. Cycle de Vie LOOPX / M3 Loop

### 6.1. Pré-flight (Avant action)
Snapshot de l'état initial (`T0`) : `HEAD`, dirty parent, dirty submodules, ahead/behind remote.

### 6.2. Exécution (Pendant)
Mutation bornée au périmètre de l'IntentHash de la session.

### 6.3. Post-mortem (Après action)
Comparaison différentielle `T1 - T0` :
- Tout changement apparu hors périmètre de l'IntentHash → `BLOCKED` + rollback/alerte automatique.
- Génération d'une preuve DAX / RHAI scellée (`hash_chain` + `verification_hash`) archivée dans le **CHECK HUB** (`PULSE` / `ARGUS`).

---

## 7. Implémentation de Référence (SKILLS repo)

Les fichiers suivants appliquent déjà partiellement cette spécification :

| Fichier | Rôle | Statut |
|---------|------|--------|
| `scripts/post-mortem-verify-sync.ps1` | Gate de vérification sync | V1 implémenté — inspection récursive submodules OK, verdict PASS_WITH_EXCEPTIONS à corriger |
| `git-pre-push-routine/SKILL.md` | Routine pré-push récurrente | ÉTAPE-0 utilise `-ExpectedDirty 2` + vérification nominative |

### 7.1. Correction requise sur `post-mortem-verify-sync.ps1`

**Écart constaté à l'exécution :** le script affiche `ALERT: working tree sale` puis `STATUT: OK — repo synchronisé, working tree propre` dans la même exécution quand le dirty correspond exactement aux 2 submodules keep.

**Cause :** la section `# 7. Result` ne distingue pas le cas `dirtyCount -gt 0` + `realDirtyCount -eq 0` + `keepFound.Count -gt 0` (PASS_WITH_EXCEPTIONS) du cas `dirtyCount -eq 0` (OK).

**Correction attendue :**
1. Remplacer `[POST-MORREM]` par `[POST-MORTEM]` (typo) dans toutes les lignes de sortie.
2. Ne pas afficher `ALERT: working tree sale` quand `realDirtyCount -eq 0` et que toutes les entrées sont dans les keep nominatifs.
3. Afficher `PASS_WITH_EXCEPTIONS ($N known keep — $X fichiers internes submodules non commités, documentés)` dans ce cas.
4. Afficher `OK — repo synchronisé, working tree propre` uniquement quand `dirtyCount -eq 0`.
5. Afficher `BLOQUÉ — nettoyer avant tout nouveau sync` uniquement quand `realDirtyCount -gt 0` ou divergence `ahead/behind`.

**À venir (post-spécification) :** appliquer la correction ci-dessus sur `post-mortem-verify-sync.ps1` section `# 7. Result`.

---

## 8. Références

- **ADR** : ADR-2026-12-07-001-CHROMIUM-PROFILE2-AGENTIQUE.md (profil Chromium 2)
- **ADR** : ADR-2026-11-16-002-ISOLATION-FIRST (un fichier par commit)
- **Règle** : `hotl-execution-guardrails.md` (zone verte / zone rouge)
- **Règle** : `rule-non-subchain-assertions.md` (ancrage, hash SHA-256, timestamp UTC)
- **Règle** : `verbatim-fidelity.md` (texte exact, pas de paraphrase)

---

*Fin de spécification.*