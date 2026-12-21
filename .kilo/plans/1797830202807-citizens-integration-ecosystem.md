# Plan d'intégration écosystème gerivdb — Citizens + mécanismes de déclenchement mono-prompt

**Fichier du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797830202807-citizens-integration-ecosystem.md`
**Date** : 2026-12-21
**Auteur** : Kilo (Architect)
**Statut** : Phase 1 terminée (implémentée, vérifiée) ; Phase 2 à planifier (décomposition atomique)

---

## Pré-conditions obligatoires (à vérifier avant toute action Phase 2)

Ces vérifications doivent être effectuées et confirmées avant de commencer la moindre tâche Phase 2.

| # | Vérification | Commande | Résultat attendu |
|---|-------------|----------|------------------|
| PC-1 | Agent budget (RAM) | `Get-CimInstance Win32_OperatingSystem` | RAM libre > 4 Go |
| PC-2 | Python disponible | `python --version` | Python 3.x répond |
| PC-3 | Phase 1 : LOOPX registry | `Test-Path "D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\registry.yaml"` | True |
| PC-4 | Phase 1 : PRIMUS citizen_base | `Test-Path "D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS\primitives\core\citizen_base.py"` | True |
| PC-5 | Phase 1 : NEXUS unified-registry | `Test-Path "D:\DO\WEB\TOOLS\L0-CANON\NEXUS\registry\unified-registry.yaml"` | True (fichier nommé `unified-registry.yaml`, PAS `unified-design.yaml`) |
| PC-6 | Phase 1 : VEX citizens | `Test-Path "D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml"` | True |
| PC-7 | Phase 1 : gate SKILLS (metacohherence) | `Test-Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\gate_metacohherence.py"` | True |
| PC-8 | Phase 1 : gate SKILLS (unified-design coherence) | `Test-Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\gate-unified-design-coherence.py"` | True |
| PC-9 | Phase 1 : doublon supprimé | `Test-Path "D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design"` | False |
| PC-10 | DAX database existe | `Test-Path "D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"` | True |
| PC-11 | Git status CITIZENS | `git -C "D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS" status --short` | Working tree propre |
| PC-12 | Git status SKILLS | `git -C "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" status --short` | Working tree propre |
| PC-13 | Git status NEXUS | `git -C "D:\DO\WEB\TOOLS\L0-CANON\NEXUS" status --short` | Working tree propre |

**Si l'une de ces vérifications échoue → STOP, ne pas continuer vers Phase 2.**

---

## Contexte

### Phase 1 — Intégration des 8 citizens (TERMINÉE, implémentée, vérifiée)

Les 8 citizens créés dans CITIZENS sont intégrés dans l'écosystème :
- LOOPX `registry.yaml` déclare les 8 citizens comme nœuds de boucle
- PRIMUS `citizen_base.py` module partagé (utc_now, sha256_file, validate_vex, write_proof_dax, record_wal_entry)
- 8 citizens refactorisés : import citizen_base, preuve DAX, WAL, preflight ARGUS
- CTULU `bridge-registry.yaml` + `repo-integration-status.yaml` (+8 entrées citoyens)
- NEXUS `registry/unified-registry.yaml` + 5 bridges (ctulu, skills, citizens, primus, argus)
- Preflight ARGUS branché sur chaque citizen (gate avant exécution)
- Doublon `L2-PLATFORM/unified-design` supprimé (sauvegarde dans L5-ARCHIVE)
- 19 atomes M3 migrés vers LLM-REPO/unified-design/atoms/
- meta-design.yaml mis à jour (sources vers LLM-REPO local)
- VEX/vex.yaml section citizens (14 citoyens)
- gate_metacohherence.py déplacé dans SKILLS (chemins LLM-REPO)
- gate-unified-design-coherence.py créé dans SKILLS

### Phase 2 — Mécanismes de déclenchement « mono-prompt » (À IMPLÉMENTER)

La réflexion sur le déclenchement mono-prompt a identifié 6 lacunes structurelles : les registres, schémas et ponts existent, mais il manque **la couche de traduction entre intention brute et exécution**, ainsi que **les garde-fous de périmètre et de contrôle**. La Phase 2 comble ces 6 lacunes.

---

## Objectif

