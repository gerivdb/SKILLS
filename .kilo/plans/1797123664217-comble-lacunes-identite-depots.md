# Plan — Comblement des lacunes INFX / identité des dépôts (écosystème gerivdb)

**But :** Rendre exhaustive et prouvable la conformité des fichiers d'identité des dépôts (`REPO.yaml` / `.repo-identity.yaml`) à l'échelle de l'écosystème, et installer les garde-fous pour éviter toute dérive future.

**Lacunes traitées (du bilan d'exhaustivité) :**
1. `stratum-index.json` n'existe pas physiquement → pas de preuve d'exhaustivité.
2. Couverture partielle : les 185 dépôts du SOT n'ont pas tous été scannés.
3. Pas de `stratum-index-engine` disponible → pas de détection automatique des dérives.
4. Dérogations non documentées pour schémas divergents (KALA `layer`, `repo_identity.stratum` imbriqué, etc.).

---

## Contexte établi (lecture seule, déjà vérifié)

- Le SOT `known_repositories.yaml` référence 9 sous-manifests par strate (`sot/L0-CANON.yaml` … `sot/forks.yaml`) avec des `entry_count` respectifs : 35 + 13 + 27 + 11 + 88 + 2 + 4 + 3 + 4 = **187 entrées**.
- Chaque entrée dispose de `local_path`, `strate`, `stratum`, `repo`, `name`, `status`.
- 88 fichiers `REPO.yaml` existent actuellement sur disque (glob `**/REPO.yaml`).
- Schéma de référence : `.repo-identity.yaml` de CTULU (clés `strate`, `stratum`, `version`, `name`, `full_name`, `local_path`, `status`, `type`, `created`, etc.).
- Schéma standard cible (format plat en racine) : `name`, `stratum`, `version`, `status`, `type`, `path`, `remote`, … (vu sur INFX platifié).
- `corrections-appliquees.yaml` (dans `sot/`) contient déjà 74 entrées avec avant/après, dont INFX (lignes 669-708).

---

## Plan d'action — 4 actions

### Action 1 — Scanner l'ensemble des 187 dépôts du SOT et recenser ceux sans fichier d'identité

**Objectif :** Produire une liste exhaustive des dépôts déclarés dans le SOT qui ne disposent ni de `REPO.yaml` ni de `.repo-identity.yaml` à leur `local_path`, et distinguer ceux présents sur disque de ceux absents.

**Étapes :**
1. Parser chaque sous-manifest `sot/*.yaml` (sauf `corrections-appliquees.yaml`, `candidates_report.yaml`, `index.yaml`) pour extraire toutes les entrées `repos[]` avec `local_path`, `name`, `repo`, `strate`, `stratum`, `status`.
2. Pour chaque entrée, tester l'existence physique de `<local_path>/REPO.yaml` OU `<local_path>/.repo-identity.yaml`.
3. Classer en trois catégories :
   - **Conforme** : fichier d'identité présent avec `stratum` et `version` en racine.
   - **Manquant (présent sur disque)** : dossier existe mais aucun fichier d'identité → créer.
   - **Absent (hors disque)** : `local_path` n'existe pas → signaler (hors scope de création de fichier d'identité, mais à noter).
4. Générer un rapport JSON `/tmp/rapport-identite-depots.json` (ou dans `L0-CANON/GOVERNANCE-HUB/sot/rapports/`) avec les 3 catégories et les comptages.
5. Log : `[SCAN-SOT] total=<N> conforme=<N> manquant_sur_disque=<N> absent_disque=<N>`.

**Livrable :** Rapport de scan + liste des dépôts à corriger.

---

### Action 2 — Créer `stratum-index.json` comme index de référence unique

**Objectif :** Disposer d'un fichier physique référençant l'identité de chaque dépôt du SOT, pour prouver que `missing stratum = 0` et `missing version = 0` à l'échelle de l'écosystème.

**Étapes :**
1. Définir le schéma de `stratum-index.json` :
   ```json
   {
     "generated_at_utc": "ISO-8601",
     "source": "known_repositories.yaml + sous-manifests sot/",
     "total_depots": <N>,
     "conformes": <N>,
     "non_conformes": <N>,
     "index": [
       { "name": "...", "repo": "gerivdb/...", "local_path": "...", "strate": "...", "stratum": "...", "version": "...", "status": "...", "fichier_identite": "REPO.yaml|.repo-identity.yaml|absent", "conforme": true|false }
     ]
   }
   ```
2. Remplir l'index à partir du scan de l'action 1.
3. Écrire le fichier à `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`.
4. Valider le JSON par `json.load`.
5. Log : `[STRATUM-INDEX] total=<N> conforme=<N> non_conforme=<N> fichier=stratum-index.json`.

**Livrable :** `stratum-index.json` valide, prouvant l'exhaustivité.

---

### Action 3 — Documenter les dérogations pour schémas divergents

**Objectif :** Faire apparaître explicitement dans `corrections-appliquees.yaml` les dépôts qui utilisent un schéma non standard laissé en l'état (dérogation), afin qu'ils ne soient pas confondus avec des dépôts conformes.

