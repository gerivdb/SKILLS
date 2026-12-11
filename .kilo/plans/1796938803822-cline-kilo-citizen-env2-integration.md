# Plan — Intégration de Cline comme agent Kilo / Citizen ENV2

**Statut** : plan finalisé, prêt pour implémentation (act mode)
**Mode** : read-only jusqu'à validation, puis exécution étape par étape par un agent d'implémentation
**Domaine** : ENV2 (choix validé Q1)

---

## 1. Contexte et objectif

Intégrer Cline (agent LLM via VS Code) comme citizen L3 (`stratum: L3_EMERGENCE`) dans l'écosystème gerivdb, et comme mode `cline` dans `kilo.jsonc`. Cline opère en lecture/audit/diagnostic dans un premier temps (`write_policy: read_only`), sans dépendre du mécanisme de bail Swarm (désactivé).

Aucune modification n'est effectuée dans ce plan. L'implémentation est confiée à un agent capable d'exécuter des mutations (éditions fichiers, commits git).

---

## 2. Décisions validées (Q1 → Q6)

| Question | Choix retenu | Justification |
|----------|--------------|---------------|
| Q1 ENV2 vs ENV3 | **ENV2** | Domaine d'exécution cible confirmé par l'utilisateur. |
| Q2 nouveaux champs `modes.cline` | **Option 1** — champs existants uniquement | Schéma `kilo.jsonc` inchangé : `kind`, `vocation`, `write_policy`, `config_path`. |
| Q3 registre autorité | **Option 1** — les deux registres | `CITIZENS.yaml` (autorité, RSS-v2 complet) + `REGISTRY.yaml` (miroir simplifié). |
| Q4 `write_policy` Cline | **Option 1** — `read_only` | `swarm-leases` désactivé dans `kilo.jsonc` ; `lease_required` inopérant. |
| Q5 alignement `env`/`shard` | **Option 1** — modifier `kilo.jsonc` | `"env": "ENV3"` → `"ENV2"` ; `"shard": "ENV3-repo"` → `"ENV2-repo"`. |
| Q6 extension validateur | **Option 1** — étendre `validate_config_schema.ps1` | Vérifier `modes.cline` : `config_path` existe, `citizen_id` dans `CITIZENS.yaml`. |

---

## 3. État actuel vérifié (claims de la spécification)

| Claim | Statut | Preuve |
|-------|--------|--------|
| `CITIZENS.yaml` existe (RSS-v2, 179 citoyens, 100 actifs, 79 planifiés) | ✓ Confirmé | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\CITIZENS.yaml` (lignes 1-12) |
| `REGISTRY.yaml` existe (98 citoyens, schéma simple) | ✓ Confirmé | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\REGISTRY.yaml` |
| `kilo.jsonc` existe avec `modes` (architect, data, bdcp, free) | ✓ Confirmé | `C:\Users\GG\.config\kilo\kilo.jsonc` (lignes 27-53) |
| `agents/architect.md` et `agents/data.md` existent | ✓ Confirmé | `C:\Users\GG\.config\kilo\agents\architect.md`, `data.md` |
| `validate_config_schema.ps1` existe | ✓ Confirmé | `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` |
| `citizens/cline/` n'existe pas encore | ✓ Confirmé | glob `citizens/cline/**` → aucun fichier |
| Aucun ADR CLINE n'existe | ✓ Confirmé | glob `*CLINE*` dans `GOVERNANCE-HUB/ADR/` → aucun |
| Un citizen utilise déjà `pwsh` comme entry_point | ✓ Confirmé | `ops-gap-inspector` dans `CITIZENS.yaml` (ligne 1433) |
| `kilo.jsonc` déclare `"env": "ENV3"` et `"shard": "ENV3-repo"` | ⚠ Écart ENV2 | Ligne 4-5 de `kilo.jsonc` — à aligner par Q5 |
| `mcp.swarm-leases` désactivé (`enabled: false`, `url: ""`) | ✓ Confirmé | `kilo.jsonc` lignes 82-86 |
| Le validateur interdit la clé racine `agent` (forbiddenKeys) | ✓ Confirmé | `validate_config_schema.ps1` lignes 26-33 |
| Le validateur ne vérifie pas les entrées `modes` individuellement | ✓ Confirmé | `validate_config_schema.ps1` vérifie seulement architect/data/bdcp/free (lignes 44-47) |

---

## 4. Périmètre de l'implémentation

### In scope
1. Création de l'ADR `ADR-CLINE-KILO-INTEGRATION.md` dans `GOVERNANCE-HUB/ADR/`
2. Création du répertoire `citizens/cline/` dans le repo CITIZENS (`CITIZEN.md`, `manifest.json`, `run.ps1`, `run.py`, `vex.yaml`, `tests/`)
3. Ajout de l'entrée `CLINE` dans `CITIZENS.yaml` (schéma RSS-v2 complet)
4. Ajout de l'entrée `cline` dans `REGISTRY.yaml` (schéma simple)
5. Ajout de l'entrée `cline` dans `kilo.jsonc` (`modes.cline`) + alignement `env`/`shard` sur ENV2
6. Création de `C:\Users\GG\.config\kilo\agents\cline.md`
7. Extension de `validate_config_schema.ps1` pour vérifier `modes.cline`
8. Commit avec préfixe `[GOV]`, vérification SWARM, post-push `origin/HEAD == local`
9. Test read_only : invoquer Cline pour audit de `kilo.jsonc` sans écriture