Implémenter 6 mécanismes permettant de passer d'une intention brute (prompt) à une exécution vérifiée sur l'écosystème gerivdb, tout en respectant tous les invariants :
- **GPU_INVIOLABLE** : CPU-only uniquement
- **Zéro écriture L0-CANON/NEXUS** (sauf registres NEXUS autorisés comme SOT)
- **GO HITL requis** : `--hitl-go` pour toutes les injections
- **ROOTX < 50 ms**, **DAG-3 fail-closed**
- **Shell-Only No Interactive** : pas de `pwsh -Command`, `pwsh -File`, `Read-Host` — utiliser `cmd /c` wrapper pour PowerShell
- **Win32 Hidden Window** : `CREATE_NO_WINDOW` pour tout sous-processus
- **DOM Empiricism** : pas de supposition DOM sans preuve CDP
- **Explicit Path Compliance** : tous les chemins sont absolus et explicites, pas de substitution par défaut
- **Explicit Path Preflight** : vérifier le chemin avant exécution
- **No Silent Import Masking** : fail hard sur tout import manquant, pas de try/except silencieux
- **Filesystem Proof Over CLI Negative** : la sortie CLI n'est jamais une preuve négative ; vérifier par chemin filesystem

---

## Phase 2 — Les 6 mécanismes manquants (décomposition atomique)

Chaque étape est décomposée en **3 sous-étapes atomiques** : **1 fichier = 1 outil = 1 résultat vérifiable**. Aucune opération ne combine plusieurs fichiers ou plusieurs outils.

Après chaque sous-étape : committer et pousser individuellement avant de passer à la suivante.

Tous les nouveaux scripts Python doivent importer depuis `PRIMUS/primitives/core/citizen_base.py` (consistance Phase 1) via `sys.path.insert(0, r"D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS")`.

---

### Étape 7 — Intent Decomposer / Parser déclaratif

**Cible** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer/`

**7-A — Créer le répertoire `intent-decomposer/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer"` → True
- Preuve : timestamp UTC (pas de hash pour un répertoire)

**7-B — Créer `intent-schema.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer\intent-schema.yaml`
- Contenu : Schéma canonique du contrat d'intention (objectif, périmètre, entrées, lacunes autorisées, critère d'arrêt)
- Vérification : YAML parseable, champs obligatoires présents
- Preuve : hash SHA-256 du fichier + timestamp UTC

**7-C — Créer `intent-parser.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer\intent-parser.py`
- Contenu : Prend un prompt brut, produit un contrat d'entrée/sortie structuré (explicite / implicite / prérequis de preuve, critères d'arrêt). Rôle : séparer ce qui est explicitement demandé de ce qui est implicite, sans inventer d'IDs ni de chemins. Ne doit pas combler les trous par estimation.
- Vérification : `py_compile` sur le fichier → OK ; test d'exécution sur un prompt d'exemple avec sortie JSON valide
- Preuve : hash SHA-256 du fichier + timestamp UTC + sortie JSON du test
- Commit + push vers SKILLS

---

### Étape 8 — Env Router / Contrats de handover

**Cible** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router/`

**8-A — Créer le répertoire `env-router/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router"` → True
- Preuve : timestamp UTC

**8-B — Créer `env-capabilities.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router\env-capabilities.yaml`
- Contenu : Déclaration des capacités par ENV (shell local, lecture disque, écriture registre, modification notes)
- Vérification : YAML parseable, ENV2/ENV3/ENV6 déclarés avec capacités
- Preuve : hash SHA-256 du fichier + timestamp UTC

