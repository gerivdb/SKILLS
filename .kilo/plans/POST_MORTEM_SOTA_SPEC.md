# POST_MORTEM_SOTA_PLAN — Plan d'implémentation détaillé en 2 axes

**Statut :** ready-for-implementation  
**Version :** 2.0.0  
**Date :** 2026-12-14  
**Propriétaire :** GOVERNANCE-HUB / standards  
**IntentHash :** 0xPOST_MORTEM_SOTA_SPEC_20261214  
**Plan file :** `.kilo/plans/POST_MORTEM_SOTA_SPEC.md`

---

## 0. Contexte & Problème Résolu

Une routine post-mortem (`post-mortem-verify-sync.ps1`) déclarait un dépôt « working tree propre » alors que Kilo Desktop / VS Code Source Control détectait 24 changements non commités à l'intérieur de deux submodules trackés (`cdp-manifest-auto-fixer`, `mcp-google-appscript`).

**Cause racine :** `git status --porcelain` au niveau du dépôt parent agrège tout le contenu d'un submodule en une seule entrée (` M <submodule>`). Le gate ne filtre que ce niveau parent et ignore l'intérieur des submodules, créant un angle mort.

**Effet « vendre la peau de l'ours » :** confusion entre « 0 dirty hors submodules dans le repo parent » et « 0 changement dans l'espace de travail ».

---

## 1. État des lieux (déjà réalisé)

| Élément | Chemin | Statut |
|---------|--------|--------|
| Spécification SOTA | `.kilo/plans/POST_MORTEM_SOTA_SPEC.md` | ✅ Rédigée |
| Gate `post-mortem-verify-sync.ps1` | `scripts/post-mortem-verify-sync.ps1` | ✅ Corrigé (typo + verdict PASS_WITH_EXCEPTIONS + inspection récursive) |
| Commit poussé | `origin/main` (`1872a45`) | ✅ Fait |
| Repos SOT (unified-design, GOVERNANCE-HUB, SKILLS) | `known_repositories.yaml` | ✅ Confirmés |
| Submodules keep | `cdp-manifest-auto-fixer`, `mcp-google-appscript` | ✅ Gitlinks trackés (mode 160000) |

---

## 2. Axe 1 — Contrat canonique L0 dans `unified-design`

**Objectif :** Sortir la spécification SOTA du dossier local `.kilo/plans/` de `SKILLS` pour en faire un contrat canonique L0 applicable à tout ENV2.

### Pré-requis
- Le répertoire `D:\DO\WEB\TOOLS\L0-CANON\unified-design\` existe (confirmé dans `known_repositories.yaml`, `gerivdb/unified-design`, strate L0-CANON, layer N+1, `do_not_create: true`).
- Le sous-manifeste `L0-CANON.yaml` référence déjà `unified-design`.

### Étapes

#### A1-1 — Créer le répertoire `contracts/` s'il n'existe pas

```
D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\
```

#### A1-2 — Créer le contrat d'invariant `post-mortem-sota.yaml`

**Fichier cible :** `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\post-mortem-sota.yaml`

Contenu attendu, structuré par couche :

**Couche Méta-Engineering (Principes Premiers & Invariants) :**
- Invariant de bijection : État IDE == État Gate, zéro angle mort. Si un outil tiers (IDE, Desktop) voit `N` fichiers modifiés et le gate en voit `0`, l'invariant est violé → `INTEGRITY_DRIFT`, jamais `OK`.
- Règle *Fail-Closed* par défaut : toute dépendance absente, timeout, submodule non inspectable, ou exception non classifiée produit `DEFER` / `ESCALATE`, jamais `allow` ou `OK`.
- Séparation stricte des régimes : chaque vérification appartient à un régime clair — **Repo Parent** vs **Submodules / Worktrees** vs **Environnement**. Interdiction de sommer dans un seul `ExpectedDirty`.

**Couche Engineering (Mécanique & Implémentation) :**
- Inspection récursive bornée obligatoire : le gate doit inspecter le repo parent + chaque submodule/worktree déclaré (`git -C <subpath> status --porcelain`). Résultat : vecteur structuré, jamais scalaire agrégé.
- Vérification nominative + mode gitlink (`160000`) : chaque entrée « keep » vérifiée par nom exact, type git (`git ls-files --stage` = `160000`) et delta attendu. Interdiction des compteurs numériques seuls (`-ExpectedDirty N` sans vérification nominative).
- Preuves négatives obligatoires : chaque routine LOOPX / M3 Loop accompagnée d'au moins 1 preuve positive (`PASS` nominal) et 1 preuve négative (rejet prouvé sur injection de faute).

**Couche Design (UX / DX des Verdicts) :**
- Taxonomie à 4 états : `PASS`, `PASS_WITH_EXCEPTIONS`, `DEFER`, `BLOCKED`.
- Interdiction formelle d'afficher `working tree propre` si `submodules_dirty > 0`.
- Hiérarchie d'information : Ligne 1 = Verdict + Hash SHA-256 + Timestamp UTC ; Ligne 2 = Delta exact par périmètre (Parent / Submodules / Remote).

**Couche Opérations (LOOPX / M3 Loop) :**
- Cycle : Pré-flight (T0) → Exécution bornée au périmètre de l'IntentHash → Post-mortem différentiel (T1 - T0) → Preuve scellée (DAX / RHAI, `hash_chain` + `verification_hash`) archivée dans le CHECK HUB (`PULSE` / `ARGUS`).

#### A1-3 — Référencer le contrat dans `GOVERNANCE-HUB`

- Mettre à jour `AGENTS.md` ou `multi-repo-governance.yaml` dans `GOVERNANCE-HUB` pour rendre le contrat opposable aux gates de tous les dépôts ENV2.
- Le contrat devient la source de vérité pour tout gate post-mortem dans l'écosystème.

### Critères de succès Axe 1
- [ ] Le fichier `post-mortem-sota.yaml` existe et est committé dans `unified-design/contracts/`.
- [ ] Le contrat est référencé dans `GOVERNANCE-HUB` (AGENTS.md ou multi-repo-governance.yaml).
- [ ] Tous les dépôts ENV2 peuvent s'y référer comme source de vérité pour leurs gates post-mortem.

---

## 3. Axe 2 — Résolution des 24 changements non commités (`SKILLS` & Submodules)

**Objectif :** Éliminer la divergence entre Kilo Desktop (24 changements) et le gate `post-mortem-verify-sync.ps1`.

### Pré-requis
- Le repo `SKILLS` est à jour sur `origin/main` (commit `1872a45` poussé).
- Les 2 submodules sont des gitlinks trackés (mode `160000`) : `cdp-manifest-auto-fixer`, `mcp-google-appscript`.

### Étapes

#### A2-1 — Auditer les 24 fichiers dans chaque submodule

```powershell
# Lister exactement les changements dans chaque submodule
git -C "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-manifest-auto-fixer" status --short
git -C "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\mcp-google-appscript" status --short
```

#### A2-2 — Trier chaque entrée selon 3 catégories

| Catégorie | Critère | Action |
|-----------|---------|--------|
| **À commiter** | Code/config utile modifié dans le submodule | `git add` + `git commit` dans le submodule |
| **À ignorer** | Artefacts de build, logs, caches (`.pytest_cache`, `__pycache__`, `.vscode/`) | Ajouter au `.gitignore` du submodule |
| **À nettoyer** | Fichiers temporaires ou résidus de test | `git restore` / suppression après accord HITL |

#### A2-3 — Synchroniser le repo parent `SKILLS`

- Si des commits ont été faits dans les submodules, mettre à jour les pointeurs gitlink dans le parent : `git add <submodule_path>` + `git commit`.
- Ou nettoyer le working tree si les changements sont résiduels et non utiles.

#### A2-4 — Relancer le gate et vérifier la convergence

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "scripts/post-mortem-verify-sync.ps1" -Repo "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" -ExpectedDirty 2
```