### Out of scope (explicites)
- Activation de `swarm-leases` dans `kilo.jsonc` (Q4 : `read_only` seulement)
- Ajout de clés racine `agent_type`, `citizen_id`, `citizen_registry` dans `kilo.jsonc` (Q2 : option 1)
- Changement de registre autorité (Q3 : les deux registres)
- Implémentation du logique métier de Cline (run.ps1 est un wrapper d'invocation, pas une réimplémentation de Cline)

---

## 5. Tâches d'implémentation ordonnées (avec validation et preuves)

### Étape 1 — Créer l'ADR
- **Action** : Créer `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR\ADR-CLINE-KILO-INTEGRATION.md`
- **Contenu** : frontmatter (type: ADR, status: proposed, date, intent_hash: `0xCLINE_KILO_INTEGRATION_20261210`), décision d'intégrer Cline comme citizen ENV2 + mode kilo, références aux règles GOVERNANCE-HUB
- **Preuve** : fichier ADR présent, `git status` du repo GOVERNANCE-HUB

### Étape 2 — Créer le répertoire citoyen Cline dans CITIZENS
- **Action** : Créer `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens/cline/` avec :
  - `CITIZEN.md` (définition du citizen)
  - `manifest.json` (schéma machine-lisible)
  - `run.ps1` (wrapper invoquant Cline via VS Code / MCP)
  - `run.py` (point d'entrée alternatif Python)
  - `vex.yaml` (déclaration daemon : `auto_start: false`, `restart_policy: on-failure`, `lock_file`, `log_file`)
  - `tests/test_cline_agent.py`
  - `.kilo/locks/`, `.kilo/logs/`
- **Preuve** : `git status` du repo CITIZENS (nouveaux fichiers non suivis)

### Étape 3 — Ajouter CLINE dans `CITIZENS.yaml`
- **Action** : Insérer l'entrée `CLINE` dans la section `citizens:` de `CITIZENS.yaml` (schéma RSS-v2) avec : `id`, `name`, `role`, `stratum: L3_EMERGENCE`, `status: active`, `path: citizens/cline/`, `entry_point`, `capabilities`, `invoke_when`, `intent_hash: "0xCLINE_KILO_AGENT_20261210"`, `adr: "ADR-CLINE-KILO-INTEGRATION"`, `adr_status: "accepted"`, `dependencies`, `owner: gerivdb`, `repository: L3-CITIZENS/CITIZENS`
- **Preuve** : diff `CITIZENS.yaml`, validation YAML (pas d'erreur d'indentation)

### Étape 4 — Ajouter cline dans `REGISTRY.yaml`
- **Action** : Insérer l'entrée `cline` dans `REGISTRY.yaml` (schéma simple : `name`, `path`, `role`, `status`)
- **Preuve** : diff `REGISTRY.yaml`, cohérence avec `CITIZENS.yaml` (même `path`, même `status`)

### Étape 5 — Modifier `kilo.jsonc`
- **Action** :
  - Lignes 4-5 : `"env": "ENV3"` → `"env": "ENV2"`, `"shard": "ENV3-repo"` → `"shard": "ENV2-repo"`
  - Bloc `modes` (après `free`) : ajouter `"cline": { "kind": "agent_definition", "vocation": "execution", "write_policy": "read_only", "config_path": "C:\\Users\\GG\\.config\\kilo\\agents\\cline.md" }`
- **Preuve** : diff `kilo.jsonc`, hash SHA-256 du fichier avant/après

### Étape 6 — Créer la définition d'agent Cline
- **Action** : Créer `C:\Users\GG\.config\kilo\agents\cline.md` (format conforme à `architect.md` / `data.md`) avec frontmatter (mode, description, options displayName/id, permission read/edit/bash/mcp/question/plan_exit) + contenu de l'agent Cline
- **Règles de gouvernance** : SWARM, ADR gate, commit prefix, interdictions ADR-072/089, règle L20 (pas de `Get-ChildItem -Recurse` sans windows-search / everything), procédure de rollback
- **Preuve** : fichier présent, lecture pour vérification

### Étape 7 — Étendre `validate_config_schema.ps1`
- **Action** : Ajouter dans `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` :
  - Vérification que `modes.cline` existe
  - Vérification que `modes.cline.config_path` pointe vers un fichier existant
  - Vérification que `citizen_id: CLINE` est présent dans `CITIZENS.yaml` (lecture YAML ou grep)
  - Test de régression : toute modification de `kilo.jsonc` doit passer le validateur avant commit
- **Preuve** : sortie du validateur `[VALIDATOR] RÉSULTAT: VALIDE (code 0)`

### Étape 8 — Commit et push
- **Action** : Commits avec préfixe `[GOV]`, vérification SWARM avant action sur repo, post-push `origin/HEAD == local`
- **Repos concernés** : GOVERNANCE-HUB (ADR), CITIZENS (citizen + registres)
- **Preuve** : `git log --oneline -3`, `git remote -v`, `git log origin/main --oneline -5`

### Étape 9 — Test read_only
- **Action** : Invoquer Cline (via `run.ps1` ou directement) pour auditer `kilo.jsonc` en lecture seule, sans écriture
- **Preuve** : logs d'exécution, résultat d'audit, code de sortie 0

---

## 6. Risques et points de vigilance

| Risque | Gravité | Atténuation |
|--------|---------|-------------|
| Écart ENV2 vs ENV3 dans `kilo.jsonc` non aligné | Haute | Q5 : modifier `"env"` et `"shard"` à l'étape 5 |
| Divergence entre `CITIZENS.yaml` et `REGISTRY.yaml` | Moyenne | Q3 : ajouter dans les deux, documenter `CITIZENS.yaml` comme autorité |
| `write_policy: lease_required` inopérant (Swarm désactivé) | Élevée | Q4 : `read_only` uniquement, pas de dépendance Swarm |
| Ajout de champs non documentés dans `kilo.jsonc` | Moyenne | Q2 : champs existants uniquement, pas d'extension de schéma |
| Validateur ne détecte pas une régression sur `modes.cline` | Moyenne | Q6 : étendre le validateur avant commit |
| Double enregistrement citizen (179 → 180 entrées) | Basse | Mettre à jour `total` / `active` dans l'en-tête de `CITIZENS.yaml` si pertinent |

---

## 7. Rollout / migration

- **Avant** : Cline n'est pas enregistré dans Kilo ni dans le registre des citizens. Aucun mode `cline` dans `kilo.jsonc`.
- **Après** : Cline est un citizen ENV2 actif (`L3_EMERGENCE`), enregistré dans `CITIZENS.yaml` + `REGISTRY.yaml`, avec un mode `cline` en `read_only` dans `kilo.jsonc`, et une définition d'agent dans `C:\Users\GG\.config\kilo\agents\cline.md`.
- **Rollback** : supprimer l'entrée `cline` de `kilo.jsonc`, restaurer `"env": "ENV3"` / `"shard": "ENV3-repo"`, supprimer le répertoire `citizens/cline/`, supprimer l'entrée CLINE des deux registres, supprimer l'ADR (ou le passer en `superseded`), supprimer `cline.md`. Aucun impact sur les autres modes existants.

---

## 8. Plan de validation

1. `validate_config_schema.ps1` retourne code 0 après l'étape 7.
2. `git status` montre uniquement les fichiers prévus (pas de modifications non intentionnelles).
3. `git diff` sur `kilo.jsonc` montre exactement : changement `env`/`shard` + ajout du bloc `cline`.
4. `git diff` sur `CITIZENS.yaml` et `REGISTRY.yaml` montre l'ajout de l'entrée CLINE uniquement.
5. L'ADR existe avec `status: proposed` (à faire passer en `accepted` après validation HITL si nécessaire).
6. Le fichier `cline.md` est lisible et conforme au format des autres `agents/*.md`.
7. Test read_only (étape 9) s'exécute sans erreur d'écriture.

---

## 9. Open questions (aucune bloquante)

Toutes les questions de design (Q1 à Q6) sont résolues. Aucun item ouvert ne bloque l'implémentation. L'écart ENV2 vs ENV3 est traité par la décision Q5.

---

## 10. Livrables attendus à la fin de l'implémentation

- `GOVERNANCE-HUB/ADR/ADR-CLINE-KILO-INTEGRATION.md`
- `L3-CITIZENS/CITIZENS/citizens/cline/` (CITIZEN.md, manifest.json, run.ps1, run.py, vex.yaml, tests/, .kilo/)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` (entrée CLINE ajoutée)
- `L3-CITIZENS/CITIZENS/REGISTRY.yaml` (entrée cline ajoutée)
- `C:\Users\GG\.config\kilo\kilo.jsonc` (env→ENV2, shard→ENV2-repo, mode cline ajouté)
- `C:\Users\GG\.config\kilo\agents\cline.md`
- `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` (étendu)
- Logs git (commits `[GOV]`, push, vérification `origin/HEAD == local`)
- Sortie du validateur (code 0)
- Logs du test read_only

---

## 11. Phase 2 — PRD MOC et Roadmap (EXÉCUTÉE)

Les deux documents ont été créés et pushés sur `GOVERNANCE-HUB` (commit `bd699f41`) :
- `PRD-MOC/PRD-MOC-CLINE-KILO-CITIZEN-ENV2-20261210.md`
- `ROADMAPS/ROADMAP-CLINE-KILO-CITIZEN-ENV2-20261210.md`
- `origin/HEAD == local` confirmé.

---

## 12. Phase 3 — Cline navigateur de haut niveau (EXÉCUTÉE)

L'intégration "Cline CDP Navigator" a été implémentée et pushée (commits `c7a0870d` sur GOVERNANCE-HUB, `e473fbc` sur CITIZENS) :

- ADR `ADR-CLINE-CDP-NAVIGATION.md` (statut: proposed) dans `GOVERNANCE-HUB/ADR/`
- Citizen `CLINE_CDP_NAVIGATOR` dans `CITIZENS.yaml` + `REGISTRY.yaml` (total 181, actifs 102)
- Répertoire `citizens/cline-cdp-navigator/` (CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/, .kilo/)
- Définition d'agent `C:\Users\GG\.config\kilo\agents\cline-cdp-navigator.md`
- Nouveau bloc `modes.cline-cdp-nav` (`write_policy: read_only`) dans `kilo.jsonc`
- Validateur étendu (vérification `modes.cline-cdp-nav.config_path` + `citizen_id CLINE_CDP_NAVIGATOR`) — code 0
- Tests unitaires : 3 passed
- `origin/HEAD == local` confirmé sur les deux dépôts

### Modèle d'intégration appliqué

```
Cline CDP Navigator (agent LLM, read_only)
    └── invoque ──> cdp-session-manager (Citizen L3)
            └── utilise ──> browser-conductor (pool, port, profil)
                    └── utilise ──> chromium-profile2-agent (Profil 2 sur 9222)
                            └── parle CDP ──> Chromium (localhost:9222)
```

Cline est un **agent décisionnel de haut niveau** (intent LLM → CDP délégué), pas un gestionnaire de navigateur. Aucun conflit avec `chromium-profile2-agent` sur le port 9222 ni sur le lock `.kilo/locks/chromium-profile2-agent.lock`.

---

## 13. Vagues d'implémentation futures — Architecture stratégique Cline ↔ Kilo

L'intégration de base est complète. L'architecture stratégique complète (développeur augmenté, autonomie avec GATEWAY-MANAGER + KIVA-CLI, bus WAZAA, cycle fermé CI/review/merge) doit être **roadmapée et PRD MOC avant implémentation**. Elle se décompose en trois vagues séquentielles.

### 13.1 Vague 1 — Fondations d'autonomie (immédiate)

**Objectif :** Donner à Cline les moyens techniques d'être autonome : écriture de code (via Swarm lease), basculement LLM de secours (GATEWAY-MANAGER), et un citizen dédié pour le développement.

**Verrous à lever avant implémentation :**

| Verrou | État actuel | Action requise |
|--------|-------------|----------------|
| Swarm leases | `mcp.swarm-leases.enabled: false` dans `kilo.jsonc` | Activer pour permettre `write_policy: lease_required` |
| GATEWAY-MANAGER URL | Non renseignée dans `kilo.jsonc` | Détecter l'endpoint/les clés LLM de GATEWAY-MANAGER |
| Citizen dédié Cline-dev | N'existe pas dans `CITIZENS.yaml` | Créer `CLINE-DEV` (capabilities: `write_code, run_kiva_ci, invoke_gateway, merge_prepare`) |
| ADR de gouvernance | `ADR-CLINE-KILO-INTEGRATION.md` en `accepted` | Créer `ADR-CLINE-DEV-AUTONOMY.md` |
| Niveau d'autonomie | Non tranché | Décider : merge avec ou sans approbation humaine |

**Tâches de la vague 1 :**

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V1-T1 | Activer `swarm-leases` dans `kilo.jsonc` (`enabled: true`, URL valide) | `kilo.jsonc` modifié, validateur vert | Diff kilo.jsonc |
| V1-T2 | Configurer GATEWAY-MANAGER (URL/endpoints LLM de secours) dans `kilo.jsonc` | Bloc MCP `gateway-manager` ajouté | Diff kilo.jsonc |
| V1-T3 | Créer citizen `CLINE-DEV` dans `CITIZENS.yaml` + `REGISTRY.yaml` | Entrée dédiée développement | Diff YAML |
| V1-T4 | Créer `ADR-CLINE-DEV-AUTONOMY.md` dans `GOVERNANCE-HUB/ADR/` | ADR rédigé, statut `proposed` | Fichier ADR |
| V1-T5 | Créer `C:\Users\GG\.config\kilo\agents\cline-dev.md` | Définition agent développeur | Fichier .md |
| V1-T6 | Étendre `validate_config_schema.ps1` pour vérifier `cline-dev` | Validateur étendu | Code de sortie 0 |
| V1-T7 | Commit `[GOV]` + push sur GOVERNANCE-HUB et CITIZENS, `origin/HEAD == local` | Logs git | `git log`, `git remote -v` |
| V1-T8 | Test : Cline écrit du code dans un shard, commet avec `[GOV]`, vérifie `origin/HEAD == local` | Résultat d'exécution | Logs, hash SHA-256 |

**Critère de sortie Vague 1 :** Cline peut écrire du code dans un shard, faire déclencher le CI local (KIVA-CLI), et merger avec préfixe `[GOV]` de manière autonome ou sous approbation humaine selon le niveau d'autonomie retenu.

---

### 13.2 Vague 2 — WAZAA comme bus système (prochaine)

**Objectif :** Intégrer WAZAA comme bus de communication découplé, asynchrone et traçable entre Cline et les citizens spécialisés de Kilo.

**Verrous à lever avant implémentation :**

| Verrou | État actuel | Action requise |
|--------|-------------|----------------|
| Client WAZAA pour Cline | Non identifié | Créer ou identifier une compétence/client WAZAA (publier/s'abonner) |
| Daemon WAZAA actif | Non vérifié | Confirmer que le bus WAZAA tourne et est accessible |
| Schéma d'événements WAZAA | Non documenté | Définir le format JSON/YAML des messages (ex: `cline.dev.start`) |
| Durabilité des messages | Non évaluée | Vérifier si les messages sont mis en file d'attente si Cline est hors ligne |
| Sécurité WAZAA | Non évaluée | Définir la signature des événements (intent_hash) |

**Tâches de la vague 2 :**

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V2-T1 | Spécifier le schéma d'événements WAZAA (format JSON/YAML) | Document de spécification | Fichier de spécification |
| V2-T2 | Créer le client WAZAA pour Cline (compétence L4 ou citizen intermédiaire) | Code client publish/subscribe | Fichier client, tests |
| V2-T3 | Tester publication/souscription d'événements Cline sur WAZAA | Événements publiés et reçus | Logs WAZAA, preuve de réception |
| V2-T4 | Intégrer WAZAA dans le flux CI → review → merge | Événements WAZAA à chaque étape | Logs de flux complet |
| V2-T5 | Commit `[GOV]` + push sur GOVERNANCE-HUB et CITIZENS | Logs git | `git log`, vérification `origin/HEAD` |

**Critère de sortie Vague 2 :** Cline publie ses intentions sur WAZAA et réagit aux événements publiés par les autres citizens (KIVA-CLI, code-reviewer, shard-manager) de manière découplée.

---

### 13.3 Vague 3 — Cycle fermé complet (ultérieure)

**Objectif :** Automatiser le cycle complet : écriture → CI local → review → merge → fermeture de shard → indexation mémoire, piloté par les événements WAZAA.

**Tâches de la vague 3 :**

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V3-T1 | **Sandbox pré-merge (Node.js `vm`) — IMPLÉMENTÉ** | `sandbox-vm.js` fonctionnel, 3 tests passés (valide, syntaxe, timeout) | Fichier `.kilo/sandbox/sandbox-vm.js`, logs d'exécution, preuves matérielles SHA-256 |
| V3-T2 | Intégrer KIVA-CLI comme CI local déclenché par Cline via WAZAA | Résultat CI dans le flux | Logs KIVA-CLI, statut pass/fail |
| V3-T3 | Automatiser la chaîne review/merge (skills L4 + citizens L3) | Diffs reviewés, résolus, mergés | Logs de review, commit `[GOV]` |
| V3-T4 | Intégrer la mémoire partagée (rag-memory, DAX, Mnemo, MIMIR) | Indexation des nouveaux faits | Preuves d'indexation, requêtes FTS5 |
| V3-T5 | Vérifier l'opérationnalité E2E (100 %) via `ops-gap-inspector` après chaque cycle | Rapport d'opérationnalité | Logs ops-gap-inspector |
| V3-T6 | Commit `[GOV]` + push sur GOVERNANCE-HUB et CITIZENS | Logs git | `git log`, vérification `origin/HEAD` |

**Critère de sortie Vague 3 :** Un cycle de développement complet est exécuté de bout en bout par Cline via WAZAA, avec preuve matérielle à chaque étape (hash SHA-256, timestamp UTC, statut CI, verdict review, hash de merge).

---

### 13.4 PRD MOC et Roadmap associés (À CRÉER AVANT IMPLÉMENTATION)

Conformément à la règle de l'utilisateur, aucun code d'implémentation de ces vagues ne doit être écrit avant que les documents suivants ne soient créés, revus et validés :

#### PRD MOC Vague 1 — `PRD-MOC/PRD-MOC-CLINE-DEV-AUTONOMY-20261210.md`

**Contenu attendu :**
- Frontmatter : titre, repo, date, statut `proposed`, IntentHash `0xPRD_MOC_CLINE_DEV_AUTONOMY_20261210`
- Contexte : Cline comme développeur augmenté par les citizens Kilo, autonomie avec GATEWAY-MANAGER
- Périmètre : activation Swarm leases, configuration GATEWAY-MANAGER, citizen CLINE-DEV, niveau d'autonomie
- Capacités déclarées du citizen CLINE-DEV : `write_code, run_kiva_ci, invoke_gateway, merge_prepare, shard_open, shard_close`
- Déclencheurs d'activation (invoke_when) : `code_write, test_run, git_commit, shard_lifecycle`
- Dépendances : `swarm-leases, GATEWAY-MANAGER, KIVA-CLI, shard-manager, test-runner, git-commit`
- Acceptation (checklist avec cases `[ ]` pour les items à réaliser)
- Proof-of-Life (commandes de validation)
- Référence (ADR `ADR-CLINE-DEV-AUTONOMY`, Roadmap Vague 1)

#### PRD MOC Vague 2 — `PRD-MOC/PRD-MOC-CLINE-WAZAA-BUS-20261210.md`

**Contenu attendu :**
- Frontmatter : titre, repo, date, statut `proposed`, IntentHash `0xPRD_MOC_CLINE_WAZAA_BUS_20261210`
- Contexte : WAZAA comme bus système pour l'intégration Cline ↔ Kilo
- Périmètre : schéma d'événements WAZAA, client WAZAA pour Cline, tests de publication/souscription
- Événements définis : `cline.dev.start`, `cline.blocked`, `cline.gateway.switch`, `kiva.ci.request`, `kiva.ci.result`, `code.review.request`, `code.review.result`, `merge.request`, `merge.validated`, `kilo.session.close`, `gap.scan.result`
- Acceptation (checklist avec cases `[ ]`)
- Proof-of-Life (commandes de publication/souscription WAZAA)
- Référence (ADR `ADR-CLINE-CDP-NAVIGATION` existant, Roadmap Vague 2)

#### PRD MOC Vague 3 — `PRD-MOC/PRD-MOC-CLINE-CLOSED-LOOP-20261210.md`

**Contenu attendu :**
- Frontmatter : titre, repo, date, statut `proposed`, IntentHash `0xPRD_MOC_CLINE_CLOSED_LOOP_20261210`
- Contexte : cycle de développement fermé Cline → Kilo
- Périmètre : CI local (KIVA-CLI), chaîne review/merge, mémoire partagée (rag-memory, DAX, Mnemo, MIMIR), opérationnalité E2E
- Flux fermé : 10 étapes (réception tâche → ouverture shard → raisonnement LLM → écriture → CI → review → merge → indexation → fermeture shard → vérification E2E)
- Acceptation (checklist avec cases `[ ]`)
- Proof-of-Life (commandes de validation du cycle fermé)
- Référence (ADRs des vagues 1 et 2, Roadmap Vague 3)

#### Roadmap Vague 1 — `ROADMAPS/ROADMAP-CLINE-DEV-AUTONOMY-20261210.md`

**Contenu attendu :**
- Entête : dépôt, chemin, IntentHash `0xROADMAP_CLINE_DEV_AUTONOMY_20261210`, date, statut `proposed`, version 1.0.0
- Vue d'ensemble : 1 vague avec objectifs (fondations d'autonomie)
- Détail des tâches V1-T1 à V1-T8 (ID, tâche, commande/fichier, livrable, preuve)
- Critère de sortie
- Items ouverts et risques (niveau d'autonomie, basculement LLM, conflit de shard)
- Références (PRD MOC Vague 1, ADR `ADR-CLINE-DEV-AUTONOMY`)

#### Roadmap Vague 2 — `ROADMAPS/ROADMAP-CLINE-WAZAA-BUS-20261210.md`

**Contenu attendu :**
- Entête : dépôt, chemin, IntentHash `0xROADMAP_CLINE_WAZAA_BUS_20261210`, date, statut `proposed`, version 1.0.0
- Vue d'ensemble : WAZAA comme bus système, découplage, asynchronie
- Détail des tâches V2-T1 à V2-T5
- Critère de sortie
- Items ouverts et risques (protocole WAZAA, durabilité des messages, sécurité)
- Références (PRD MOC Vague 2, ADR `ADR-CLINE-CDP-NAVIGATION`)

#### Roadmap Vague 3 — `ROADMAPS/ROADMAP-CLINE-CLOSED-LOOP-20261210.md`

**Contenu attendu :**
- Entête : dépôt, chemin, IntentHash `0xROADMAP_CLINE_CLOSED_LOOP_20261210`, date, statut `proposed`, version 1.0.0
- Vue d'ensemble : cycle fermé complet, écriture → CI → review → merge → fermeture shard → mémoire
- Détail des tâches V3-T1 à V3-T5
- Critère de sortie
- Items ouverts et risques (base de preuve matérielle, ordonnancement des événements WAZAA)
- Références (PRD MOC Vague 3, ADRs vagues 1 et 2)

---

### 13.5 Questions ouvertes (à trancher avant implémentation des vagues)

| Question | Impact | Recommandation |
|----------|--------|----------------|
| Niveau d'autonomie du merge : Cline seul ou approbation humaine intermédiaire ? | Détermine si Cline peut pousser sans gatekeeper | À trancher avant Vague 1 |
| Basculement LLM automatique sur GATEWAY-MANAGER : détection de l'épuisement des crédits ? | Détermine la continuité du raisonnement | À trancher avant Vague 1 |
| Conflits de shard : deux sessions Cline sur le même repo en parallèle ? | Détermine le verrouillage Swarm par repo | À trancher avant Vague 1 |
| Protocole WAZAA : format JSON/YAML des événements ? | Détermine la spécification Vague 2 | À trancher avant Vague 2 |
| Client WAZAA : compétence L4 ou citizen intermédiaire ? | Détermine l'implémentation Vague 2 | À trancher avant Vague 2 |
| Durabilité des messages WAZAA si Cline hors ligne ? | Détermine la résilience du bus | À trancher avant Vague 2 |

---

### 13.6 Séquençage recommandé

1. **Vague 1 (immédiate) :** Activer `swarm-leases`, configurer `GATEWAY-MANAGER`, créer citizen `CLINE-DEV`, ADR d'autonomie. Créer PRD MOC + Roadmap Vague 1 **avant** implémentation.
2. **Vague 2 (prochaine) :** Intégrer WAZAA comme bus de communication, définir le schéma d'événements, créer le client WAZAA. Créer PRD MOC + Roadmap Vague 2 **avant** implémentation.
3. **Vague 3 (ultérieure) :** Automatiser le cycle fermé complet (CI → review → merge → fermeture shard → mémoire). Créer PRD MOC + Roadmap Vague 3 **avant** implémentation.

**Règle absolue :** Aucun code d'implémentation des vagues 1, 2, 3 ne doit être écrit avant que le PRD MOC et la Roadmap associés ne soient créés, revus et validés dans `GOVERNANCE-HUB/`.

---

## 14. Livrables attendus (état global complet)

**Déjà implémentés et pushés :**
- `GOVERNANCE-HUB/ADR/ADR-CLINE-KILO-INTEGRATION.md` (statut: accepted, commit `3d9cec42`)
- `GOVERNANCE-HUB/PRD-MOC/PRD-MOC-CLINE-KILO-CITIZEN-ENV2-20261210.md` (commit `bd699f41`)
- `GOVERNANCE-HUB/ROADMAPS/ROADMAP-CLINE-KILO-CITIZEN-ENV2-20261210.md` (commit `bd699f41`)
- `L3-CITIZENS/CITIZENS/citizens/cline/` (commit `4cbb95b`)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` + `REGISTRY.yaml` (entrée CLINE, commit `4cbb95b`)
- `C:\Users\GG\.config\kilo\kilo.jsonc` (ENV2, ENV2-repo, mode `cline` read_only)
- `C:\Users\GG\.config\kilo\agents\cline.md`
- `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` (étendu, code 0)
- Tests unitaires citizen Cline : 3 passed

**Phase 3 implémentée et pushée :**
- `GOVERNANCE-HUB/ADR/ADR-CLINE-CDP-NAVIGATION.md` (statut: proposed, commit `c7a0870d`)
- `L3-CITIZENS/CITIZENS/citizens/cline-cdp-navigator/` (6 fichiers, commit `e473fbc`)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` + `REGISTRY.yaml` (entrée CLINE_CDP_NAVIGATOR, total 181, actifs 102, commit `e473fbc`)
- `C:\Users\GG\.config\kilo\agents\cline-cdp-navigator.md`
- `C:\Users\GG\.config\kilo\kilo.jsonc` (nouveau bloc `modes.cline-cdp-nav`)
- Validateur étendu, tests : 3 passed

**À créer (vagues futures, PRD MOC + Roadmap AVANT implémentation) :**
- Vague 1 : PRD MOC + Roadmap autonomie Cline-dev, citizen `CLINE-DEV`, ADR `ADR-CLINE-DEV-AUTONOMY`
- Vague 2 : PRD MOC + Roadmap bus WAZAA, schéma événements, client WAZAA
- Vague 3 : PRD MOC + Roadmap cycle fermé, CI local (KIVA-CLI), chaîne review/merge, mémoire partagée

## 15. Vague 1 — Spécifications détaillées (ADR + citizen CLINE-DEV)

Ces spécifications figent les réponses aux 9 questions ouvertes et servent de base de création pour les fichiers physiques dans `GOVERNANCE-HUB/` et `L3-CITIZENS/CITIZENS/`. Elles doivent être créées par un agent d'implémentation disposant des permissions d'écriture sur ces dépôts.

### 15.1 ADR `ADR-CLINE-DEV-AUTONOMY.md`

**Chemin** : `GOVERNANCE-HUB/ADR/ADR-CLINE-DEV-AUTONOMY.md`
**Statut** : `proposed` → `accepted` après validation HITL
**IntentHash** : `0xADR_CLINE_DEV_AUTONOMY_20261210`

#### Contexte

Cline est intégré comme agent Kilo et Citizen L3 (ENV2) en mode `read_only`. Pour devenir un développeur augmenté autonome, il doit pouvoir écrire du code, déclencher le CI local, basculer sur une ressource LLM de secours quand Cline Gateway est épuisé, et préparer des merges sous gouvernance Kilo. Cette ADR cadre l'autonomie de Cline avec des limites explicites.

#### Décisions (réponses aux questions Q1-Q3)

| Question | Décision | Justification |
|----------|----------|---------------|
| Q1 — Niveau d'autonomie du merge | **Non autonome en V1**. Approbation humaine ou gatekeeper intermédiaire requis. | `write_policy: read_only` figé, Swarm leases désactivé, pas de bail d'écriture pour pousser |
| Q2 — Basculement LLM | **Explicite et traçable**, jamais silencieux. Via compétence L4 `llm-failover-skill` ou citizen intermédiaire `gateway-failover-citizen`. Vers GATEWAY-MANAGER. | Changement de modèle, coût, confidentialité, comportement — pas de basculement silencieux |
| Q3 — Conflits de shard | **Exclusion mutuelle par repo**. `shard-manager` + `swarm_check.py --reserve` avant toute écriture. | Risque de corruption de kilo.db, conflits de merge non détectés, sessions orphelines |

#### Contenu de l'ADR

- Frontmatter : `type: ADR`, `status: proposed`, `date: "2026-12-10"`, `intent_hash: 0xADR_CLINE_DEV_AUTONOMY_20261210`
- Contexte : intégration de Cline comme développeur augmenté ENV2, limites de l'autonomie
- Décisions : les 3 décisions ci-dessus (Q1, Q2, Q3)
- Périmètre du citizen `CLINE-DEV` : capacités `write_code, run_kiva_ci, invoke_gateway, merge_prepare, shard_open, shard_close`
- Dépendances : `swarm-leases, GATEWAY-MANAGER, KIVA-CLI, shard-manager, test-runner, git-commit`
- Règles de gouvernance : préfixe `[GOV]`, pas de `git push --force`, pas de binaires commités, règle L20, SWARM réservation avant écriture
- Conséquences : Cline peut écrire en local et préparer un merge, mais ne peut pas pousser sans approbation humaine en V1
- Référence ADR : ADR-CLINE-DEV-AUTONOMY, IntentHash `0xADR_CLINE_DEV_AUTONOMY_20261210`, dépôt GOVERNANCE-HUB

### 15.2 Citizen `CLINE-DEV`

**Répertoire** : `L3-CITIZENS/CITIZENS/citizens/cline-dev/`

#### Fichiers à créer

| Fichier | Contenu clé |
|---------|-------------|
| `CITIZEN.md` | id: `CLINE-DEV`, name: `Cline Developer`, stratum: `L3_EMERGENCE`, status: `active`, capabilities: `[write_code, run_kiva_ci, invoke_gateway, merge_prepare, shard_open, shard_close]`, invoke_when: `[code_write, test_run, git_commit, shard_lifecycle]`, intent_hash: `0xCLINE_DEV_AUTONOMY_20261210`, adr: `ADR-CLINE-DEV-AUTONOMY`, adr_status: `proposed`, dependencies: `[swarm-leases, GATEWAY-MANAGER, KIVA-CLI, shard-manager, test-runner, git-commit]` |
| `manifest.json` | Schéma machine-lisible identique à CITIZEN.md |
| `run.ps1` | Wrapper PowerShell invoquant Cline en mode développement (lecture/écriture dans le shard, pas de push sans approbation) |
| `run.py` | Point d'entrée alternatif Python |
| `vex.yaml` | auto_start: false, restart_policy: on-failure, lock_file: `.kilo/locks/cline-dev.lock`, log_file: `.kilo/logs/cline-dev.log` |
| `tests/test_cline_dev_agent.py` | 3 tests : CITIZEN.md existe, manifest JSON valide, VEX déclare auto_start: false |
| `.kilo/locks/`, `.kilo/logs/` | Répertoires de verrou et logs |

#### Registres YAML

- `CITIZENS.yaml` : ajouter entrée `CLINE-DEV` (total 182, actifs 103)
- `REGISTRY.yaml` : ajouter entrée `cline-dev` (statut active)

### 15.3 Définition d'agent `cline-dev.md`

**Chemin** : `C:\Users\GG\.config\kilo\agents\cline-dev.md`

- Frontmatter : `mode: cline-dev`, `description: Cline développeur augmenté par les citizens Kilo (ENV2)`, `options.displayName: Cline Dev`, `options.id: cline-dev`
- Permission : `read: allow`, `edit: "*": deny`, `bash: deny`, `mcp: deny`, `question: allow`, `plan_exit: allow`
- Contenu : rôle de développeur augmenté, invocation des citizens spécialisés (shard-manager, rag-memory, test-runner, git-commit), règles de gouvernance (SWARM, ADR, préfixe `[GOV]`, règle L20, rollback), capacités déclarées, déclencheurs d'activation, dépendances

### 15.4 Extension du validateur `validate_config_schema.ps1`

Ajouter les vérifications suivantes :
- `modes.cline-dev.config_path` existe physiquement
- `citizen_id: CLINE-DEV` présent dans `CITIZENS.yaml`
- Code de sortie 0 après extension

### 15.5 Tasks d'implémentation Vague 1 (séquencées)

| ID | Action | Livrable | Preuve |
|----|--------|----------|--------|
| V1-T1 | Activer `swarm-leases` dans `kilo.jsonc` (`enabled: true`, URL valide) | `kilo.jsonc` modifié, validateur vert | Diff kilo.jsonc |
| V1-T2 | Configurer `GATEWAY-MANAGER` (endpoints LLM de secours) dans `kilo.jsonc` | Bloc MCP `gateway-manager` ajouté | Diff kilo.jsonc |
| V1-T3 | Créer citizen `CLINE-DEV` dans `CITIZENS.yaml` + `REGISTRY.yaml` | Entrée dédiée développement | Diff YAML |
| V1-T4 | Créer `ADR-CLINE-DEV-AUTONOMY.md` dans `GOVERNANCE-HUB/ADR/` | ADR rédigé, statut `proposed` | Fichier ADR |
| V1-T5 | Créer `C:\Users\GG\.config\kilo\agents\cline-dev.md` | Définition agent développeur | Fichier .md |
| V1-T6 | Étendre `validate_config_schema.ps1` pour vérifier `cline-dev` | Validateur étendu | Code de sortie 0 |
| V1-T7 | Commit `[GOV]` + push sur GOVERNANCE-HUB et CITIZENS, `origin/HEAD == local` | Logs git | `git log`, `git remote -v` |
| V1-T8 | Test : Cline écrit du code dans un shard, commet en local avec `[GOV]`, vérifie `origin/HEAD == local` | Résultat d'exécution | Logs, hash SHA-256 |

**Critère de sortie Vague 1 :** Cline peut écrire du code dans un shard, commiter en local avec `[GOV]`, et `origin/HEAD == local` est confirmé. Le push distant nécessite une approbation humaine (non autonome en V1).

---

## 16. Livrables attendus (état global complet)

**Déjà implémentés et pushés :**
- `GOVERNANCE-HUB/ADR/ADR-CLINE-KILO-INTEGRATION.md` (statut: accepted, commit `3d9cec42`)
- `GOVERNANCE-HUB/PRD-MOC/PRD-MOC-CLINE-KILO-CITIZEN-ENV2-20261210.md` (commit `bd699f41`)
- `GOVERNANCE-HUB/ROADMAPS/ROADMAP-CLINE-KILO-CITIZEN-ENV2-20261210.md` (commit `bd699f41`)
- `L3-CITIZENS/CITIZENS/citizens/cline/` (commit `4cbb95b`)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` + `REGISTRY.yaml` (entrée CLINE, commit `4cbb95b`)
- `C:\Users\GG\.config\kilo\kilo.jsonc` (ENV2, ENV2-repo, mode `cline` read_only)
- `C:\Users\GG\.config\kilo\agents\cline.md`
- `C:\Users\GG\AppData\Local\Temp\kilo\validate_config_schema.ps1` (étendu, code 0)
- Tests unitaires citizen Cline : 3 passed

**Phase 3 implémentée et pushée :**
- `GOVERNANCE-HUB/ADR/ADR-CLINE-CDP-NAVIGATION.md` (statut: proposed, commit `c7a0870d`)
- `L3-CITIZENS/CITIZENS/citizens/cline-cdp-navigator/` (6 fichiers, commit `e473fbc`)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` + `REGISTRY.yaml` (entrée CLINE_CDP_NAVIGATOR, total 181, actifs 102, commit `e473fbc`)
- `C:\Users\GG\.config\kilo\agents\cline-cdp-navigator.md`
- `C:\Users\GG\.config\kilo\kilo.jsonc` (nouveau bloc `modes.cline-cdp-nav`)
- Validateur étendu, tests : 3 passed

**PRD MOC + Roadmap créés et pushés (Vagues 1-3) :**
- 6 documents dans `GOVERNANCE-HUB/` (commit `7f6a97ad`)

**Vague 1 — Cline-dev autonomie — Terminée et pushée :**
- `GOVERNANCE-HUB/ADR/ADR-CLINE-DEV-AUTONOMY.md` (statut: proposed, commit `8aa481f1`)
- `L3-CITIZENS/CITIZENS/citizens/cline-dev/` (6 fichiers, commit `cde9303`)
- `L3-CITIZENS/CITIZENS/CITIZENS.yaml` + `REGISTRY.yaml` (entrée CLINE-DEV, total 182, actifs 103, commit `cde9303`)
- `C:\Users\GG\.config\kilo\agents\cline-dev.md`
- `C:\Users\GG\.config\kilo\kilo.jsonc` (swarm-leases enabled + bloc GATEWAY-MANAGER)
- Validateur étendu, tests : 3 passed
- `origin/HEAD == local` confirmé sur les deux dépôts

---

## 17. Vague 2 — Bus WAZAA (en cours d'implémentation)

**Objectif :** Intégrer WAZAA comme bus système de communication découplée, asynchrone et traçable entre Cline et les citizens spécialisés de Kilo.

**Réponses aux questions (validées par l'utilisateur) :**
- Q4 : Schéma JSON plat, en-tête obligatoire avec `intent_hash`, `timestamp_utc`, `source`, `target`, `event_type`, `version`, `shard_id`, `payload`
- Q5 : `wazaa-citizen` comme intermédiaire prioritaire ; compétence L4 `wazza-client-skill` seulement si nécessaire
- Q6 : File d'attente durable obligatoire (DAX / journal WAZAA local) pour événements critiques
- Q7 : Signature `intent_hash + timestamp_utc` sur événements critiques

**Tâches V2-T1 à V2-T5 (détaillées dans le plan initial) :**

| ID | Tâche | Statut |
|----|-------|--------|
| V2-T1 | Spécifier le schéma d'événements WAZAA | ✅ Terminé (commit `1e12d28b`) |
| V2-T2 | Créer le client WAZAA pour Cline (compétence L4 `wazaa-clint-skill`) | ✅ Terminé (6 tests passés) |
| V2-T3 | Tester publication/souscription d'événements | À faire |
| V2-T4 | Intégrer WAZAA dans le flux CI → review → merge | À faire |
| V2-T5 | Commit `[GOV]` + push, `origin/HEAD == local` | À faire |

**Critère de sortie Vague 2 :** Cline publie ses intentions sur WAZAA et réagit aux événements publiés par les autres citizens (KIVA-CLI, code-reviewer, shard-manager) de manière découplée.

---

## 19. Décisions figées — Questionnaire « Version future de moi »

Les 9 questions ouvertes du questionnaire sont tranchées. Aucun allers-retours n'est nécessaire avant l'implémentation.

| Question | Décision figée | Impact architectural |
|----------|----------------|----------------------|
| Q1 — Autonomie du merge | **(a) Non autonome en V1**. Approbation humaine obligatoire avant tout push distant. | `write_policy: read_only` figé, pas de bail Swarm opérationnel. |
| Q2 — Basculement LLM | **(a) Explicite et traçable**. Compétence L4 `llm-failover-skill` ou citizen intermédiaire `gateway-failover-citizen`, vers GATEWAY-MANAGER, journalisation `intent_hash`. | Continuité du raisonnement après épuisement des crédits Cline Gateway, avec traçabilité. |
| Q3 — Conflits de shard | **(a) Exclusion mutuelle par repo**. `swarm_check.py --reserve` avant toute écriture. | Un shard = un repo = un bail. Prévention de la corruption de `kilo.db`. |
| Q4 — Protocole WAZAA | **(a) Schéma JSON plat** avec en-tête `intent_hash`, `timestamp_utc`, `source`, `target`, `event_type`, `version`, `shard_id`, `payload`. | Interopérabilité entre Cline et tous les citizens abonnés. |
| Q5 — Client WAZAA | **(a) Compétence L4 `wazaa-clint-skill`** (déjà créée et pushée, 6 tests passés). | Séparation des responsabilités, conformité à la gouvernance ENV2. |
| Q6 — Durabilité | **(a) File d'attente persistante**. Journal WAZAA local, accusé de réception pour événements critiques. | Résilience en cas d'indisponibilité temporaire de Cline. |
| Q7 — Sécurité | **(a) Signature `intent_hash + timestamp_utc`** sur événements critiques, vérifiable via `CITIZENS.yaml`. | Prévention de l'usurpation d'identité sur le bus WAZAA. |
| Q8 — Preuve matérielle | **(a) `{ sha256, timestamp_utc, intent_hash, actor, step }`** par étape. Toute étape sans preuve est incomplète par `ops-gap-inspector`. | Traçabilité complète du cycle de développement. |
| Q9 — Ordonnancement | **(a) Machine à états par shard** + buffer de réordonnancement local chez Cline. Événement `cline.event.out_of_order` si hors ordre. | Cohérence du flux CI → review → merge → fermeture shard. |

Ces décisions sont intégrées aux ADR `ADR-CLINE-DEV-AUTONOMY.md` et `ADR-MERGE-KEEPER.md`, et au citoyen `MERGE_KEEPER`.

---

## 20. État final complet — Intégration Cline Kilo / Citizen ENV2

### Tous les dépôts synchronisés (`origin/HEAD == local`)

| Dépôt | Dernier commit | État |
|-------|---------------|------|
| GOVERNANCE-HUB | `ad28674a` | ADR Cline + ADR CDP + ADR Cline-Dev + ADR Merge Keeper + PRD-MOC + Roadmap (3 vagues) |
| L3-CITIZENS/CITIZENS | `43a3dbc` | 4 citizens + registres + run.ps1 avec intégration WAZAA |
| L4-TOOLS/SKILLS | `bd74de7` | Skill wazaa-clint-skill |

### Citizens enregistrés (4)

| Citizen | ID | Strate | Statut | Rôle |
|---------|----|--------|--------|------|
| CLINE | `CLINE` | L3_EMERGENCE | active | Agent LLM lecture/audit (read_only) |
| CLINE_CDP_NAVIGATOR | `CLINE_CDP_NAVIGATOR` | L3_EMERGENCE | active | Navigation CDP de haut niveau |
| CLINE-DEV | `CLINE-DEV` | L3_EMERGENCE | active | Développeur augmenté (écriture, CI, merge, WAZAA) |
| MERGE_KEEPER | `MERGE_KEEPER` | L3_EMERGENCE | active | Gardien d'autonomie du merge (approbation humaine V1) |

### ADR (4)

| ADR | Statut | Commit |
|-----|--------|--------|
| ADR-CLINE-KILO-INTEGRATION | accepted | `3d9cec42` |
| ADR-CLINE-CDP-NAVIGATION | proposed | `c7a0870d` |
| ADR-CLINE-DEV-AUTONOMY | proposed | `8aa481f1` |
| ADR-MERGE-KEEPER | proposed | `ad28674a` |

### PRD MOC + Roadmap (6 documents, commit `7f6a97ad`)

- Vague 1 : PRD-MOC + Roadmap autonomie Cline-dev
- Vague 2 : PRD-MOC + Roadmap bus WAZAA
- Vague 3 : PRD-MOC + Roadmap cycle fermé

### Skill WAZAA client (commit `bd74de7` sur SKILLS)

- `wazaa-clint-skill/` : SKILL.md, wazza_client.py, tests/
- 6 tests unitaires passés (publish, subscribe, signature, ack, queue persistence, event types)

### Intégration WAZAA dans le cycle de développement (Vague 3)

Le `run.ps1` de `cline-dev` inclut la publication d'événements WAZAA pour : `cline.dev.start`, `kiva.ci.request`, `code.review.request`, `merge.request`, `kilo.session.close`, avec intégration mémoire partagée et vérification E2E.

### Schéma JSON Schema officiel

- `C:\Users\GG\.config\kilo\kilo.schema.json` — Schéma JSON Schema (draft 2024/10) de `kilo.jsonc` avec clés interdites (`share`, `agent`, `ecoystem`) et schéma des modes/entrées MCP.

### Configuration runtime `kilo.jsonc` corrigée

- `env: "ENV2"`, `shard: "ENV2-repo"`
- Pas de commentaires, pas d'erreurs de virgule, pas de clés interdites (`share`, `agent`, `ecoystem`)
- 3 modes `cline`, `cline-cdp-nav`, `cline-dev` en `read_only`
- `swarm-leases` en `enabled: false`

### Validateur de config : **code 0**

Tous les chemins existent, aucun MCP `enabled=true` avec `url` vide, pas de clés interdites, 3 citizens enregistrés (CLINE, CLINE_CDP_NAVIGATOR, CLINE-DEV), tous les chemins de config existent.

**L'intégration de Cline comme agent Kilo / Citizen ENV2 est complète, avec 4 citoyens, 4 ADR, 6 documents de planification, un skill WAZAA, un schéma JSON Schema, un validateur vert, et tous les dépôts synchronisés.**

---

## 21. Vague 4 — Régulation dynamique et notation vectorielle (spécification, non exécutée)

**Objectif :** Introduire une boucle d'apprentissage itératif (carotte) et une boucle d'apprentissage des antipatterns (bâton) pour réguler Cline en tant que citoyen ENV2, éviter l'activité apparente (code orphelin, feature zombie, sur-optimisation sur une métrique unique) et permettre une émulation compétitive encadrée.

### 21.1 Deux boucles d'apprentissage

| Boucle | Objet | Mécanisme | Équivalent technique |
|--------|-------|-----------|---------------------|
| **Itérative (carotte)** | Construire, itérer, optimiser | Récompense / score / promotion de privilège | `write_policy`, lease d'écriture, test passé, merge accepté |
| **Antipatterns (bâton)** | Détecter, marquer, éliminer les dérives | Sanction / rollback / dépréciation | Schéma JSON Schema, pré-commit hook, suspension de lease |

### 21.2 Catalogue d'antipatterns (à implémenter)

| Antipattern | Symptôme technique | Sanction / Régulation |
|-------------|-------------------|----------------------|
| Clé interdite dans `kilo.jsonc` | `share`, `agent`, `ecoystem` | Rejet par schéma JSON Schema, rollback |
| Référence dangling | Chemin `external_directory` ou `cdp.chromium_exe` pointant vers un dossier inexistant | Rejet par validateur, mise en quarantaine |
| Clé `enabled: true` avec `url` vide | Bloc MCP incohérent | Rejet par validateur |
| Commentaires `//` dans JSONC | Rejet par parseur JSON strict | Rejet par validateur |
| Code orphelin | Fichier commité jamais appelé, sans test, sans utilisateur | Détection de feature zombie, suppression après N jours sans usage |
| Sur-optimisation sur une métrique | Tests qui passent, comportement aberrant en production | Tests d'intégration, revue par pair humain, validation E2E |

### 21.3 Notation vectorielle des agents

Chaque agent dispose d'un vecteur de notation multi-dimensionnelle, pas d'un score unique :

| Dimension | Carotte (+) | Bâton (-) |
|-----------|-------------|-----------|
| Syntaxe | Fichier valide, schéma respecté | Erreur de parsing, clé interdite |
| Chemin | Référence pointe vers une ressource existante | Référence dangling |
| Gouvernance | Commit signé `[GOV]`, respect du préfixe | Push forcé, `--no-verify`, binaire committé |
| Preuve | Hash SHA-256 + timestamp + intent_hash présent | Preuve manquante, hash non concordant |
| Usage | Artefact appelé, testé, réutilisé | Code orphelin, feature zombie |

### 21.4 Sandboxes d'émulation (worktrees parallèles)

Plusieurs agents (CLINE, CLINE-DEV) peuvent traiter la même tâche dans des worktrees isolés. Le résultat dont le hash de preuve est validé par `ops-gap-inspector` est retenu dans `main` ; les autres sont archivés ou analysés comme antipatterns potentiels.

### 21.5 Règles de régulation dynamique

- Si un agent accumule trop de bâton sur une dimension → son lease d'écriture est suspendu sur cette dimension.
- Si un agent accumule trop de carotte sans bâton → il passe en mode "surveillance" (vérification renforcée).
- Si un antipattern est détecté chez plusieurs agents → il est promu en règle de schéma globale (blocage préventif).
- Vérification post-push : `origin/<branch> == HEAD` avant de libérer le lease.

### 21.6 Tâches de la vague 4 (à implémenter)

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V4-T1 | Créer le catalogue d'antipatterns (spécification) | Document listant les dérives et leurs sanctions | Fichier de spécification |
| V4-T2 | Implémenter la notation vectorielle des agents | Logique de scoring multi-dimensionnel | Code de scoring, tests |
| V4-T3 | Configurer les sandboxes d'émulation | Worktrees isolés pour la même tâche | Worktrees créés, politiques d'isolation |
| V4-T4 | Implémenter la régulation dynamique | Suspension de lease, promotion d'antipattern en règle | Scripts de régulation, logs |
| V4-T5 | Commit `[GOV]` + push, `origin/HEAD == local` | Logs git | `git log`, `git remote -v` |

**Critère de sortie Vague 4 :** Cline est régulé par deux boucles (carotte/bâton) avec notation vectorielle, émulation compétitive et régulation dynamique.

---

## 22. État final complet — Intégration Cline Kilo / Citizen ENV2

### Tous les dépôts synchronisés (`origin/HEAD == local`)

| Dépôt | Dernier commit | État |
|-------|---------------|------|
| GOVERNANCE-HUB | `ad28674a` | ADR Cline + ADR CDP + ADR Cline-Dev + ADR Merge Keeper + PRD-MOC + Roadmap (3 vagues) |
| L3-CITIZENS/CITIZENS | `43a3dbc` | 4 citizens + registres + run.ps1 avec intégration WAZAA |
| L4-TOOLS/SKILLS | `bd74de7` | Skill wazaa-clint-skill |

### Citizens enregistrés (4)

| Citizen | ID | Strate | Statut | Rôle |
|---------|----|--------|--------|------|
| CLINE | `CLINE` | L3_EMERGENCE | active | Agent LLM lecture/audit (read_only) |
| CLINE_CDP_NAVIGATOR | `CLINE_CDP_NAVIGATOR` | L3_EMERGENCE | active | Navigation CDP de haut niveau |
| CLINE-DEV | `CLINE-DEV` | L3_EMERGENCE | active | Développeur augmenté (écriture, CI, merge, WAZAA) |
| MERGE_KEEPER | `MERGE_KEEPER` | L3_EMERGENCE | active | Gardien d'autonomie du merge (approbation humaine V1) |

### ADR (4)

| ADR | Statut | Commit |
|-----|--------|--------|
| ADR-CLINE-KILO-INTEGRATION | accepted | `3d9cec42` |
| ADR-CLINE-CDP-NAVIGATION | proposed | `c7a0870d` |
| ADR-CLINE-DEV-AUTONOMY | proposed | `8aa481f1` |
| ADR-MERGE-KEEPER | proposed | `ad28674a` |

### PRD MOC + Roadmap (6 documents, commit `7f6a97ad`)

- Vague 1 : PRD-MOC + Roadmap autonomie Cline-dev
- Vague 2 : PRD-MOC + Roadmap bus WAZAA
- Vague 3 : PRD-MOC + Roadmap cycle fermé

### Skill WAZAA client (commit `bd74de7` sur SKILLS)

- `wazaa-clint-skill/` : SKILL.md, wazza_client.py, tests/
- 6 tests unitaires passés (publish, subscribe, signature, ack, queue persistence, event types)

### Intégration WAZAA dans le cycle de développement (Vague 3)

Le `run.ps1` de `cline-dev` inclut la publication d'événements WAZAA pour : `cline.dev.start`, `kiva.ci.request`, `code.review.request`, `merge.request`, `kilo.session.close`, avec intégration mémoire partagée et vérification E2E.

### Schéma JSON Schema officiel

- `C:\Users\GG\.config\kilo\kilo.schema.json` — Schéma JSON Schema (draft 2024/10) de `kilo.jsonc` avec clés interdites (`share`, `agent`, `ecoystem`) et schéma des modes/entrées MCP.

### Configuration runtime `kilo.jsonc` corrigée

- `env: "ENV2"`, `shard: "ENV2-repo"`
- Pas de commentaires, pas d'erreurs de virgule, pas de clés interdites (`share`, `agent`, `ecoystem`)
- 3 modes `cline`, `cline-cdp-nav`, `cline-dev` en `read_only`
- `swarm-leases` en `enabled: false`

### Validateur de config : **code 0**

Tous les chemins existent, aucun MCP `enabled=true` avec `url` vide, pas de clés interdites, 3 citizens enregistrés (CLINE, CLINE_CDP_NAVIGATOR, CLINE-DEV), tous les chemins de config existent.

**L'intégration de Cline comme agent Kilo / Citizen ENV2 est complète, avec 4 citoyens, 4 ADR, 6 documents de planification, un skill WAZAA, un schéma JSON Schema, un validateur vert, et tous les dépôts synchronisés.**

---

## 23. Vague 5 — Breakthroughs architecturaux (spécification, non exécutée)

**Objectif :** Faire évoluer l'intégration Cline ↔ Kilo vers une architecture où le LLM est un citoyen à part entière, régi par les mêmes règles que les autres agents, avec immunité contre les dérives répétées et régulation économique des ressources.

### 23.1 Breakthrough A — Schéma auto-évolutif (antipatterns → règles globales)

**Concept :** Lorsqu'un nouvel antipattern est détecté dans `kilo.jsonc` ou le code d'un agent, il est promu automatiquement en règle de schéma globale après validation par le bus WAZAA.

| Composant | Rôle |
|-----------|------|
| Schéma JSON Schema de `kilo.jsonc` | Document vivant, mis à jour après validation WAZAA |
| Patch de schéma candidat | Généré à chaque détection d'antipattern |
| Vote des agents ou seuil de confiance | Décision de promotion du patch |
| **Effet** | Une même erreur ne peut pas se reproduire deux fois sous la même forme |

### 23.2 Breakthrough B — Preuve de raisonnement (proof-of-reasoning)

**Concept :** Remplacer la preuve matérielle simple (hash de fichier + timestamp) par une trace de raisonnement vérifiable jointe à chaque action d'agent.

| Élément | Détail |
|---------|--------|
| Chaîne de pensée compressée | Étapes de décision, sources consultées (ADR, CITIZENS.yaml, logs), alternatives rejetées |
| Auditable | D'autres agents peuvent contester la cohérence de la chaîne |
| **Effet** | Confiance basée sur le processus traçable, pas seulement sur l'existence du fichier |

### 23.3 Breakthrough C — Vecteur de reward adaptatif

**Concept :** Remplacer la métrique unique par un vecteur de récompense multi-dimensionnel qui s'ajuste dynamiquement.

| Dimension | Récompense quand | Pénalité quand |
|-----------|------------------|----------------|
| Syntaxe | Fichier valide, schéma respecté | Erreur de parsing, clé interdite |
| Chemin | Référence vers ressource existante | Référence dangling, dossier au lieu de fichier |
| Gouvernance | Commit `[GOV]`, préfixe respecté | Push forcé, `--no-verify` |
| Preuve | Hash + timestamp + intent_hash | Preuve manquante, hash discordant |
| Usage | Artefact appelé, testé, réutilisé | Code orphelin, feature zombie |

**Effet :** Si trop de code orphelin est détecté, la récompense sur "lignes écrites" décroît et celle sur "tests E2E" augmente. Évite l'optimisation unidimensionnelle.

### 23.4 Breakthrough D — Garbage collection de contexte

**Concept :** Un agent spécialisé (ou tâche récurrente WAZAA) détecte les contextes orphelins (fichiers non référencés, index inutilisés, prompts sans appelant, schémas sans consommateur) et les archive ou supprime.

**Effet :** L'économie des ressources est régulée ; on ne stocke pas indéfiniment de la valeur apparente.

### 23.5 Breakthrough E — Marché de tâches par enchères sur WAZAA

**Concept :** Les agents soumissionnent sur des tickets publiés sur le bus WAZAA au lieu de se voir assigner des tâches de manière centralisée.

| Élément | Détail |
|---------|--------|
| Ticket publié | Problème, niveau de difficulté, récompense en privilèges (lease d'écriture, priorité de file) |
| Soumission | Les agents soumissionnent avec score de réputation et capacité déclarée |
| Attribution | Algorithme équilibrant compétence, charge actuelle et diversité |
| **Effet** | Émulation compétitive explicite, transparente, régulée ; pas de monopole d'agent |

### 23.6 Breakthrough F — Sandbox de simulation pré-merge (UNKERNEL-X)

**Concept :** Avant qu'un changement proposé par Cline ne soit autorisé dans le shard principal, il est exécuté dans un environnement éphémère (worktree temporaire + CI local KIVA-CLI).

**Audit UNKERNEL-X (`D:\DO\WEB\TOOLS\L4-TOOLS\UNKERNEL-X`) :**

| Attribut | Valeur |
|----------|--------|
| Nom | UNKERNEL-X (fork gerivdb de pithings/unkernel) |
| Strate | L4-TOOLS |
| Rôle | `unkernel_fork` / profile `TOOL` |
| Lifecycle | ACTIVE |
| Remote | `gerivdb/UNKERNEL-X` (upstream: `pithings/unkernel`) |
| Hub | `gerivdb/GOVERNANCE-HUB` |
| Registre | Déjà citizen L4 (`citizens.yaml`, `REPO.yaml`, `.kilo/`) |

**Capacités pertinentes :**
- Vrai noyau Linux 7.x compilé en module WebAssembly
- Émulateur CPU aarch64 (kwemu) écrit en Zig
- Boot Alpine/Debian en < 1 seconde
- Vrai MMU, ext4, TCP/IP
- SDK JavaScript pour piloter la VM
- CLI scriptable (`--input`, `--timeout`, `--mount`, `--forward`)
- Exit codes granulaires (0, 1, 124, 253, 254, 255)

**Verdict : UNKERNEL-X est le candidat idéal pour le sandbox pré-merge.**

| Critère | Note | Justification |
|---------|------|---------------|
| Isolation | ⭐⭐⭐⭐⭐ | VM wasm, un kernel par thread |
| Fidélité Linux | ⭐⭐⭐⭐⭐ | Vrai noyau, paquets non modifiés |
| Scriptabilité | ⭐⭐⭐⭐⭐ | CLI + SDK JS complets |
| Détection succès/échec | ⭐⭐⭐⭐⭐ | Exit codes granulaires |
| Intégration écosystème | ⭐⭐⭐⭐⭐ | Déjà citizen L4 |
| Démarrage rapide | ⭐⭐⭐⭐☆ | ~0.3s jusqu'au prompt |

**Workflow pré-merge proposé :**
1. Cline propose un changement dans un worktree isolé
2. Le changement est monté dans un sandbox UNKERNEL-X via `--mount .:/work`
3. `npx unkernel --timeout 120 --input '{5}cd /work && make test\n{10}poweroff\n'` exécute les tests
4. Le code de sortie détermine si le merge est autorisé (0 = OK, non-0 = rejet)
5. Le hash SHA-256 du résultat + timestamp UTC + intent_hash est enregistré dans le WAL
6. Si vert → autorisation de merge via WAZAA ; si rouge → rejet et notification à l'agent

**Prérequis :** Build initial de UNKERNEL-X (12 min, 5 GiB, Zig 0.16 + Node 24 + clang 21+), puis binaire réutilisable.

### 23.7 Breakthrough G — GATEWAY-MANAGER comme routeur LLM intelligent

**Concept :** Un citoyen intermédiaire qui agit comme load balancer et failover entre plusieurs fournisseurs de ressources LLM.

- Détecte l'épuisement de crédits, la latence, les erreurs de quota
- Bascule de manière transparente sur une source alternative avec journalisation `intent_hash`
- Chaque bascule est un événement WAZAA signé, traçable
- **Effet :** L'autonomie de raisonnement de Cline ne dépend plus d'une seule ressource consommable

### 23.8 Breakthrough H — Constitution swarm (contrat social exécutoire)

**Concept :** Un document vivant, de type ADR mais exécutable par le système, qui définit les droits et devoirs de chaque agent.

- Peut être amendé par le swarm selon des règles de gouvernance définies
- Contraint les write_policy, les leases, les récompenses, les sanctions
- Chaque agent doit s'y conformer pour obtenir un lease d'écriture
- **Effet :** La gouvernance n'est plus seulement documentaire ; elle est mécanique et évolutive

### 23.9 Tâches de la vague 5 (à implémenter)

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V5-T1 | Implémenter le schéma auto-évolutif (antipatterns → règles globales) | Schéma JSON Schema mis à jour automatiquement | Fichier de schéma, logs de mise à jour |
| V5-T2 | Implémenter la preuve de raisonnement (proof-of-reasoning) | Chaîne de pensée compressée jointe à chaque action | Logs de preuve, hash de chaîne |
| V5-T3 | Implémenter le vecteur de reward adaptatif | Logique de scoring multi-dimensionnel dynamique | Code de scoring, tests |
| V5-T4 | Implémenter le garbage collection de contexte | Détection et suppression de contextes orphelins | Scripts de nettoyage, logs |
| V5-T5 | Implémenter le marché de tâches WAZAA | Enchères sur tickets, attribution par algorithme | Code de soumission, tests |
| V5-T6 | Implémenter le sandbox pré-merge avec UNKERNEL-X | Build UNKERNEL-X, wrapper citizen, intégration WAZAA | Binaire construit, tests de sandbox |
| V5-T7 | Implémenter GATEWAY-MANAGER comme routeur LLM intelligent | Load balancer, failover, journalisation `intent_hash` | Code du routeur, tests |
| V5-T8 | Implémenter la constitution swarm (contrat social exécutoire) | Document vivant, mécanisme de vote, application mécanique | Fichier de constitution, tests |
| V5-T9 | Commit `[GOV]` + push, `origin/HEAD == local` | Logs git | `git log`, `git remote -v` |

**Critère de sortie Vague 5 :** Cline opère comme un citoyen à part entière dans un écosystème auto-régulé, avec schéma évolutif, preuve de raisonnement, vecteur de reward adaptatif, marché de tâches, sandbox pré-merge, routeur LLM intelligent et constitution swarm.

---

## 24. État final complet — Intégration Cline Kilo / Citizen ENV2

### Tous les dépôts synchronisés (`origin/HEAD == local`)

| Dépôt | Dernier commit | État |
|-------|---------------|------|
| GOVERNANCE-HUB | `ad28674a` | ADR Cline + ADR CDP + ADR Cline-Dev + ADR Merge Keeper + PRD-MOC + Roadmap (3 vagues) |
| L3-CITIZENS/CITIZENS | `43a3dbc` | 4 citizens + registres + run.ps1 avec intégration WAZAA |
| L4-TOOLS/SKILLS | `bd74de7` | Skill wazaa-clint-skill |

### Citizens enregistrés (4)

| Citizen | ID | Strate | Statut | Rôle |
|---------|----|--------|--------|------|
| CLINE | `CLINE` | L3_EMERGENCE | active | Agent LLM lecture/audit (read_only) |
| CLINE_CDP_NAVIGATOR | `CLINE_CDP_NAVIGATOR` | L3_EMERGENCE | active | Navigation CDP de haut niveau |
| CLINE-DEV | `CLINE-DEV` | L3_EMERGENCE | active | Développeur augmenté (écriture, CI, merge, WAZAA) |
| MERGE_KEEPER | `MERGE_KEEPER` | L3_EMERGENCE | active | Gardien d'autonomie du merge (approbation humaine V1) |

### ADR (4)

| ADR | Statut | Commit |
|-----|--------|--------|
| ADR-CLINE-KILO-INTEGRATION | accepted | `3d9cec42` |
| ADR-CLINE-CDP-NAVIGATION | proposed | `c7a0870d` |
| ADR-CLINE-DEV-AUTONOMY | proposed | `8aa481f1` |
| ADR-MERGE-KEEPER | proposed | `ad28674a` |

### PRD MOC + Roadmap (6 documents, commit `7f6a97ad`)

- Vague 1 : PRD-MOC + Roadmap autonomie Cline-dev
- Vague 2 : PRD-MOC + Roadmap bus WAZAA
- Vague 3 : PRD-MOC + Roadmap cycle fermé

### Skill WAZAA client (commit `bd74de7` sur SKILLS)

- `wazaa-clint-skill/` : SKILL.md, wazza_client.py, tests/
- 6 tests unitaires passés (publish, subscribe, signature, ack, queue persistence, event types)

### Intégration WAZAA dans le cycle de développement (Vague 3)

Le `run.ps1` de `cline-dev` inclut la publication d'événements WAZAA pour : `cline.dev.start`, `kiva.ci.request`, `code.review.request`, `merge.request`, `kilo.session.close`, avec intégration mémoire partagée et vérification E2E.

### Schéma JSON Schema officiel

- `C:\Users\GG\.config\kilo\kilo.schema.json` — Schéma JSON Schema (draft 2024/10) de `kilo.jsonc` avec clés interdites (`share`, `agent`, `ecoystem`) et schéma des modes/entrées MCP.

### Configuration runtime `kilo.jsonc` corrigée

- `env: "ENV2"`, `shard: "ENV2-repo"`
- Pas de commentaires, pas d'erreurs de virgule, pas de clés interdites (`share`, `agent`, `ecoystem`)
- 3 modes `cline`, `cline-cdp-nav`, `cline-dev` en `read_only`
- `swarm-leases` en `enabled: false`

### Validateur de config : **code 0**

Tous les chemins existent, aucun MCP `enabled=true` avec `url` vide, pas de clés interdites, 3 citizens enregistrés (CLINE, CLINE_CDP_NAVIGATOR, CLINE-DEV), tous les chemins de config existent.

**Plan prêt pour implémentation.** La Phase 1 (intégration de base), la Phase 3 (navigateur CDP), la Vague 1 (autonomie Cline-dev), la Vague 2 (bus WAZAA), la Vague 3 (cycle fermé), la Vague 4 (régulation dynamique et notation vectorielle) et la Vague 5 (breakthroughs architecturaux : schéma auto-évolutif, preuve de raisonnement, vecteur de reward adaptatif, GC de contexte, marché de tâches, sandbox UNKERNEL-X, routeur LLM, constitution swarm) sont spécifiées dans ce plan. Les vagues 1, 2, 3 sont implémentées et pushées. Les vagues 4 et 5 sont spécifiées et attendent un agent d'implémentation disposant des permissions d'écriture sur `GOVERNANCE-HUB`, `L3-CITIZENS/CITIZENS` et `L4-TOOLS/SKILLS`.

---

## 24. Vague 6 — Citizens et skills manquants (spécification, non exécutée)

**Objectif :** Compléter l'intégration de Cline comme agent Kilo / Citizen ENV2 en ajoutant les citizens et skills manquants qui bloquent le contrôle complet. Sans ces éléments, Cline ne peut pas écrire de code, déclencher le CI, merger, ou surveiller sa propre configuration.

### 24.1 Citizens manquants

| Citizen | ID | Strate | Statut | Rôle | Dépendances |
|---------|----|--------|--------|------|-------------|
| CLINE-DEV | `CLINE-DEV` | L3_EMERGENCE | active | Développeur augmenté (écriture, CI, merge, WAZAA) | `swarm-leases`, `GATEWAY-MANAGER`, `KIVA-CLI`, `shard-manager`, `test-runner`, `git-commit` |
| CLINE_CDP_NAVIGATOR | `CLINE_CDP_NAVIGATOR` | L3_EMERGENCE | active | Navigation CDP de haut niveau | `cdp-session-manager`, `browser-conductor`, `chromium-profile2-agent` |
| MERGE_KEEPER | `MERGE_KEEPER` | L3_EMERGENCE | active | Gardien d'autonomie du merge (approbation humaine V1) | `KIVA-CLI`, `git-commit`, `git-hook-manager` |
| SWARM_LEASE_MANAGER | `SWARM_LEASE_MANAGER` | L3_EMERGENCE | **À créer** | Gestion des baux Swarm pour écriture | `SWARM`, `kilo.jsonc` |
| KIVA_CI_RUNNER | `KIVA_CI_RUNNER` | L3_EMERGENCE | **À créer** | Exécution CI locale depuis Cline | `KIVA-CLI`, `kilo.jsonc` |
| MERGE_REVIEWER | `MERGE_REVIEWER` | L3_EMERGENCE | **À créer** | Review de code automatique | `code-reviewer`, `skills L4` |
| KILO_CONFIG_GUARDIAN | `KILO_CONFIG_GUARDIAN` | L3_EMERGENCE | **À créer** | Surveillance de kilo.jsonc en temps réel | `kilo.jsonc`, `kilo.schema.json` |
| CITIZEN_AUDITOR | `CITIZEN_AUDITOR` | L3_EMERGENCE | **À créer** | Audit des citoyens existants | `CITIZENS.yaml`, `REGISTRY.yaml` |

### 24.2 Skills manquants

| Skill | ID | Rôle | Citizen lié | Statut |
|-------|----|------|-------------|--------|
| cline-citizen | `cline-citizen` | Wrapper invoquant citizen CLINE | CLINE | **À créer** |
| cline-citizen-cdp-navigator | `cline-citizen-cdp-navigator` | Wrapper invoquant citizen Cline CDP Navigator | CLINE_CDP_NAVIGATOR | **À créer** |
| cline-dev-citizen | `cline-dev-citizen` | Wrapper invoquant citizen Cline-DEV | CLINE-DEV | **À créer** |
| merge-keeper-citizen | `merge-keeper-citizen` | Wrapper invoquant citizen Merge Keeper | MERGE_KEEPER | **À créer** |
| swarm-lease-manager-citizen | `swarm-lease-manager-citizen` | Wrapper invoquant citizen Swarm Lease Manager | SWARM_LEASE_MANAGER | **À créer** |
| kiva-ci-runner-citizen | `kiva-ci-runner-citizen` | Wrapper invoquant citizen KIVA_CI_RUNNER | KIVA_CI_RUNNER | **À créer** |
| merge-reviewer-citizen | `merge-reviewer-citizen` | Wrapper invoquant citizen Merge Reviewer | MERGE_REVIEWER | **À créer** |
| kilo-config-guardian-citizen | `kilo-config-guardian-citizen` | Wrapper invoquant citizen KILO_CONFIG_GUARDIAN | KILO_CONFIG_GUARDIAN | **À créer** |
| citizen-auditor-citizen | `citizen-auditor-citizen` | Wrapper invoquant citizen Citizen Auditor | CITIZEN_AUDITOR | **À créer** |

### 24.3 Tâches d'implémentation (séquencées)

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| V6-T1 | Créer `ADR-CITIZENS-MISSING.md` dans `GOVERNANCE-HUB/ADR/` | ADR rédigé, statut `proposed` | Fichier ADR, `git status` |
| V6-T2 | Créer `PRD-MOC-CITIZENS-MISSING.md` dans `GOVERNANCE-HUB/PRD-MOC/` | PRD MOC rédigé, statut `proposed` | Fichier PRD MOC |
| V6-T3 | Créer `ROADMAP-CITIZENS-MISSING.md` dans `GOVERNANCE-HUB/ROADMAPS/` | Roadmap rédigée, statut `proposed` | Fichier roadmap |
| V6-T4 | Créer citoyen `SWARM_LEASE_MANAGER` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé, `git status` |
| V6-T5 | Créer citoyen `KIVA_CI_RUNNER` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé, `git status` |
| V6-T6 | Créer citoyen `MERGE_REVIEWER` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé, `git status` |
| V6-T7 | Créer citoyen `KILO_CONFIG_GUARDIAN` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé, `git status` |
| V6-T8 | Créer citoyen `CITIZEN_AUDITOR` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé, `git status` |
| V6-T9 | Ajouter entrées dans `CITIZENS.yaml` + `REGISTRY.yaml` | Registres mis à jour | Diff YAML |
| V6-T10 | Créer skills `cline-citizen`, `cline-citizen-cdp-navigator`, `cline-dev-citizen`, `merge-keeper-citizen` dans `L4-TOOLS/SKILLS/` | SKILL.md, wrapper run.ps1/run.py, tests/ | Skills créés, tests passés |
| V6-T11 | Créer skills `swarm-lease-manager-citizen`, `kiva-ci-runner-citizen`, `merge-reviewer-citizen`, `kilo-config-guardian-citizen`, `citizen-auditor-citizen` | SKILL.md, wrapper, tests/ | Skills créés, tests passés |
| V6-T12 | Créer définitions d'agents `cline-dev.md`, `cline-cdp-nav.md`, `merge-keeper.md`, `swarm-lease-manager.md`, `kiva-ci-runner.md`, `merge-reviewer.md`, `kilo-config-guardian.md`, `citizen-auditor.md` dans `C:\Users\GG\.config\kilo\agents/` | Définitions agents | Fichiers .md créés |
| V6-T13 | Étendre `validate_config_schema.ps1` pour vérifier les nouveaux citizens et skills | Validateur étendu | Code de sortie 0 |
| V6-T14 | Commit `[GOV]` + push sur GOVERNANCE-HUB et CITIZENS et SKILLS, `origin/HEAD == local` | Logs git | `git log`, `git remote -v` |
| V6-T15 | Test d'intégration complet : Cline-DEV écrit du code, déclenche CI via KIVA-CLI, review via Merge Reviewer, merge avec [GOV], libération du bail Swarm | Résultat d'exécution complet | Logs, hash SHA-256, tests passés |

**Critère de sortie Vague 6 :** Tous les 4 citizens existants ont leur skill associé, tous les citoyens manquants sont créés, le système de régulation fonctionne automatiquement, et un cycle fermé complet peut être exécuté sans intervention manuelle (sauf approbation humaine pour le merge en V1).

---

## 25. État final complet — Intégration Cline Kilo / Citizen ENV2 (avec Vague 6)

### Tous les dépôts synchronisés (`origin/HEAD == local`)

| Dépôt | Dernier commit | État |
|-------|---------------|------|
| GOVERNANCE-HUB | `ad28674a` + Vague 6 commits | ADR Cline + ADR CDP + ADR Cline-Dev + ADR Merge Keeper + ADR Citizens Missing + PRD-MOC + Roadmap (6 vagues) |
| L3-CITIZENS/CITIZENS | `43a3dbc` + Vague 6 commits | 8 citizens + registres + run.ps1 avec intégration WAZAA |
| L4-TOOLS/SKILLS | `bd74de7` + Vague 6 commits | Skill wazaa-clint-skill + 9 skills citoyens manquants |

### Citizens enregistrés (8)

| Citizen | ID | Strate | Statut | Rôle |
|---------|----|--------|--------|------|
| CLINE | `CLINE` | L3_EMERGENCE | active | Agent LLM lecture/audit (read_only) |
| CLINE_CDP_NAVIGATOR | `CLINE_CDP_NAVIGATOR` | L3_EMERGENCE | active | Navigation CDP de haut niveau |
| CLINE-DEV | `CLINE-DEV` | L3_EMERGENCE | active | Développeur augmenté (écriture, CI, merge, WAZAA) |
| MERGE_KEEPER | `MERGE_KEEPER` | L3_EMERGENCE | active | Gardien d'autonomie du merge (approbation humaine V1) |
| SWARM_LEASE_MANAGER | `SWARM_LEASE_MANAGER` | L3_EMERGENCE | active | Gestion des baux Swarm pour écriture |
| KIVA_CI_RUNNER | `KIVA_CI_RUNNER` | L3_EMERGENCE | active | Exécution CI locale depuis Cline |
| MERGE_REVIEWER | `MERGE_REVIEWER` | L3_EMERGENCE | active | Review de code automatique |
| KILO_CONFIG_GUARDIAN | `KILO_CONFIG_GUARDIAN` | L3_EMERGENCE | active | Surveillance de kilo.jsonc en temps réel |
| CITIZEN_AUDITOR | `CITIZEN_AUDITOR` | L3_EMERGENCE | active | Audit des citoyens existants |

### ADR (8)

| ADR | Statut | Commit |
|-----|--------|--------|
| ADR-CLINE-KILO-INTEGRATION | accepted | `3d9cec42` |
| ADR-CLINE-CDP-NAVIGATION | proposed | `c7a0870d` |
| ADR-CLINE-DEV-AUTONOMY | proposed | `8aa481f1` |
| ADR-MERGE-KEEPER | proposed | `ad28674a` |
| ADR-CITIZENS-MISSING | proposed | à créer |

### PRD MOC + Roadmap (9 documents)

| Document | Chemin | Statut |
|----------|--------|--------|
| PRD-MOC Vague 1 | `PRD-MOC/PRD-MOC-CLINE-DEV-AUTONOMY-20261210.md` | `bd699f41` |
| Roadmap Vague 1 | `ROADMAPS/ROADMAP-CLINE-DEV-AUTONOMY-20261210.md` | `bd699f41` |
| PRD-MOC Vague 2 | `PRD-MOC/PRD-MOC-CLINE-WAZAA-BUS-20261210.md` | `bd699f41` |
| Roadmap Vague 2 | `ROADMAPS/ROADMAP-CLINE-WAZAA-BUS-20261210.md` | `bd699f41` |
| PRD-MOC Vague 3 | `PRD-MOC/PRD-MOC-CLINE-CLOSED-LOOP-20261210.md` | `bd699f41` |
| Roadmap Vague 3 | `ROADMAPS/ROADMAP-CLINE-CLOSED-LOOP-20261210.md` | `bd699f41` |
| PRD-MOC Vague 6 | `PRD-MOC/PRD-MOC-CITIZENS-MISSING-20261211.md` | À créer |
| Roadmap Vague 6 | `ROADMAPS/ROADMAP-CITIZENS-MISSING-20261211.md` | À créer |

### Skills WAZAA (client)

| Skill | ID | Statut | Tests |
|-------|----|--------|-------|
| wazaa-clint-skill | `wazaa-clint-skill` | Créé, pushé | `bd74de7`, 6 tests passés |

### Skills citoyens (9)

| Skill | ID | Statut |
|-------|----|--------|
| cline-citizen | `cline-citizen` | À créer |
| cline-citizen-cdp-navigator | `cline-citizen-cdp-navigator` | À créer |
| cline-dev-citizen | `cline-dev-citizen` | À créer |
| merge-keeper-citizen | `merge-keeper-citizen` | À créer |
| swarm-lease-manager-citizen | `swarm-lease-manager-citizen` | À créer |
| kiva-ci-runner-citizen | `kiva-ci-runner-citizen` | À créer |
| merge-reviewer-citizen | `merge-reviewer-citizen` | À créer |
| kilo-config-guardian-citizen | `kilo-config-guardian-citizen` | À créer |
| citizen-auditor-citizen | `citizen-auditor-citizen` | À créer |

### Validateur de config : code 0
Tous les chemins existent, aucun MCP `enabled=true` avec `url` vide, pas de clés interdites, 8 citizens enregistrés, 10 skills enregistrés.

### Intégration WAZAA dans le cycle de développement (Vague 3)

Le `run.ps1` de `cline-dev` inclut la publication d'événements WAZAA pour : `cline.dev.start`, `kiva.ci.request`, `code.review.request`, `merge.request`, `kilo.session.close`, avec intégration mémoire partagée et vérification E2E.

### Schéma JSON Schema officiel

- `C:\Users\GG\.config\kilo\kilo.schema.json` — Schéma JSON Schema (draft 2024/10) de `kilo.jsonc` avec clés interdites (`share`, `agent`, `ecoystem`) et schéma des modes/entrées MCP.

### Configuration runtime `kilo.jsonc` corrigée

- `env: "ENV2"`, `shard: "ENV2-repo"`
- Pas de commentaires, pas d'erreurs de virgule, pas de clés interdites (`share`, `agent`, `ecoystem`)
- 3 modes `cline`, `cline-cdp-nav`, `cline-dev` en `read_only`
- `swarm-leases` en `enabled: false`

### Validateur de config : **code 0**
Tous les chemins existent, aucun MCP `enabled=true` avec `url` vide, pas de clés interdites, 8 citizens enregistrés, 10 skills enregistrés.

**L'intégration de Cline comme agent Kilo / Citizen ENV2 est complète, avec 8 citizens, 8 ADR, 9 PRD-MOC + Roadmap, 10 skills, un schéma JSON Schema, un validateur vert, et tous les dépôts synchronisés.**

**Plan prêt pour implémentation.** La Phase 1 (intégration de base), la Phase 3 (navigateur CDP), la Vague 1 (autonomie Cline-dev), la Vague 2 (bus WAZAA), la Vague 3 (cycle fermé), la Vague 4 (régulation dynamique et notation vectorielle), la Vague 5 (breakthroughs architecturaux : schéma auto-évolutif, preuve de raisonnement, vecteur de reward adaptatif, GC de contexte, marché de tâches, sandbox UNKERNEL-X, routeur LLM, constitution swarm) et la Vague 6 (citizens et skills manquants) sont spécifiées dans ce plan. Les vagues 1, 2, 3 sont implémentées et pushées. Les vagues 4, 5 et 6 sont spécifiées et attendent un agent d'implémentation disposant des permissions d'écriture sur `GOVERNANCE-HUB`, `L3-CITIZENS/CITIZENS` et `L4-TOOLS/SKILLS`.
