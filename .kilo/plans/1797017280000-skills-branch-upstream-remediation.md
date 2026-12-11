# Plan — Remédiation des branches SKILLS (upstream manquant, divergence origin/main, taxonomie ALFRED)

## Contexte

- **Repo** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS`
- **Remote origin** : `https://github.com/gerivdb/SKILLS.git`
- **Branches locales** : 28
- **Remote-tracking (origin/)** : 14
- **SOT** : `gerivdb/SKILLS` référencé dans `known_repositories.yaml` → `sot/L4-TOOLS.yaml` (L4-TOOLS, `do_not_create: true`, `local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS`)
- **État actuel** : aucune branche n'est synchronisée avec `origin/main`. 26/28 branches n'ont aucun upstream configuré. Toutes les branches sont simultanément `ahead` et `behind` vs `origin/main`.

## Références de gouvernance (PRD-MOC / règles Kilo)

| Référence | Chemin | Statut | Contrainte applicable au plan |
|-----------|--------|--------|------------------------------|
| PRD-MOC-BRANCH-TAXONOMY-ENFORCEMENT-20260922 | `GOVERNANCE-HUB/PRD-MOC/PRD-MOC-BRANCH-TAXONOMY-ENFORCEMENT-20260922.md` | implemented | Pattern branche obligatoire : `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$` (ex: `feat/env2-lxc-network-001`). Guard 6 = blocage pré-push si non conforme. Exemptions : `main`, `dev`. |
| PRD-MOC-CDP-PRE-EXECUTION-GATE-...-GIT-FLOW-20261208 | `GOVERNANCE-HUB/PRD-MOC/PRD-MOC-CDP-PRE-EXECUTION-GATE-DAX-SLM-CITIZENS-SKILLS-GIT-FLOW-20261208.md` | implemented | Git Flow Autonome : git-sync-scan → git-atomic-committer → git-push-orchestrator → git-branch-lifecycle → git-remote-sync-manager → preuve DAX `git_proofs` via `record_git_proof.py`. Citoyens VEX : `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon`. |
| PRD-MOC-CLOSEOUT-AUTOPOIETIC-M3-20261124 | `GOVERNANCE-HUB/PRD-MOC/PRD-MOC-CLOSEOUT-AUTOPOIETIC-M3-20261124.md` | proposed | Close-out en fin de session, atomic commit max 3 fichiers, preuve matérielle DAX, JEVX rate-limited. |
| zero-manual-proper-name | `.kilocode/rules/zero-manual-proper-name.md` | proposed | Interdit de taper les noms propres à la main ; copier depuis SOT (`known_repositories.yaml`). |
| git-atomic-commit | `.kilocode/rules/git-atomic-commit.md` | — | Max 3 fichiers par commit, message conventional. |
| git-remote-safety | `.kilocode/rules/git-remote-safety.md` | — | Vérifier remote, branche, historique distant avant push. |
| session-boot-sequence BOOT-3bis | `.kilocode/rules/session-boot-sequence.md` | — | Détection des branches orphelines sans PR (LLUX 2026-08-28). |
| adr-governance-gate | `.kilocode/rules/adr-governance-gate.md` | — | ADR requis pour décision d'impact transverse. |

## Vibe architecturale — Think / Do / Check appliquée à ce plan

**Think (conception, méta-design)** : `unified-design/` en L0-CANON est l'atlas qui conceptualise. Il contient `designs/` (343 entrées), `meta-design.yaml`, `META-DESIGN.md`, les piliers SDD/TCE/MAG/CD, les invariants, les règles transversales, les patterns d'atome. C'est la couche qui **définit** ce qui doit être fait, pourquoi, et sous quelles contraintes.