Résultat attendu : `STATUT: PASS_WITH_EXCEPTIONS` ou `STATUT: OK` sans contradiction, et Kilo Desktop affiche le même décompte que le gate (0 changement inattendu).

### Critères de succès Axe 2
- [ ] Les 24 fichiers sont triés (committés, ignorés, ou nettoyés).
- [ ] Le repo parent `SKILLS` affiche `0` changement inattendu.
- [ ] Kilo Desktop et le gate convergent vers le même décompte.
- [ ] Le gate retourne `PASS_WITH_EXCEPTIONS` ou `OK` sans contradiction (pas d'ALERT suivi d'OK).

---

## 4. Pré-requis transverses

- Aucun profil Chromium temporaire (ADR Profil 2 uniquement, port CDP 9222).
- `git ls-files --stage` disponible pour vérifier le type gitlink des submodules.
- Le contrat SOTA (Axe 1) doit exister avant que l'Axe 2 ne puisse y faire référence (recommandé mais non bloquant pour l'exécution technique de l'Axe 2).

---

## 5. Critères de succès globaux & Livrables

| Livrable | Chemin | Statut cible |
|----------|--------|--------------|
| Contrat canonique L0 | `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\post-mortem-sota.yaml` | Créé + committé |
| Référence dans GOVERNANCE-HUB | `AGENTS.md` ou `multi-repo-governance.yaml` | Mis à jour |
| Submodule `cdp-manifest-auto-fixer` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-manifest-auto-fixer` | 0 changement inattendu |
| Submodule `mcp-google-appscript` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\mcp-google-appscript` | 0 changement inattendu |
| Repo parent `SKILLS` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` | Gitlinks à jour, sync OK |
| Gate `post-mortem-verify-sync.ps1` | `scripts/post-mortem-verify-sync.ps1` | Retourne `PASS_WITH_EXCEPTIONS` ou `OK` sans contradiction |

---

## 6. Ordre d'exécution recommandé

L'**Axe 1** doit précéder l'**Axe 2** : le contrat canonique L0 doit exister avant que les dépôts ne s'y réfèrent comme source de vérité. Cependant, l'**Axe 2** peut être démarré en parallèle car il concerne l'exécution technique directe sur `SKILLS` et ses submodules.

**Séquence suggérée :**
1. Axe 1 : Créer `post-mortem-sota.yaml` dans `unified-design/contracts/`.
2. Axe 1 : Référencer le contrat dans `GOVERNANCE-HUB`.
3. Axe 2 : Auditer et trier les 24 fichiers dans les 2 submodules.
4. Axe 2 : Synchroniser le repo parent `SKILLS` (gitlinks).
5. Axe 2 : Relancer le gate et vérifier la convergence Kilo Desktop ↔ gate.

---

## 7. Références

- **ADR** : ADR-2026-12-07-001-CHROMIUM-PROFILE2-AGENTIQUE.md (profil Chromium 2)
- **ADR** : ADR-2026-11-16-002-ISOLATION-FIRST (un fichier par commit)
- **Règle** : `hotl-execution-guardrails.md` (zone verte / zone rouge)
- **Règle** : `rule-non-subchain-assertions.md` (ancrage, hash SHA-256, timestamp UTC)
- **Règle** : `verbatim-fidelity.md` (texte exact, pas de paraphrase)
- **SOT** : `known_repositories.yaml` (L0-CANON, L4-TOOLS sous-manifestes)

---

*Fin du plan.*