**8-C — Créer `env-router.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router\env-router.py`
- Contenu : Donné un manifest d'intention, retourne la cible admissible (ENV2 exécution, ENV3 planification, ENV6 playground) et bloque les actions hors périmètre. Rôle : refuser toute action non supportée par la cible courante.
- Vérification : `py_compile` → OK ; test de routage vers ENV2 (ok) et ENV3 (refus d'exécution locale)
- Preuve : hash SHA-256 du fichier + timestamp UTC + résultat des tests de routage
- Commit + push vers SKILLS

---

### Étape 9 — Contract Validator (schéma agnostique)

**Cible** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator/`

**9-A — Créer le répertoire `contract-validator/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator"` → True
- Preuve : timestamp UTC

**9-B — Créer `contract-schema.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator\contract-schema.yaml`
- Contenu : Schéma de contrat unifié réutilisable par tous les registres (CTULU, NEXUS, LOOPX, VEX, intent)
- Vérification : YAML parseable, champs de schéma définis
- Preuve : hash SHA-256 du fichier + timestamp UTC

**9-C — Créer `contract-validator.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator\contract-validator.py`
- Contenu : Vérifie schéma + empreinte (hash SHA-256) + horodatage UTC avant écriture, marque les champs périmés, détecte les champs manquants avant sérialisation. Rôle : validateur de contrat agnostique qui empêche l'inférence silencieuse sur des champs absents.
- Vérification : `py_compile` → OK ; test de validation sur un contrat valide (accepté) et un contrat invalide (champ manchant → rejet)
- Preuve : hash SHA-256 du fichier + timestamp UTC + résultat des deux tests
- Commit + push vers SKILLS

---

### Étape 10 — Blockage Reporter (rapport de manques + alternative)

**Cible** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\blockage-reporter/`

**10-A — Créer le répertoire `blockage-reporter/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\blockage-reporter"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\blockage-reporter"` → True
- Preuve : timestamp UTC

**10-B — Créer `blockage-schema.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\blockage-reporter\blockage-schema.yaml`
- Contenu : Schéma du rapport de blocage (inventaire des prérequis manquants, alternative directe, statut « déduit vs vérifié »)
- Vérification : YAML parseable, champs du schéma définis
- Preuve : hash SHA-256 du fichier + timestamp UTC

**10-C — Créer `blockage-report.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\blockage-reporter\blockage-report.py`
- Contenu : Génère un rapport de blocage structuré : inventaire des prérequis manquants, alternative directe, statut « déduit vs vérifié ». Rôle : empêche le modèle de combler les trous par estimation. Fournit un critère d'arrêt non négociable (pas de « fait » sans trace ou livrable relu).
- Vérification : `py_compile` → OK ; génération d'un rapport de blocage sur un scénario incomplet
- Preuve : hash SHA-256 du fichier + timestamp UTC + rapport généré
- Commit + push vers SKILLS

---

### Étape 11 — Diff Reconcile (diff proposé + validation explicite)

**Cible** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\diff-reconcile/`

**11-A — Créer le répertoire `diff-reconcile/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\diff-reconcile"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\diff-reconcile"` → True
- Preuve : timestamp UTC

**11-B — Créer `reconcile-protocol.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\diff-reconcile\reconcile-protocol.yaml`
- Contenu : Politique lecture/écriture à la demande, archivage des anciennes versions
- Vérification : YAML parseable, politique définie
- Preuve : hash SHA-256 du fichier + timestamp UTC

**11-C — Créer `diff-propose.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\diff-reconcile\diff-propose.py`
- Contenu : Génère un diff proposé (sans écriture sur le fichier cible) soumis à validation explicite avant commit. Rôle : politique stricte de lecture/écriture à la demande, pas de réconciliation automatique sans confirmation.
- Vérification : `py_compile` → OK ; génération d'un diff sur un fichier existant sans modification réelle du fichier cible
- Preuve : hash SHA-256 du fichier + timestamp UTC + diff généré
- Commit + push vers SKILLS

---

### Étape 12 — Checkpoint LOOPX (reprise après interruption)

**Cible** : `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\checkpoint/`

**12-A — Créer le répertoire `checkpoint/`**
- Action : `New-Item -ItemType Directory -Force -Path "D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\checkpoint"`
- Vérification : `Test-Path -LiteralPath "D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\checkpoint"` → True
- Preuve : timestamp UTC

**12-B — Créer `checkpoint-schema.yaml`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\checkpoint\checkpoint-schema.yaml`
- Contenu : Schéma du checkpoint LOOPX (état figé, étape courante, prérequis restants, hash de reprise)
- Vérification : YAML parseable, champs du schéma définis
- Preuve : hash SHA-256 du fichier + timestamp UTC

**12-C — Créer `checkpoint-format.py`**
- Action : `write` sur `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX\checkpoint\checkpoint-format.py`
- Contenu : Format de checkpoint minimal (état figé, étape courante, prérequis restants, hash de reprise) réinjectable dans un tour suivant. Rôle : permet d'interrompre proprement une tâche longue en cas d'obstacle et de reprendre sans perte d'état.
- Vérification : `py_compile` → OK ; création d'un checkpoint et réinjection dans LOOPX
- Preuve : hash SHA-256 du fichier + timestamp UTC + checkpoint créé et réinjecté
- Commit + push vers CITIZENS

---

## Matrice de validation (Definition of Done)

| Étape | Sous-étape | Critère de validation | Preuve requise |
|-------|-----------|----------------------|----------------|
| 7-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 7-B | `intent-schema.yaml` | YAML parseable, champs obligatoires | hash SHA-256 + timestamp |
| 7-C | `intent-parser.py` | `py_compile` OK + test JSON valide | hash SHA-256 + timestamp + sortie JSON |
| 8-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 8-B | `env-capabilities.yaml` | YAML parseable, ENV2/ENV3/ENV6 | hash SHA-256 + timestamp |
| 8-C | `env-router.py` | `py_compile` OK + test routage ENV2/ENV3 | hash SHA-256 + timestamp + tests |
| 9-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 9-B | `contract-schema.yaml` | YAML parseable, champs schéma | hash SHA-256 + timestamp |
| 9-C | `contract-validator.py` | `py_compile` OK + test valide/invalide | hash SHA-256 + timestamp + tests |
| 10-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 10-B | `blockage-schema.yaml` | YAML parseable, champs schéma | hash SHA-256 + timestamp |
| 10-C | `blockage-report.py` | `py_compile` OK + rapport généré | hash SHA-256 + timestamp + rapport |
| 11-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 11-B | `reconcile-protocol.yaml` | YAML parseable, politique | hash SHA-256 + timestamp |
| 11-C | `diff-propose.py` | `py_compile` OK + diff sans écriture | hash SHA-256 + timestamp + diff |
| 12-A | Créer répertoire | `Test-Path` → True | timestamp UTC |
| 12-B | `checkpoint-schema.yaml` | YAML parseable, champs schéma | hash SHA-256 + timestamp |
| 12-C | `checkpoint-format.py` | `py_compile` OK + checkpoint réinjecté | hash SHA-256 + timestamp + checkpoint |

---

## Invariants à respecter (non négociables)

| Invariant | Description |
|-----------|-------------|
| GPU_INVIOLABLE | Tout le stack CPU-only, Quadro 2000 Fermi inutilisable |
| REA invariant | Zéro écriture dans L0-CANON ni NEXUS (sauf registres NEXUS autorisés comme SOT) |
| GO HITL | `--hitl-go` pour toutes les injections |
| ROOTX < 50 ms | Vérification via ARGUS runner |
| DAG-3 fail-closed | DAG-3 refuse en cas de doute |
| Shell-Only No Interactive | Pas de `pwsh -Command`, `pwsh -File`, `Read-Host`. Utiliser `cmd /c` wrapper pour PowerShell |
| Win32 Hidden Window | `CREATE_NO_WINDOW` pour tout sous-processus |
| DOM Empiricism | Pas de supposition DOM sans preuve CDP |
| Explicit Path Compliance | Tous les chemins sont absolus et explicites, pas de substitution par défaut |
| Explicit Path Preflight | Vérifier le chemin avant exécution |
| No Silent Import Masking | Fail hard sur tout import manquant, pas de try/except silencieux |
| Filesystem Proof Over CLI Negative | La sortie CLI n'est jamais une preuve négative ; vérifier par chemin filesystem |

---

## Risques et mitigations

| Risque | Gravité | Mitigation |
|--------|---------|------------|
| Intent parser invente des chemins/IDs | Élevée | Schéma strict `intent-schema.yaml`, pas d'invention d'IDs |
| Env router autorise exécution ENV3 | Élevée | Contrats de handover explicites, refus par défaut |
| Contract validator trop permissif | Moyenne | Schéma unifié, rejection par défaut sur champ manquant |
| Diff propose écrit accidentellement | Moyenne | Mode lecture seule par défaut, pas de write sur cible |
| Checkpoint corrompu | Faible | Hash SHA-256 de reprise, validation avant réinjection |
| RAM insuffisante (old hardware) | Moyenne | Agent Budget Check avant chaque étape, max 3 sessions simultanées |
| Non-respect Shell-Only | Élevée | Utiliser `cmd /c` wrapper, jamais `pwsh -Command` direct |
| Oubli commit après sous-étape | Moyenne | Vérifier `git status --short` avant chaque nouvelle sous-étape |

---

## Plan de rollback

En cas de problème à l'étape N :
1. `git checkout HEAD~1` sur le repo concerné
2. Supprimer les fichiers créés à l'étape N
3. Reprendre à l'étape N-1

---

## Ordre d'exécution recommandé

Étape 7 → Étape 8 → Étape 9 → Étape 10 → Étape 11 → Étape 12

Dans chaque étape, exécuter les sous-étapes dans l'ordre : -A (répertoire) → -B (schema) → -C (script Python).

Chaque sous-étape doit être committée et poussée individuellement avant de passer à la suivante.

L'Étape 7 (Intent Decomposer) est la fondation : sans elle, tout reste décomposition manuelle. L'Étape 8 (Env Router) pose les garde-fous de périmètre. L'Étape 9 (Contract Validator) assure l'intégrité des schémas. L'Étape 10 (Blockage Reporter) apporte la transparence sur les manques. L'Étape 11 (Diff Reconcile) sécurise les écritures. L'Étape 12 (Checkpoint) permet la reprise après interruption.

---

## Preuve matérielle requise pour chaque sous-étape

Chaque sous-étape doit produire :
1. **Hash SHA-256** du fichier créé/modifié (timestamp UTC pour les répertoires)
2. **Horodatage UTC** ISO-8601
3. **Résultat de la vérification** (Test-Path, py_compile, test d'exécution)
4. **Entrée dans le journal de session** (EVIDENCE.md ou équivalent)
5. **Commit et push** vers le repo concerné (SKILLS pour étapes 7-11, CITIZENS pour étape 12)

---