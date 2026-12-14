---
name: IMPLEMENTATION-PLAN-GIT-PR-FLOW-INDUSTRIAL-ENV2
version: "1.0.0"
status: proposed
date: "2026-12-12"
intent_hash: 0xIMPL_PLAN_GIT_PR_FLOW_INDUSTRIAL_ENV2_20261212
layer: L4
parent_plan: .kilo/plans/1797028177714-prd-moc-git-pr-flow-industrial-env2.md
---

# Plan d'implémentation — Git PR Flow Industriel ENV2 + Auto-Dev L2

## 1. Contexte et état des lieux

Le PRD MOC v2.0.0 (`1797028177714-prd-moc-git-pr-flow-industrial-env2.md`) est approuvé. Une partie est déjà réalisée :

**Déjà fait (ne pas recréer) :**
- 25 branches SKILLS mergées (PR #41–#65), preuves DAX dans `git_proofs`, `main` synchronisé (ahead=0, behind=0)
- Skills existants : `git-pr-reviewer`, `git-pr-merger`, `git-pre-push-routine` (L4-TOOLS/SKILLS + unified-design/skills)
- `git-pr-conflict-resolver` (manuel), `git-hook-repairer` (L4-TOOLS/SKILLS)
- Citizens : `git-flow-citizen` (EXISTE, L3-CITIZENS/CITIZENS/monitor.py), `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon`
- Primitives git : `git-ahead-behind-audit.yaml`, `git-branch-taxonomy-validate.yaml`, `git-dirty-state-check.yaml`, `git-upstream-config.yaml` (unified-design/primitives/)
- `record_git_proof.py` (L1-INFRA/DAX/scripts/, schema `git_proofs` complet, mais sha256+timestamp saisis à la main)
- `known_repositories.yaml` + sous-manifestes L0–L6 (SOT)
- `skills-index.json` (L4-TOOLS/SKILLS)
- `auto-dev/engine/` (existe), `auto-dev/primitives/` (existe)

**À créer / mettre à jour (ce plan) :**
- 6 nouvelles skills L4 (en double exemplaire : unified-design/skills/ ET L4-TOOLS/SKILLS/)
- 2 nouveaux citizens VEX (`git-flow-citizen` existe déjà → ne pas recréer)
- 5 primitives M3
- 4 engines/boucles auto-dev L2
- Mise à jour `record_git_proof.py` (mode auto-hash)
- Mise à jour 4 skills existants
- Enregistrement skills-index.json

## 2. Décisions d'architecture (prises, documentées)

| Décision | Choix | Justification |
|----------|-------|---------------|
| Emplacement des 5 primitives M3 | `L0-CANON/RULES/primitives/` | Conform PRD MOC §7 (strate L0 = règles M3). `unified-design/primitives/` héberge déjà des primitives git siblings ; cross-référencer si besoin. |
| Emplacement des 6 nouvelles skills | Les DEUX : `unified-design/skills/<n>/` ET `L4-TOOLS/SKILLS/<n>/` | Conform PRD MOC §4 (double dépôt). |
| Citizens VEX | `git-flow-citizen` existe → conserver. Créer uniquement `git-hook-sentinel` et `git-branch-gardener` sous `L3-CITIZENS/CITIZENS/`. | Éviter les doublons (PRD les liste comme « nouveaux » mais `git-flow-citizen` est déjà présent sur disque). |
| `record_git_proof.py` auto-hash | Ajouter flag `--auto` : calcule sha256 des `details` + timestamp UTC automatiquement si `--sha256`/`--timestamp-utc` omis. | PRD §6 : git-dax-proof-automator calcule hash+timestamp auto. |
| auto-dev `loops/` | Créer `L2-PLATFORM/auto-dev/loops/` (n'existe pas) + `engines/git-flow-engine.py` | `engine/` existe, `loops/` absent. |
| Remote / token | API GitHub directe (token keyring), interdiction `gh CLI` (mode BDCP). | Règle `bdcp-kiva-workflow`, `no-gh-cli`. |

## 3. Contraintes d'exécution (respecter impérativement)

- **Shell-Only** : aucun `pwsh -Command` / `-File` ni `powershell -Command`. Utiliser `cmd /c "..."` ou appels directs `python` / `git` (read-only).
- **Explicit Path Compliance** : chemins absolus, aucun chemin par défaut construit par l'agent. Vérifier préflight avant chaque écriture.
- **Git Atomic Commit** : max 3 fichiers par commit, message conventional, un commit par livrable.
- **ADR Governance Gate** : création de skills/citizens/primitives à impact transverse → ADR requis (vérifier `ADR-GOVERNANCE-GATE`).
- **No Double Charge** : exécuter directement sur les cibles désignées, pas de confirmation utilisateur.
- **Zero Manual Proper Name** : noms de repos depuis `known_repositories.yaml` uniquement (copier-coller, pas saisie manuelle).
- **Native Plan Mode** : ce fichier est un plan uniquement. Aucune édition de source, aucune commande mutante git ici. L'implémentation proprement dite est déléguée à un agent capable d'implémenter.

## 4. Tâches d'implémentation (ordonnées)

### Phase A — Fondations (création des artefacts)

**A1. Créer le répertoire `L0-CANON/RULES/primitives/`**
- `mkdir L0-CANON/RULES/primitives` (chemin absolu)

**A2. Écrire les 5 primitives M3 (YAML)** — une par fichier, chemin `L0-CANON/RULES/primitives/<nom>.yaml` :
1. `git-branch-merge-primitive.yaml` — opération atomique merge (checkout + merge origin/main + résolution + commit)
2. `git-pr-api-primitive.yaml` — appels GitHub API standardisés (open PR, check mergeable, merge PUT, get SHA)
3. `git-conflict-strategy-primitive.yaml` — stratégies résolution conflit par fichier (matching regex sur patterns)
4. `git-dax-proof-primitive.yaml` — enregistrement preuve DAX hash SHA-256 automatique
5. `git-hook-bypass-primitive.yaml` — détection/contournement/réparation hooks client (BRGS)

**A3. Créer les 6 nouvelles skills L4** — SKILL.md chacun, dans LES deux dépôts :
- `unified-design/skills/<skill>/SKILL.md`
- `L4-TOOLS/SKILLS/<skill>/SKILL.md`
Skills :
1. `git-branch-orchestrator` — orchestre flux PR complet N branches (checkout→merge→push→open PR→review→merge→DAX)
2. `git-merge-conflict-resolver-auto` — résolution automatique conflits par stratégie déclarée par pattern fichier (variante auto de `git-pr-conflict-resolver`)
3. `git-pr-pipeline-manager` — cycle de vie PR complet via API GitHub (open, review, check mergeable, merge, close)
4. `git-hook-compliance-manager` — détection/correction auto fichiers déclenchant hooks client (BRGS, pre-push)
5. `git-state-synchronizer` — maintient local/remote synchronisé (fetch, prune, cleanup branches)
6. `git-dax-proof-automator` — enregistrement auto preuves DAX (SHA-256 + timestamp automatique) après chaque op git

Format SKILL.md : reprendre le modèle de `git-pr-reviewer\SKILL.md` (frontmatter name/description/version/status/layer/intent_hash/triggers/inputs/outputs/tools/governance + sections Description/When to use/Process/Usage/Anti-patterns/References). Pas de commentaires dans le code. Respecter `no-silent-import-masking` (fail hard sur import manquant).

**A4. Mettre à jour 4 skills existants**
- `git-pre-push-routine` : ajouter détection proactive hooks BRGS + correction auto avant push
- `git-pr-reviewer` : support multi-repo, vérification mergeable automatique
- `git-pr-merger` : auto-extraction SHA de commit, retry si head modifié
- `git-pr-conflict-resolver` : stratégies déclarées par pattern de fichier

**A5. Créer 2 nouveaux citizens VEX** sous `L3-CITIZENS/CITIZENS/` :
1. `git-hook-sentinel/` — surveille hooks client, alerte blocages, propose corrections auto
2. `git-branch-gardener/` — entretien branches : détecte ahead=0 (déjà dans main), orphelines, doublons
(`git-flow-citizen` existe déjà → ne pas recréer.)
Chaque citizen : fichier de lancement principal + déclaration VEX si processus résident (règle `rule-pid-vex-enforcement`).

**A6. Mettre à jour `record_git_proof.py`** (`L1-INFRA/DAX/scripts/record_git_proof.py`)
- Ajouter argument `--auto` (flag) : si présent, calcule `sha256` = SHA-256 du JSON `details` et `timestamp_utc` = now UTC automatiquement ; rend `--sha256`/`--timestamp-utc` optionnels quand `--auto` est utilisé.
- Conserver rétrocompatibilité (arguments existants toujours fonctionnels).
- `no-silent-import-masking` : fail hard si import manquant.

**A7. Créer engines/boucles auto-dev L2** sous `L2-PLATFORM/auto-dev/` :
- `engines/git-flow-engine.py` — moteur pipeline PR pour liste de branches (séquentiel ou parallèle)
- `loops/branch-management-loop.py` — boucle surveillance branches feature prêtes à merger
- `loops/pr-lifecycle-loop.py` — boucle surveillance état PR (open→review→merge→closed), relance si bloqué
- `loops/git-health-monitor-loop.py` — surveillance continue état repo (dirty state, index.lock, hooks)
- Créer le répertoire `loops/` s'il n'existe pas (confirmé absent).

**A8. Enregistrer les nouvelles skills dans `skills-index.json`** (L4-TOOLS/SKILLS)
- Ajouter les 6 nouvelles skills avec name/version/status/date/intent_hash/layer/source_path/path.
- Régénérer via `index-skills.ps1` si disponible, sinon éditer manuellement.

### Phase B — Pilotage et validation (repo pilote : SKILLS)

**B1. Audit pré-push sur SKILLS** via `git-pre-push-routine` (vérifier dirty state, ahead/behind, taxonomie ALFRED)
**B2. Pilot `git-branch-orchestrator`** sur une branche test (dry-run, vérifier qu'aucun push direct sur `main` n'a lieu)
**B3. Vérifier preuves DAX** : requêter `skills_database.db` table `git_proofs`, confirmer SHA-256 + timestamp UTC présents pour chaque action
**B4. Vérifier `record_git_proof.py --auto`** : hash et timestamp générés sans saisie manuelle

### Phase C — Rollout aux autres repos ENV2 actifs

Appliquer le même pipeline (A1–A4 déjà faits globalement ; exécution par repo) aux dépôts cibles prioritaires :
- `L4-TOOLS/CTULU`, `L4-TOOLS/TRIX`, `L4-TOOLS/WAZAA`, `L4-TOOLS/Mnemo`, `L4-TOOLS/DEEP-X`, `L4-TOOLS/GEM-X`
- `L3-CITIZENS/VEX`, `L3-CITIZENS/LLUX`, `L3-CITIZENS/CITIZENS`
- `L2-PLATFORM/KIX`, `L2-PLATFORM/MOX`, `L2-PLATFORM/WEBX`, `L2-PLATFORM/CURX`
- `L1-INFRA/DAX`, `L1-INFRA/ARGUS`, `L1-INFRA/NEXUS`, `L1-INFRA/KIVA`
- `L0-CANON/GOVERNANCE-HUB`, `L0-CANON/unified-design`, `L0-CANON/RULES`

Pour chaque repo : vérifier `status: active` dans SOT (éviter les dormants), vérifier dirty state, puis appliquer le flux PR.

## 5. Definition of Done (validation)

- [ ] `L0-CANON/RULES/primitives/` contient les 5 primitives YAML
- [ ] 6 nouvelles skills créées dans `unified-design/skills/` ET `L4-TOOLS/SKILLS/` (12 SKILL.md au total)
- [ ] 2 nouveaux citizens créés (`git-hook-sentinel`, `git-branch-gardener`)
- [ ] 4 skills existants mis à jour (pre-push-routine, pr-reviewer, pr-merger, pr-conflict-resolver)
- [ ] `record_git_proof.py` supporte `--auto` (hash + timestamp auto)
- [ ] `auto-dev/engines/git-flow-engine.py` + 3 boucles dans `auto-dev/loops/` créés
- [ ] `skills-index.json` mis à jour avec les 6 nouvelles skills
- [ ] Preuves DAX : chaque action enregistrée avec SHA-256 + timestamp UTC
- [ ] Aucun push direct sur `main`, aucun rebase forcé
- [ ] Pipeline testé sur au moins 2 autres repos ENV2 (ex: CTULU, TRIX)
- [ ] Repos dormants exclus (vérification `status: active` dans SOT)

## 6. Risques et atténuation

| Risque | Atténuation |
|--------|-------------|
| Hooks BRGS bloquants (437 fichiers, ancestry mismatch) | `git-hook-compliance-manager` détecte/corrige avant push ; `--no-verify` en dernier recours |
| Verrous `.git/index.lock` orphelins | Suppression préventive avant chaque opération git |
| Fichiers impossibles à supprimer ("Invalid argument") | `Remove-Item -Force` puis `git checkout --ours` |
| Conflits non résolus | `git-merge-conflict-resolver-auto` stratégies déclarées par pattern |
| Preuves DAX oubliées | `git-dax-proof-automator` enregistre automatiquement après chaque action |
| Repos dormants touchés par erreur | Vérifier `status: active` dans `known_repositories.yaml` avant chaque opération |
| Token GitHub manquant | Vérification keyring prérequis avant démarrage (`keyring.get_password('gh:github.com','user')`) |

## 7. Questions ouvertes (à lever avant l'implémentation)

1. **Emplacement primitives** : confirmer `L0-CANON/RULES/primitives/` vs colocer dans `unified-design/primitives/` (déjà héberge des primitives git). Décision actuelle : `L0-CANON/RULES/primitives/` per PRD.
2. **ADR requis ?** Création de skills/citizens/primitives à impact transverse peut déclencher `adr-governance-gate`. Confirmer si un ADR doit être rédigé avant de coder.
3. **Scope Phase C** : quels repos parmi la liste cible sont prioritaires pour le pilotage initial ?