**Engineering (conception technique)** : n'existe **pas** comme dossier dédié dans `unified-design/`. C'est une lacune. L'ingénierie devrait traduire un design en spécifications d'implémentation (contrats, schémas, signatures d'API, flux de données) avant que les skills ne les codent. Dans ce plan, l'ingénierie explicite = Phase 0 bis qui crée les designs manquants et leurs specs techniques dans `unified-design/` avant tout Do.

**Do (réalisation)** : les **skills** (`gerivdb/SKILLS`) et les **citizens** (VEX `vex.yaml`) sont les exécutants. Un skill L4 (`git-branch-lifecycle`, `git-push-orchestrator`, `git-remote-sync-manager`, `git-atomic-committer`) réalise opérationnellement ce qu'un design conceptualise. Un citizen VEX (`git-push-sentinel`, `git-repo-guardian`) maintient en vie le processus résident.

**Primitives (fondation déterministe)** : `unified-design/primitives/` contient les briques atomiques (safe-action-gate, ecosystem-meta-coherence-gate, primitive-atomicity-contract, etc.). Ce sont les briques sans LLM, traçables, versionnées, sur lesquelles s'appuient skills et citizens.

**Règle d'or de ce plan** : aucune action git ne doit être une improvisation inline. Chaque phase doit pouvoir être tracée jusqu'à un design dans `unified-design/designs/` et réalisée via un skill ou citizen existant, avec preuve DAX (`git_proofs`) et hash SHA-256 + timestamp UTC.

## Phase 0 bis — Think/Engineering : créer les designs manquants dans Unified-Design (prérequis obligatoire)

**Objectif** : avant toute mutation sur les branches SKILLS, créer les designs, primitives, citizens et skills manquants dans `unified-design/` et s'assurer de leur méta-cohérence. C'est la couche Think/Engineering qui précède tout Do.

### 0.1 — Créer le dossier `engineering/` s'il n'existe pas

`D:\DO\WEB\TOOLS\L0-CANON\unified-design\engineering/` doit héberger les specs techniques de traduction design → implémentation (contrats, schémas, flux de données) pour le git-flow et l'upstream-remediation.

### 0.2 — Designs à créer dans `unified-design/designs/`

| Design | Chemin | Rôle |
|--------|--------|------|
| `git-upstream-remediation` | `designs/git-upstream-remediation/design.yaml` | Design canonique de remédiation upstream : audit ahead/behind, configuration upstreams, push/suppression branches, principe de précaution |
| `git-branch-lifecycle` | `designs/git-branch-lifecycle/design.yaml` | Design du cycle de vie branche : création, rename taxonomie ALFRED, suppression protégée, merge |
| `git-remote-sync-manager` | `designs/git-remote-sync-manager/design.yaml` | Design du sync remote : fetch, rebase/merge, vérification divergence |
| `git-push-orchestrator` | `designs/git-push-orchestrator/design.yaml` | Design du push orchestré : vérification remote, divergence, secrets, preuve DAX |

Chaque design doit déclarer : `version`, `name`, `inherits`, `capabilities`, `design_version`, `intent_hash`, `profile`, `consumers`.

### 0.3 — Primitives à créer dans `unified-design/primitives/`

| Primitive | Chemin | Rôle |
|-----------|--------|------|
| `git-ahead-behind-audit` | `primitives/git-ahead-behind-audit.yaml` | Audit déterministe ahead/behind par branche vs remote |
| `git-branch-taxonomy-validate` | `primitives/git-branch-taxonomy-validate.yaml` | Validation pattern ALFRED `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$` |
| `git-upstream-config` | `primitives/git-upstream-config.yaml` | Configuration upstream protégé (set-upstream-to) |
| `git-dirty-state-check` | `primitives/git-dirty-state-check.yaml` | Vérification uncommitted/pending changes avant opération sérieuse |

### 0.4 — Citizen VEX à créer dans `unified-design/citizens/`

| Citizen | Chemin | Rôle |
|---------|--------|------|
| `git-upstream-sentinel` | `citizens/git-upstream-sentinel/citizen.yaml` | Surveillance des upstreams git, détection divergence origin/main, alerte dirty state |

### 0.5 — Skills L4 à créer ou maj dans `unified-design/skills/` et `gerivdb/SKILLS`

| Skill | Chemin | Action |
|-------|--------|--------|
| `git-branch-upstream-configurer` | `unified-design/skills/git-branch-upstream-configurer/SKILL.md` + `gerivdb/SKILLS/git-branch-upstream-configurer/` | Créer : configurer upstreams manquants |
| `git-ahead-behind-auditor` | `unified-design/skills/git-ahead-behind-auditor/SKILL.md` + `gerivdb/SKILLS/git-ahead-behind-auditor/` | Créer : auditer ahead/behind par branche |
| `git-branch-lifecycle` | `gerivdb/SKILLS/git-branch-lifecycle/` | Maj si nécessaire : ajouter rename taxonomie + suppression protégée |
| `git-push-orchestrator` | `gerivdb/SKILLS/git-push-orchestrator/` | Maj si nécessaire : ajouter push avec vérification dirty state |
| `git-remote-sync-manager` | `gerivdb/SKILLS/git-remote-sync-manager/` | Maj si nécessaire : ajouter merge (pas rebase forcé) |
| `git-atomic-committer` | `gerivdb/SKILLS/git-atomic-committer/` | Maj si nécessaire : max 3 fichiers, conventional commit |

Citizens VEX existants à réutiliser : `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon`.

### 0.6 — Méta-cohérence et ADR

- Vérifier que chaque nouveau design respecte `meta-design.yaml` (champs requis : `version`, `name`, `inherits`, `capabilities`, `design_version`, `intent_hash`).
- Vérifier cohérence avec `META-DESIGN.md` (piliers SDD/TCE/MAG/CD, règles transversales).
- Si impact transverse (création de designs + citizens + skills cross-repo) → créer un ADR backing (adr-governance-gate) avant exécution.
- Enregistrer chaque nouvelle entité dans DAX (`skills_database.db`) avec preuve matérielle.

**Livrables Phase 0 bis** : designs créés, primitives créées, citizen créé, skills créés/maj, méta-cohérence vérifiée, ADR si requis.

---

## Problèmes structurels identifiés

| ID | Problème | Preuve | Référence gouvernance |
|----|----------|--------|----------------------|
| P1 | 26 branches locales sans upstream configuré → ahead/behind invisible, push/pull ambigus | `git for-each-ref --format='%(upstream:trackshort)'` vide pour 26 branches | PRD-MOC Git Flow |
| P2 | `main` local `behind` 593 commits vs `origin/main` ; pas d'upstream | `git rev-list --count main..origin/main = 593` | PRD-MOC Git Flow |
| P3 | Divergence complète : chaque branche `ahead` (67–590) et `behind` (643–1166) vs `origin/main` | tableau ci-dessous | PRD-MOC Git Flow |
| P4 | 16 branches locales sans équivalent `origin/` → **poussées vers origin** (principe de précaution, jamais de suppression définitive sans sauvegarde) | `git branch` vs `git for-each-ref refs/remotes/origin/` | BOOT-3bis, PR Lifecycle Gate |
| P5 | Seules 2 branches ont un upstream : `feat/citizen-registry-v7`, `feat/m3-citizen-skills` | `git branch -vv` | PRD-MOC Git Flow |
| P6 | **Majorité des branches non conformes à la taxonomie ALFRED** `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$` → bloquées au pré-push par Guard 6 | voir analyse ci-dessous | PRD-MOC Branch Taxonomy |
| P7 | **Aucun design parent dans Unified-Design (L0)** pour la remédiation upstream/git-branch-lifecycle → résolu par Phase 0 bis | pas de dossier `engineering/`, pas de design `git-upstream-remediation` | Meta-Design / Vibe Think-Do-Check |
| P8 | **4 stashs en attente** contenant du travail non poussé → risque de perte si supprimés sans audit | `git stash list` affiche 4 stashs (interception-log-wip, CLAWX-Validator, dax-skills-registration, skills-worktree-engineering) | Principe de précaution / BOOT-3bis |
| P9 | **`interception-log.txt` en dirty state persistant** → re-modifié par le hook ECOS Test Daemon après chaque commit | `git status --short` affiche ` M interception-log.txt` après chaque commit | PRD-MOC Git Flow / zéro modification silencieuse |
| P10 | **Aucune routine d'audit pré-push récurrente** → risque de régression (branches sans upstream, dirty state non vérifié) | Pas de skill/citizen dédié à l'audit pré-push automatisé | PRD-MOC Git Flow / design-ops-loop |
| P11 | **Branches feature `behind` origin/main (643–1166 commits)** → divergence structurelle non résorbée, nécessite PR review individuelle | `git rev-list --count <branche>..origin/main` | PRD-MOC Git Flow / PR Lifecycle Gate |

### Détail ahead/behind par branche (vs origin/main)

```
main                                          | ahead=0     behind=593   | track=(aucun)
skills/migrate-2026-05-26                     | ahead=22    behind=593   | track=(aucun)
feat/citizen-registry-v7                      | ahead=576   behind=1152  | track=origin/feat/citizen-registry-v7
feat/m3-citizen-skills                        | ahead=579   behind=1155  | track=origin/feat/m3-citizen-skills
feat/r-rapide-recherche-env2-20261202         | ahead=590   behind=1166  | track=(aucun)
feat/citizen-skills-cluster-a                 | ahead=213   behind=789   | track=(aucun)
feat/citizen-skills-cluster-b                 | ahead=213   behind=789   | track=(aucun)
feat/skills-agent-manager-pack-2-wt           | ahead=213   behind=789   | track=(aucun)
feat/skills-mistral                           | ahead=68    behind=644   | track=(aucun)
feat/s8-biz-scan-phase2                       | ahead=67    behind=643   | track=(aucun)
feature/env-capability-probe                  | ahead=94    behind=670   | track=(aucun)
feature/p15-skills-sync                       | ahead=106   behind=682   | track=(aucun)
feat/manifest-normalize-20260921              | ahead=197   behind=773   | track=(aucun)
feat/registry-rebuild-20260921                | ahead=196   behind=772   | track=(aucun)
fix/skills-brgs-separateur                    | ahead=203   behind=779   | track=(aucun)
feat/skills-registry-reconciliation           | ahead=200   behind=776   | track=(aucun)
feat/skills-agent-manager-pack-2              | ahead=209   behind=785   | track=(aucun)
feat/roadmap-phase2                           | ahead=167   behind=743   | track=(aucun)
feat/bdcp-skills                              | ahead=264   behind=840   | track=(aucun)
feat/brgs-hooks-SKILLS                        | ahead=218   behind=794   | track=(aucun)
feat/agent/forensics-fix                      | ahead=221   behind=797   | track=(aucun)
feat/agent/registry-sync                      | ahead=221   behind=797   | track=(aucun)
feat/citizen-skills-cluster-d                 | ahead=221   behind=797   | track=(aucun)
feat/gericode-act-skills                      | ahead=227   behind=803   | track=(aucun)
feat/skills-cluster-c-orchestrateur           | ahead=228   behind=804   | track=(aucun)
feat/kilo-worktree-operator-skills            | ahead=247   behind=823   | track=(aucun)
feat/skills-kilo-worktree-operator            | ahead=242   behind=818   | track=(aucun)
feat/skills-worktree-engineering              | ahead=242   behind=818   | track=(aucun)
feat/skills-worktree-crud                     | ahead=238   behind=814   | track=(aucun)
feat/wt-closeout-attestation                  | ahead=240   behind=816   | track=(aucun)
```

### Analyse conformité taxonomie ALFRED (pattern `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$`)

| Branche | Conforme | Motif |
|---------|----------|-------|
| `feat/manifest-normalize-20260921` | ✅ | feat/manifest-normalize-20260921 |
| `feat/registry-rebuild-20260921` | ✅ | feat/registry-rebuild-20260921 |
| `feat/r-rapide-recherche-env2-20261202` | ✅ | feat/r-rapide-recherche-env2-20261202 |
| `main` | ✅ | exemption explicite |
| Toutes les autres (24) | ❌ | pas de suffixe `-<id>` numérique, ou préfixe `feature/`, `agent/`, `skills/` non standard, ou majuscules |

**Conséquence** : toute tentative de `git push` sur ces branches sera bloquée par Guard 6 du pre-push hook (PRD-MOC Branch Taxonomy). Une phase de renommage est obligatoire avant tout push.

### Branches locales sans équivalent remote (16 — TOUTES poussées vers origin)

`agent/forensics-fix`, `agent/registry-sync`, `feat/citizen-skills-cluster-a`, `feat/citizen-skills-cluster-b`, `feat/citizen-skills-cluster-d`, `feat/gericode-act-skills`, `feat/kilo-worktree-operator-skills`, `feat/r-rapide-recherche-env2-20261202`, `feat/skills-agent-manager-pack-2`, `feat/skills-agent-manager-pack-2-wt`, `feat/skills-cluster-c-orchestrateur`, `feat/skills-kilo-worktree-operator`, `feat/skills-registry-reconciliation`, `feat/skills-worktree-crud`, `feat/skills-worktree-engineering`, `feat/wt-closeout-attestation`

**Décision utilisateur** : pousser vers origin (pas de suppression définitive). Principe de précaution : aucune branche n'est supprimée sans avoir d'abord été sauvegardée sur le remote.

### Branches locales avec équivalent remote (14)

`feat/bdcp-skills`, `feat/brgs-hooks-SKILLS`, `feat/citizen-registry-v7`, `feat/manifest-normalize-20260921`, `feat/registry-rebuild-20260921`, `feat/roadmap-phase2`, `feat/s7-biz-phase1-audits`, `feat/s8-biz-scan-phase2`, `feat/skills-mistral`, `feature/env-capability-probe`, `feature/p15-skills-sync`, `fix/skills-brgs-separateur`, `main`, `skills/migrate-2026-05-26`

---

## Compétences et citizens : existants à réutiliser + à créer/maj préalablement

### Skills L4 existants (dans `gerivdb/SKILLS`) — réutiliser en l'état ou maj

| Skill L4 | Rôle | Chemin | Action |
|----------|------|--------|--------|
| `git-branch-lifecycle` | création/fusion/suppression branches | `SKILLS/git-branch-lifecycle/` | Maj : ajouter rename taxonomie ALFRED + suppression protégée avec sauvegarde |
| `git-remote-sync-manager` | fetch, merge, vérification divergence | `SKILLS/git-remote-sync-manager/` | Maj : intégrer politique merge (pas rebase forcé) |
| `git-push-orchestrator` | push séquentiel avec vérification remote/divergence/secrets | `SKILLS/git-push-orchestrator/` | Maj : ajouter vérification dirty state avant push |
| `git-atomic-committer` | un commit par thème, conventional commit, max 3 fichiers | `SKILLS/git-atomic-committer/` | Vérifier conformité max 3 fichiers |
| `git-sync-scan` | scan des dépôts, classement par thème | `SKILLS/git-sync-scan/` | Réutiliser |
| `git-health-audit` | audit santé dépôts (stash, worktree, lock) | `SKILLS/git-health-audit/` | Réutiliser pour vérification dirty state |
| `record_git_proof.py` | enregistrement preuve DAX table `git_proofs` | `L1-INFRA/DAX/scripts/` | Réutiliser |

### Citizens VEX existants — réutiliser

| Citizen VEX | Rôle |
|-------------|------|
| `git-push-sentinel` | validation avant push (remote, divergence, secrets) |
| `git-repo-guardian` | protection branches principales, naming convention |
| `git-sync-daemon` | surveillance dépôts, déclenche auto-commit |

### À créer (Phase 0 bis + execution)

| Entité | Type | Chemin | Rôle |
|--------|------|--------|------|
| `git-upstream-remediation` | Design | `unified-design/designs/git-upstream-remediation/design.yaml` | Créer |
| `git-branch-lifecycle` (design) | Design | `unified-design/designs/git-branch-lifecycle/design.yaml` | Créer |
| `git-remote-sync-manager` (design) | Design | `unified-design/designs/git-remote-sync-manager/design.yaml` | Créer |
| `git-push-orchestrator` (design) | Design | `unified-design/designs/git-push-orchestrator/design.yaml` | Créer |
| `git-ahead-behind-audit` | Primitive | `unified-design/primitives/git-ahead-behind-audit.yaml` | Créer |
| `git-branch-taxonomy-validate` | Primitive | `unified-design/primitives/git-branch-taxonomy-validate.yaml` | Créer |
| `git-upstream-config` | Primitive | `unified-design/primitives/git-upstream-config.yaml` | Créer |
| `git-dirty-state-check` | Primitive | `unified-design/primitives/git-dirty-state-check.yaml` | Créer |
| `git-upstream-sentinel` | Citizen VEX | `unified-design/citizens/git-upstream-sentinel/citizen.yaml` | Créer |
| `git-branch-upstream-configurer` | Skill L4 | `unified-design/skills/git-branch-upstream-configurer/SKILL.md` + `gerivdb/SKILLS/git-branch-upstream-configurer/` | Créer |
| `git-ahead-behind-auditor` | Skill L4 | `unified-design/skills/git-ahead-behind-auditor/SKILL.md` + `gerivdb/SKILLS/git-ahead-behind-auditor/` | Créer |
| `git-stash-auditor` | Skill L4 | `unified-design/skills/git-stash-auditor/SKILL.md` + `gerivdb/SKILLS/git-stash-auditor/` | Créer : audit des 4 stashs en attente |
| `ecos-hook-auditor` | Skill L4 | `unified-design/skills/ecos-hook-auditor/SKILL.md` + `gerivdb/SKILLS/ecos-hook-auditor/` | Créer : auditer hook ECOS Test Daemon sur interception-log.txt |
| `git-pre-push-routine` | Skill L4 | `unified-design/skills/git-pre-push-routine/SKILL.md` + `gerivdb/SKILLS/git-pre-push-routine/` | Créer : routine d'audit pré-push récurrente |

---

## Solutions prioritaires — ordre de développement

### Phase 1 — État des lieux (lecture seule, non bloquant)

Objectif : confirmer le diagnostic sans rien muter. Produire le rapport de référence.

```powershell
# 1. Confirmer le remote et le SOT
git remote -v
# Vérifier gerivdb/SKILLS dans known_repositories.yaml (zero-manual-proper-name)

# 2. VÉRIFICATION DIRTY STATE (obligatoire avant toute opération sérieuse)
git status --short
git diff
# Si sortie non vide → bloquer, committer ou stash les changements avant de continuer

# 3. Lister branches locales et remote
git branch --format='%(refname:short)' > .kilo/plans/branches-locales.txt
git for-each-ref --format='%(refname:short)' refs/remotes/origin/ > .kilo/plans/branches-remote.txt

# 4. Rapport ahead/behind complet par branche vs origin/main
$out = @()
foreach ($b in (git branch --format='%(refname:short)')) {
    $ahead = (git rev-list --count origin/main..$b 2>$null).Trim()
    $behind = (git rev-list --count $b..origin/main 2>$null).Trim()
    $track = (git for-each-ref --format='%(upstream:short)' refs/heads/$b 2>$null).Trim()
    if (-not $track) { $track = "(aucun)" }
    $out += "{0,-45} | ahead={1,-5} behind={2,-5} | track={3}" -f $b, $ahead, $behind, $track
}
$out | Out-File -FilePath .kilo/plans/ahead-behind-rapport.txt -Encoding UTF8

# 5. Audit conformité taxonomie ALFRED
$pattern = '^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$'
foreach ($b in (git branch --format='%(refname:short)')) {
    $conforme = if ($b -match $pattern -or $b -in @('main','dev')) { 'OK' } else { 'NON_CONFORME' }
    Write-Output ("{0,-45} | {1}" -f $b, $conforme)
} | Out-File -FilePath .kilo/plans/taxonomy-audit.txt -Encoding UTF8
```

Livrables : `.kilo/plans/ahead-behind-rapport.txt`, `.kilo/plans/taxonomy-audit.txt`

---

### Phase 2 — Renommage des branches pour conformité taxonomie ALFRED

**Bloquant** : Guard 6 du pre-push bloque toute branche non conforme. Renommer AVANT tout push.

Pour chaque branche non conforme, déterminer le nouveau nom selon le pattern `type/jurisdiction-slug-id` et renommer :

```powershell
git branch -m <ancien-nom> <nouveau-nom-conforme>
```

Exemples de renommage à valider au cas par cas :
- `feat/bdcp-skills` → `feat/bdcp-skills-001` (ou id pertinent)
- `feature/env-capability-probe` → `feat/env-capability-probe-001` (préfixe `feature/` → `feat/`)
- `fix/skills-brgs-separateur` → `fix/skills-brgs-separateur-001`
- `agent/forensics-fix` → `feat/forensics-fix-001` (ou `fix/`)
- `skills/migrate-2026-05-26` → `skills/migrate-20260526` (ou réévaluer le type)

Règle : noms propres copiés depuis SOT / pattern ALFRED, pas de saisie manuelle (zero-manual-proper-name).

---

### Phase 3 — Synchroniser main avec origin/main

**Principe de précaution** : avant toute opération sérieuse (reset, merge, push), vérifier le dirty state (`git status --short`, `git diff`). Si des changements non commités sont présents → bloquer, committer atomiquement (max 3 fichiers) ou stash avant de continuer.

`main` est `behind` de 593 commits, `ahead=0` (pas de commits uniques), pas d'upstream.

**Décision utilisateur** : reset hard sur origin/main OK si pertinent, nécessaire et inévitable, **mais uniquement après sauvegarde** et après vérification du dirty state.

```powershell
# 1. Vérifier dirty state (bloquant si non vide)
git status --short
# Si non vide → committer ou stash avant de continuer

# 2. Sauvegarde de main avant reset (principe de précaution)
git branch main-backup-<YYYYMMDD>

# 3. Synchroniser
git fetch origin
git branch --set-upstream-to=origin/main main
git reset --hard origin/main
```

Justification : `main` local n'a aucun commit unique (ahead=0), donc reset hard ne perte rien de unique. Si l'utilisateur contredit ou si `ahead > 0`, utiliser `git merge origin/main` à la place (PR merge pour inspecter les conflits).

Preuve DAX : enregistrer via `record_git_proof.py` (action=`sync`, branch=`main`).

---

### Phase 4 — Configurer les upstreams manquants

Pour chaque branche locale ayant un équivalent `origin/` (13 branches hors `main`) :

```powershell
git branch --set-upstream-to=origin/<branche> <branche>
```

Vérifier après : `git branch -vv` doit afficher `[origin/<branche> : ahead N, behind M]`.

---

### Phase 5 — Traiter chaque branche feature (issue par branche)

**Décision utilisateur** : politique d'intégration = **PR merge** (jamais rebase forcé sans inspection des conflits). On lutte contre les conflits en permanence, donc on choisit l'approche qui permet d'inspecter et de résoudre les conflits de manière intraitable.

**Décision utilisateur** : les 16 branches sans équivalent remote sont **poussées vers origin** (pas de suppression définitive). Principe de précaution : sauvegarde sur le remote avant toute suppression éventuelle.

#### 5a. Branche avec remote + valeur à conserver → pousser la divergence (merge)

```powershell
git checkout <branche>
git fetch origin
git merge origin/main        # PR merge : inspecter et résoudre les conflits
git push origin <branche>
# Enregistrement preuve DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action push --status ok
```

Utiliser le skill `git-push-orchestrator` si disponible plutôt que commandes brutes.

#### 5b. Branche sans remote + commits uniques → pousser vers origin (crée la branche distante)

```powershell
git checkout <branche>
git push -u origin <branche>   # crée la branche remote et configure l'upstream
# Enregistrement preuve DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action create --status ok
```

#### 5c. Suppression de branche (uniquement après sauvegarde sur origin)

Aucune suppression définitive sans avoir d'abord poussé la branche vers origin (principe de précaution). Si suppression confirmée après push :

```powershell
git branch -d <branche>      # -d refuse si non mergeé (sécurité)
# Enregistrement preuve DAX
python ...\record_git_proof.py --repo SKILLS --branch <branche> --action delete --status ok
```

---

### Phase 6 — Nettoyage des branches locales déjà mergeées

```powershell
# Vérifier dirty state avant
git status --short

git branch --merged main | Where-Object { $_ -notmatch '^\*? main$' } | ForEach-Object { git branch -d $_ }
```

---

### Phase 7 — Preuve DAX et close-out de session

Enregistrer chaque action git dans la table `git_proofs` (DAX `skills_database.db`) :

```powershell
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action <commit|push|merge|create|delete> --sha256 <hash> --timestamp-utc <ISO-8601> --skill <skill-utilise> --citizen <citoyen-utilise> --status ok --details <JSON>
```

Puis close-out de session (PRD-MOC Close-Out Autopoïétique) : rapport de session, hash SHA-256, UTC, atomic commit max 3 fichiers.

---

### Phase 8 — Prévention : routine d'audit pré-push (récurrente)

Avant chaque session de travail :

```powershell
# 1. Vérifier dirty state
git status --short
# 2. Fetch et audit ahead/behind
git fetch origin
git for-each-ref --format='%(refname:short) %(upstream:trackshort)' refs/heads/
# 3. Vérifier conformité taxonomie ALFRED sur toute nouvelle branche
```

Toute branche affichant `ahead`/`behind` ou non conforme à la taxonomie doit être traitée avant de démarrer de nouveaux travaux.

---

### Phase 9 — Auditer les 4 stashs en attente (principe de précaution)

**Objectif** : décider du sort de chaque stash avant toute suppression. Aucun stash ne doit être dropé sans avoir vérifié qu'il ne contient pas de travail utile non poussé.

```powershell
# 1. Lister les stashs
git stash list

# 2. Pour chaque stash, inspecter le contenu
git stash show -p stash@{0}  # interception-log-wip-before-main-sync
git stash show -p stash@{1}  # WIP: .kilo/plans/CLAWX-Validator/*
git stash show -p stash@{2}  # feat/dax-skills-registration
git stash show -p stash@{3}  # feat/skills-worktree-engineering

# 3. Décision par stash :
#    - Si travail utile non poussé → créer une branche de sauvegarde : git stash branch <nom> stash@{n}
#    - Si travail déjà poussé ou inutile → drop : git stash drop stash@{n}
#    - En cas de doute → conserver (principe de précaution)

# 4. Enregistrer chaque décision dans DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action stash-audit --status ok --details '{"stash":"stash@{n}","decision":"KEEP|DROP|BRANCH","reason":"..."}'
```

**Compétence** : `git-stash-auditor` (à créer).

---

### Phase 10 — Auditer et traiter `interception-log.txt` (hook ECOS Test Daemon)

**Objectif** : comprendre pourquoi ce fichier est re-modifié après chaque commit et décider de la stratégie (gitignore, correction du hook, ou acceptation du dirty state inévitable).

```powershell
# 1. Identifier l'origine de la modification
git log --oneline -- interception-log.txt | head -5
git diff interception-log.txt

# 2. Localiser le hook ECOS responsable
Get-ChildItem -Recurse -Filter "*ecos*" -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.githooks" | Select-Object Name, FullName
Get-ChildItem -Recurse -Filter "*ecos*" -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\scripts" | Select-Object Name, FullName

# 3. Décision :
#    - Si le fichier est un artefact de test sans valeur → ajouter à .gitignore
#    - Si le hook ECOS est défectueux → corriger le hook (skill ecos-hook-auditor)
#    - Si le dirty state est inévitable → documenter et accepter (vérifier dirty state avant opérations sérieuses uniquement sur les autres fichiers)

# 4. Enregistrer la décision dans DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action ecos-hook-audit --status ok --details '{"file":"interception-log.txt","decision":"GITIGNORE|HOOK_FIX|ACCEPT","reason":"..."}'
```

**Compétence** : `ecos-hook-auditor` (à créer).

---

### Phase 11 — Traiter la divergence `behind` origin/main des branches feature

**Objectif** : aucune branche feature ne doit être merger sur `main` sans PR review individuelle. Chaque branche a 67–580 commits uniques et un `behind` important.

**Règle** : **jamais de rebase forcé** (D2 = PR merge). Chaque merge nécessite inspection des conflits.

```powershell
# Pour chaque branche feature (au cas par cas, pas en lot) :
git checkout <branche>
git fetch origin
git merge origin/main        # PR merge : inspecter et résoudre les conflits
# → Si conflits : résoudre un par un, committer
# → Si propre : pousser vers origin
git push origin <branche>

# Créer une PR sur GitHub (via API directe, pas gh CLI) pour review avant merge sur main
```

**Interdiction** : merger directement sur `main` sans PR review. Chaque branche feature doit faire l'objet d'une PR distincte.

**Compétence** : `git-push-orchestrator`, `git-remote-sync-manager` (maj).

---

### Phase 12 — Routine d'audit pré-push récurrente (prévention)

**Objectif** : avant chaque session de travail, vérifier qu'aucune régression n'est survenue (branche sans upstream, dirty state, divergence non traitée).

```powershell
# 1. Vérifier dirty state (bloquant si non vide, sauf interception-log.txt accepté)
git status --short

# 2. Fetch et audit ahead/behind
git fetch origin
git for-each-ref --format='%(refname:short) %(upstream:trackshort)' refs/heads/

# 3. Vérifier conformité taxonomie ALFRED sur toute nouvelle branche
# 4. Vérifier qu'aucune branche locale n'a perdu son upstream
# 5. Enregistrer l'audit dans DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branche> --action pre-push-audit --status ok --details '{"dirty":"CLEAN|DIRTY","upstreams_ok":true,"taxonomy_ok":true}'
```

**Compétence** : `git-pre-push-routine` (à créer). À exécuter en début de chaque session.

---

## Critères de validation (Definition of Done) — mise à jour

- [ ] Phase 0 bis terminée : designs, primitives, citizen, skills créés/maj dans unified-design et gerivdb/SKILLS ; méta-cohérence vérifiée ; ADR si requis
- [ ] `.kilo/plans/ahead-behind-rapport.txt` et `.kilo/plans/taxonomy-audit.txt` produits (Phase 1)
- [ ] `git branch -vv` affiche `[origin/...]` pour chaque branche ayant un équivalent remote
- [ ] `main` a un upstream `origin/main` et `git rev-list --count main..origin/main = 0`
- [ ] Toutes les branches sont conformes au pattern ALFRED `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$` (ou exemptées `main`/`dev`)
- [ ] Les 29 branches sont poussées vers origin (sauvegarde distant effectuée)
- [ ] Aucune suppression définitive de branche sans push préalable sur origin (principe de précaution)
- [ ] Chaque action git est enregistrée dans DAX `git_proofs` via `record_git_proof.py`
- [ ] Vérification dirty state effectuée avant chaque opération sérieuse (reset, merge, push)
- [ ] Preuve matérielle (hash SHA-256 + timestamp UTC) produite pour chaque action
- [ ] **Phase 9** : 4 stashs audités, décision KEEP/DROP/BRANCH enregistrée dans DAX
- [ ] **Phase 10** : interception-log.txt audité, décision GITIGNORE/HOOK_FIX/ACCEPT enregistrée dans DAX
- [ ] **Phase 11** : aucune branche feature merger sur main sans PR review individuelle
- [ ] **Phase 12** : routine d'audit pré-push créée et exécutable en début de session

## Décisions validées (remplace les questions ouvertes)

| # | Décision | Justification |
|---|----------|---------------|
| D1 | Les 29 branches sont poussées vers origin | Principe de précaution : jamais prendre le risque de perdre des éléments pour toujours |
| D2 | Politique d'intégration = **PR merge** (jamais rebase forcé sans inspection) | On lutte contre les conflits en permanence ; le merge permet d'inspecter et résoudre les conflits de manière intraitable |
| D3 | `main` reset hard sur origin/main **OK uniquement après sauvegarde + vérification dirty state** | ahead=0 confirmé, mais principe de précaution : sauvegarde (branche de backup) avant reset ; dirty state vérifié via `git status --short` / `git diff` |
| D4 | Noms de branches conformes ALFRED `^[a-z]+/[a-z0-9-]+-[a-z0-9-]+-\d+$` | Conformité Guard 6 du pre-push (PRD-MOC Branch Taxonomy) |
| D5 | Créer les designs manquants dans Unified-Design (L0) + assurer méta-cohérence | Le plan ne doit pas opérer en "Do" sans "Think" canonique ; créer `engineering/` si nécessaire |
| D6 | Aucun stash dropé sans audit préalable | Principe de précaution : le travail non poussé dans les stashs doit être préservé ou explicitement abandonné |
| D7 | interception-log.txt : auditer le hook ECOS avant décision | Dirty state persistant causé par le hook ECOS Test Daemon ; ne pas ignorer sans comprendre |
| D8 | Aucune branche feature merger sur main sans PR review individuelle | Divergence structurelle (643–1166 behind) nécessite PR distincte par branche |

## Risques et atténuation

| Risque | Atténuation |
|--------|-------------|
| Perte de commits uniques sur branches sans remote | Pousser toutes les branches vers origin avant toute suppression (D1) |
| Conflits de merge sur les branches feature | Utiliser `git merge origin/main` (D2) et inspecter les conflits un par un ; tester sur copie `<branche>-test` si nécessaire |
| `git reset --hard` sur main perdrait du travail non commit | Vérifier `ahead=0` sur main ; créer branche de backup `main-backup-<date>` avant reset (D3) ; vérifier dirty state avant toute opération sérieuse |
| Push bloqué par Guard 6 taxonomie | Renommer les branches avant push (Phase 2) |
| Nom propre saisi manuellement (erreur de frappe) | Copier-coller depuis `known_repositories.yaml` (zero-manual-proper-name) |
| Opération sur repo "dirty" (uncommitted changes) | Vérifier `git status --short` et `git diff` avant reset/merge/push ; bloquer si non vide |
| Stash supprimé par erreur avec travail utile | Auditer chaque stash avant drop (Phase 9) ; créer branche de sauvegarde si doute |
| interception-log.txt re-modifié à chaque commit | Auditer le hook ECOS (Phase 10) ; décider GITIGNORE/HOOK_FIX/ACCEPT |
| Régression : branche perd son upstream ou devient orpheline | Routine d'audit pré-push récurrente (Phase 12) |

## Plan de rollout

1. **Exécuter Phase 0 bis** (Think/Engineering) : créer les designs, primitives, citizen, skills manquants dans `unified-design/` et `gerivdb/SKILLS` ; vérifier méta-cohérence ; ADR si requis
2. **Exécuter Phase 1** (diagnostic, lecture seule) — produire `ahead-behind-rapport.txt` et `taxonomy-audit.txt` ; vérifier dirty state
3. **Exécuter Phase 2** (renommage taxonomie ALFRED)
4. **Exécuter Phase 3** (sync main : backup, vérification dirty, reset hard ou merge)
5. **Exécuter Phase 4** (configurer upstreams manquants)
6. **Exécuter Phase 5** (pousser les branches sans remote ; merge PR pour les branches avec remote ; suppression uniquement après sauvegarde)
7. **Exécuter Phase 6** (nettoyage branches mergeées)
8. **Exécuter Phase 7** (preuve DAX + close-out de session)
9. **Exécuter Phase 8** comme routine récurrente (audit pré-push + dirty state)
10. **Exécuter Phase 9** (audit des 4 stashs : décision KEEP/DROP/BRANCH par stash)
11. **Exécuter Phase 10** (audit interception-log.txt : décision GITIGNORE/HOOK_FIX/ACCEPT)
12. **Exécuter Phase 11** (aucune branche feature merger sur main sans PR review individuelle)
13. **Exécuter Phase 12** (routine d'audit pré-push récurrente en début de chaque session)