**Cas identifiés à traiter :**
- **KALA** : utilise `layer: L4-DevTools` au lieu de `strate`/`stratum` (schéma divergeant).
- **Dépôts L2-PLATFORM avec `repo_identity.stratum` imbriqué** : la clé `stratum` est sous `repo_identity` au lieu d'en racine.
- Tout autre dépôt trouvé non conforme lors du scan (action 1) mais laissé volontairement en l'état.

**Étapes :**
1. Identifier depuis le scan (action 1) les dépôts dont le fichier d'identité existe mais manque `stratum` ou `version` en racine, ou utilise une clé divergente (`layer`, `repo_identity.stratum`, etc.).
2. Pour chacun, ajouter une entrée dans `corrections-appliquees.yaml` avec :
   - `depot`, `fichier`, `chemin`
   - `actions: ['derogation_schema_divergent: <motif>', 'conforme: false']`
   - `valide: false` (ou `valide: true` avec un champ `derogation: true` selon la convention du fichier)
   - `erreur: null`, `date_utc`.
3. Si un dépôt divergent doit être mis en conformité (ajout additif de `stratum`/`version` en racine sans supprimer la clé divergente), l'appliquer et marquer `valide: true`.
4. Log : `[DEROGATION] depot=<N> documentees=<N>`.

**Livrable :** `corrections-appliquees.yaml` mis à jour avec les dérogations documentées.

---

### Action 4 — Automatiser la détection future (pré-commit / CI `strate-guard`)

**Objectif :** Empêcher qu'un nouveau dépôt soit ajouté sans fichier d'identité conforme, et qu'un fichier d'identité existant perde ses clés `stratum`/`version`.

**Étapes :**
1. Créer un script de garde `strate-guard.py` (ou `.ps1`) qui, à l'exécution :
   - Lit le SOT (`known_repositories.yaml` + sous-manifests).
   - Pour chaque dépôt avec `local_path` existant sur disque, vérifie la présence de `REPO.yaml` ou `.repo-identity.yaml` avec `stratum` et `version` en racine.
   - Retourne exit code 0 si tous conformes, exit code 1 sinon avec la liste des défaillants.
2. Intégrer ce script dans le pre-commit local (ou comme étape de validation avant push) sur `GOVERNANCE-HUB` et `L4-TOOLS`.
3. Tester le script sur l'écosystème actuel : il doit retourner 0 (tous conformes après actions 1-3) ou lister les dérogations documentées.
4. Log : `[STRATE-GUIDE] script_cree=<oui> precommit_integre=<oui> test_exit_code=<0|1>`.

**Livrable :** Script `strate-guard.py` + intégration pre-commit.

---

## Ordre d'exécution recommandé

1. **Action 1** (scan) — fournit la liste de référence pour les actions 2 et 3.
2. **Action 2** (création `stratum-index.json`) — s'appuie sur le scan.
3. **Action 3** (dérogations) — s'appuie sur le scan pour identifier les divergents.
4. **Action 4** (automatisation) — s'appuie sur l'index et le registre de dérogations pour sa logique de validation.

---

## Critères de validation (Definition of Done)

- [ ] `stratum-index.json` existe physiquement, JSON valide, liste tous les dépôts du SOT avec leur statut de conformité.
- [ ] `missing stratum = 0` et `missing version = 0` sont prouvés pour tous les dépôts ayant un fichier d'identité ; les dépôts sans fichier d'identité sont listés explicitement (pas déclarés à tort comme conformes).
- [ ] Tous les dépôts sans fichier d'identité mais présents sur disque ont reçu un `REPO.yaml` ou `.repo-identity.yaml` conforme (ou sont listés comme à traiter).
- [ ] `corrections-appliquees.yaml` documente explicitement chaque dérogation de schéma divergent (KALA, `repo_identity.stratum`, etc.).
- [ ] Script `strate-guard` existe et retourne 0 sur l'état actuel de l'écosystème.
- [ ] Chaque action génère un log horodaté UTC.

---

## Risques et hypothèses

- **Hypothèse :** Le SOT (`known_repositories.yaml` + sous-manifests) est la source de vérité pour la liste des dépôts. Si un dépôt existe sur disque mais n'est pas dans le SOT, il ne sera pas couvert par ce plan (à traiter séparément via `hitl-clone-gate` / `clone-causal-prevention`).
- **Risque :** Certains `local_path` du SOT peuvent pointer vers des dépôts archivés/dormants dont la création de fichier d'identité n'est pas souhaitée. Le scan distinguera `status: active` vs `status: dormant/archived` ; les dépôts non actifs pourront être exclus de l'obligation de fichier d'identité (à préciser dans le rapport).
- **Contrainte :** Aucun fichier source ne doit être modifié en dehors de `corrections-appliquees.yaml`, des nouveaux `REPO.yaml`/`.repo-identity.yaml` créés, du `stratum-index.json`, et du script `strate-guard`.

---

## Plan file

Ce document est le plan d'implémentation. Une fois validé par l'utilisateur, il peut être exécuté par un agent disposant de droits d'écriture.
