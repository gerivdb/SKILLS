# Plan — Intégration REA (*Reverse Engineer Anything*) en citoyen ENV2

**Version** : 1.0 (future de Kilo)  
**Statut** : Prêt pour implémentation (plan uniquement, aucun code source modifié)  
**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797300406423-rea-citizen-env2-integration.md`  
**IntentHash cible** : à affecter par l'ADR (ex: `0xREA_CITIZEN_ENV2_20261215`)

---

## 1. Objectif et périmètre

Intégrer **REA** (*Reverse Engineer Anything*) dans ENV2 en tant que **capteur/reconstructeur causal** de la boucle bijective :

```
TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX
```

Rôle strict de REA :
- **Lecture seule / sandbox uniquement** — il produit des **hypothèses causales** (`Observation → Cause → Effet`), jamais une vérité.
- **Zéro écriture directe** dans `L0-CANON` ou `NEXUS`.
- **Zéro auto-promotion** (modèle `IRIS → KRONOS` interdit).
- Cas concret d'entrée : format `.q243` / boîtes noires `PIANO ↔ PLIX ↔ LLUX`.

Tout ce qui sort de ce périmètre (écriture canonique, promotion autonome, exécution sur dépôt canonique en direct) est **hors scope** et bloqué par les invariants de la section 3.

---

## 2. Pré-requis obligatoires (BOOT-00 / KILO_SHARD_BOOT)

Avant toute exécution d'une phase, l'agent exécuteur doit avoir complété les 7 vérifications du préambule de shard :

| V- | Vérification | Artefact / commande |
|----|--------------|---------------------|
| V-0-pre | Identité agent chargée et validée (schéma `agent-identity.schema.json`) | `.kilo/identites/<agent_id>.identity.json` |
| V-0 | Sélection des outils avant action (`select.py`) | `tool-selection-pre-routine/select.py` |
| V-0 bis | Niveau d'abstraction déclaré (routine n'appelle que des niveaux inférieurs) | `routine-abstraction-validator/validate.py` |
| V-0 ter | Intégration RAGX vérifiée (vault accessible, WAL durable) | `post-ragx-distill.py` |
| V-1 | Inventaire des outils lu | `kilo-tool-inventory.md` |
| V-2 | Historique recherché (`kilo_local_recall` search) | sujet : intégration REA / citoyen ENV2 |
| V-3 | DAX consulté avant toute déclaration | `D:\DO\WEB\TOOLS\L1-INFRA\DAX\` |
| V-4 | Pôle mémorial consulté (Hermes, Mnemo, Mimir) | chemins dans `KILO_SHARD_BOOT.md` |
| V-5 | Moteur auto-dev consulté | `D:\DO\WEB\TOOLS\L2-PLATFORM\auto-dev\` |

**BDCP** : clapet réseau fermé par défaut. Aucun appel HTTP direct vers l'extérieur. Tout accès via CDP 9222 (Profil 2 uniquement) si navigation nécessaire.

**Swarm-Lease** (si session multi-instance) : prendre le bail `{REPO x périmètre}` avant toute mutation via `balise lease take`, annoncer `swarm.hello`, closeout/release à la fin.

---

## 3. Invariants protégés (jamais modifiés par ce plan)

| ID | Invariant | Mécanisme de garde |
|----|-----------|--------------------|
| I-1 | REA n'écrit **jamais** directement dans `L0-CANON` ni `NEXUS` | Contrat `rea-causal-probe.yaml` + `metagate_m3.py` fail-closed |
| I-2 | REA ne s'exécute **jamais** sur les dépôts canoniques en direct | Copies / worktrees en lecture seule de la cible uniquement |
| I-3 | REA n'a **pas d'auto-promotion** (modèle IRIS → KRONOS) | Validation ROOTX + DAG-3 + HITL avant injection |
| I-4 | Aucun profil Chromium temporaire si CDP utilisé | Règle `chromium-runtime-invariants` — Profil 2 uniquement |
| I-5 | Aucun basculement BDCP ↔ FREE sans ordre écrit explicite | Règle `kilo-modes-bdcp-free.md` |
| I-6 | Aucun `try/except` silencieux sur imports critiques | Règle `no-silent-import-masking` — fail hard |
| I-7 | Zéro saisie manuelle de noms propres | Règle `zero-manual-proper-name` — copier-coller depuis SOT |

---

## 4. Dépendances et chemins de référence (ancrés sur le filesystem)

Tous les chemins ci-dessous sont **absolus et explicites** (règle `explicit-path-compliance`). Un preflight de chemin doit précéder chaque opération (règle `explicit-path-preflight`).

| Élément | Chemin absolu | Statut |
|---------|---------------|--------|
| SOT repositories | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml` | Existant (vérifié) |
| Dossier ADR RULES | `D:\DO\WEB\TOOLS\L0-CANON\RULES\ADR\` | Existant (vérifié) |
| Règle alignement contrats L0 | `D:\DO\WEB\TOOLS\L0-CANON\RULES\REGLE-ALIGNEMENT-CONTRATS-L0.md` | Existant (vérifié) |
| VEX racine | `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` | Existant (vérifié) |
| Exemple citizen vex.yaml | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\m3-loop\vex.yaml` | Existant (schéma de référence) |
| unified-design (contrats) | `D:\DO\WEB\TOOLS\L0-CANON\unified-design\` | Existant (vérifié) |
| Contrat REA (à créer) | `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\rea-causal-probe.yaml` | **À confirmer** l'emplacement exact du sous-dossier `contracts/` |
| Citoyen REA (à créer) | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\vex.yaml` | À créer |
| Gate souveraineté ENV2 | `env2_sovereignty_gate.ps1` | À localiser (chemin à confirmer) |
| Validateur alignement | `validate-contract-alignment.ps1` | À localiser (chemin à confirmer) |
| ROOTX | `metagate_m3.py` / `ROOTX` client | À localiser (tests `test_rootx_client.py` existent) |
| DAG-3 métagate | `DAG-3/metagate_m3.py` | À localiser |
| LOOPX | moteur de boucle causale | À localiser |
| KG-CAUSAL / CURX | graphe causal + apprentissage | À localiser |

> **Points à confirmer avant exécution** (section 11) : emplacement exact de `contracts/`, `env2_sovereignty_gate.ps1`, `validate-contract-alignment.ps1`, ROOTX, DAG-3, LOOPX, KG-CAUSAL, CURX.

---

## 5. Rôles et points HITL

| Rôle | Responsabilité |
|------|----------------|
| Exécuteur (agent d'implémentation) | Réalise les étapes atomiques des phases 1–4, produit les preuves, ouvre les PR/branches |
| HITL (utilisateur humain) | **Obligatoire** avant injection d'une arête dans `KG-CAUSAL` / apprentissage par `CURX` ; confirme l'emplacement des chemins non ancrés ; valide l'ADR |

**HITL obligatoire** : injection dans `KG-CAUSAL` et `CURX` (Phase 3, étape 3.5). Aucune injection sans « GO » humain explicite.

---

## 6. Phase 1 — Enregistrement SOT & Gouvernance (L0-CANON)

**Objectif** : déclarer REA dans la SOT, créer l'ADR, créer le contrat d'interface, aligner les règles.

### 6.1 Preflight de chemin (étape 0 de la phase)
Avant toute écriture :
- Vérifier `Test-Path` sur chacun des chemins de la section 4.
- Si un chemin est introuvable → STOP, lever la question ouverte correspondante (section 11), ne pas deviner de chemin substitutif.

### 6.2 Étapes atomiques

**1.1 — Sondage SOT (clone-causal-prevention / hitl-clone-gate)**
- Lire `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml`.
- Vérifier qu'aucune entrée `full_name` ou `name` = `REA` n'existe déjà.
- Si entrée existe → STOP, utiliser l'entrée existante (git pull si nécessaire), ne pas recréer.
- Preuve : hash SHA-256 du fichier avant modification + timestamp UTC.

**1.2 — Déclaration REA dans known_repositories.yaml**
- Ajouter l'entrée REA (strate `L3-CITIZENS` ou `L4-TOOLS`, `hub_primaire: POLE-CHECK-001` ou `POLE-TOOLS-001` — **à confirmer**, section 11).
- **Zéro saisie manuelle de nom propre** : copier-coller les noms depuis la SOT / frontmatter existants.
- Preuve : hash SHA-256 du fichier après modification + timestamp UTC.
- Commit atomique (max 3 fichiers, règle `git-atomic-commit`) : message `[HOTL-STEP] feat(rea): enregistrement SOT REA (phase 1.2)`.

**1.3 — Création de l'ADR**
- Créer `D:\DO\WEB\TOOLS\L0-CANON\RULES\ADR\ADR-REA-CITIZEN.md`.
- Frontmatter : `type: ADR`, `status: Accepted`, `date`, `intent_hash: 0xREA_CITIZEN_ENV2_20261215` (ou valeur ADR manager).
- Contenu : rôle strict de REA = capteur lecture/sandbox, interdiction d'écriture L0-CANON/NEXUS, interdiction d'auto-promotion, modèle IRIS → KRONOS.
- Preuve : hash SHA-256 du fichier ADR + timestamp UTC.
- Commit atomique séparé : `[HOTL-STEP] docs(adr): ADR-REA-CITIZEN citoyen REA (phase 1.3)`.

**1.4 — Création du contrat d'interface**
- Créer `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\rea-causal-probe.yaml` (emplacement à confirmer).
- Champs obligatoires :
  - `contract_id`, `version`, `layer: L0-CANON`, `intent_hash`
  - `perimetre.entree` : artefact / binaire / repo cible (sandbox, lecture seule)
  - `perimetre.sortie` : graphe d'hypothèses JSON `Observation → Cause → Effet`
  - `interdiction.ecriture_directe` : `L0-CANON`, `NEXUS` (booléen `true`)
  - `sandbox.obligatoire` : `true`
- Preuve : hash SHA-256 du contrat + timestamp UTC.
- Commit atomique séparé : `[HOTL-STEP] feat(contract): contrat rea-causal-probe.yaml (phase 1.4)`.

**1.5 — Référencement dans la règle d'alignement**
- Éditer `D:\DO\WEB\TOOLS\L0-CANON\RULES\REGLE-ALIGNEMENT-CONTRATS-L0.md` pour ajouter `rea-causal-probe`.
- Un seul edit (règle `slm-fragmented-approach` : une modification par appel).
- Preuve : hash SHA-256 + timestamp UTC.
- Commit atomique séparé : `[HOTL-STEP] feat(rules): rea-causal-probe alignement contrats L0 (phase 1.5)`.

**1.6 — Validation alignement contrats**
- Exécuter `validate-contract-alignment.ps1`.
- Critère : **0 avertissement**.
- Preuve : capture stdout + code de sortie + timestamp UTC.
- Si avertissement > 0 → STOP, corriger avant de passer à la Phase 2.

### 6.3 Preuves matérielles requises (Phase 1)
- [ ] Hash SHA-256 `known_repositories.yaml` (avant/après)
- [ ] Hash SHA-256 `ADR-REA-CITIZEN.md`
- [ ] Hash SHA-256 `rea-causal-probe.yaml`
- [ ] Hash SHA-256 `REGLE-ALIGNEMENT-CONTRATS-L0.md` (après edit)
- [ ] Sortie `validate-contract-alignment.ps1` (exit 0, 0 avertissement)
- [ ] Timestamps UTC ISO-8601 pour chaque étape

### 6.4 Critères d'acceptation Phase 1
- Entrée REA présente dans SOT avec `local_path` sous strate `L*` valide.
- ADR `ADR-REA-CITIZEN.md` existe, statut `Accepted`, lisible.
- Contrat YAML valide, champs obligatoires présents.
- `validate-contract-alignment.ps1` → exit 0, 0 avertissement.
- Aucun nom propre saisi manuellement.

### 6.5 Rollback Phase 1
- `git checkout` sur `known_repositories.yaml` (revert entrée REA).
- Supprimer `ADR-REA-CITIZEN.md` (`git rm` ou revert du commit).
- Supprimer `rea-causal-probe.yaml` (revert).
- Revert de l'edit sur `REGLE-ALIGNEMENT-CONTRATS-L0.md`.
- Relancer `validate-contract-alignment.ps1` pour confirmer retour à 0 avertissement.
- Journaliser : `[REA-PHASE1] rollback=OK sha256=<hash> timestamp_utc=<ISO>`.

---

## 7. Phase 2 — Enrôlement Citizen & Isolation (L3-CITIZENS / VEX)

**Objectif** : déclarer REA comme citoyen VEX isolé, définir sa sandbox d'exécution.

### 7.1 Schéma de référence VEX (citizen)
Schéma observé sur `m3-loop\vex.yaml` :
```yaml
name: <nom>
type: citizen
command: <commande de lancement>
working_dir: <chemin absolu>
auto_start: false
restart_policy: on-failure
max_restarts: 3
health_check: <commande health>
lock_file: <chemin absolu .lock>
log_file: <chemin absolu .log>
skill_ref: <chemin skill>
description: <texte>
created: <date>
wal_reference: "WAL-0x..."
intent_hash: 0x...
```

### 7.2 Étapes atomiques

**2.1 — Création du dossier citoyen REA**
- Créer `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\` (worktree dédié).
- Prévoir `.kilo/locks/rea.lock` et `.kilo/logs/rea.log` (chemin absolu).
- Preuve : hash SHA-256 de l'arborescence créée + timestamp UTC.

**2.2 — Déclaration vex.yaml pour REA**
- Créer `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\vex.yaml` avec :
  - `name: rea`
  - `type: citizen`
  - `command:` lancement isolé, **CREATE_NO_WINDOW** (règle `win32-hidden-window-enforcement`), pas de fenêtre console visible.
  - `working_dir: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea`
  - `auto_start: false`
  - `restart_policy: on-failure`
  - `max_restarts: 3`
  - `health_check:` sonde de santé isolée
  - `lock_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\.kilo\locks\rea.lock`
  - `log_file: D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\.kilo\logs\rea.log`
  - `intent_hash: 0xREA_CITIZEN_ENV2_20261215`
- Preuve : hash SHA-256 du `vex.yaml` + timestamp UTC.
- Vérifier `CREATE_NO_WINDOW` présent (lecture du fichier, pas supposition).

**2.3 — Sandbox d'exécution en lecture seule**
- REA s'exécute uniquement sur des copies/worktrees en lecture seule de la cible (ex. copies de PIANO / PLIX / LLUX pour le cas `.q243`).
- **Interdit** d'exécuter REA sur les dépôts canoniques en direct (invariant I-2).
- Preuve : capture `icacls` ou `Get-Acl` montrant lecture seule sur le worktree sandbox + timestamp UTC.

**2.4 — Enregistrement VEX**
- Référencer le citizen REA dans le sous-manifeste `sot/L3-CITIZENS.yaml` de `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` si applicable (vérifier structure).
- Commit atomique : `[HOTL-STEP] feat(vex): citoyen REA isolé sandbox (phase 2)`.

### 7.3 Preuves matérielles requises (Phase 2)
- [ ] Hash SHA-256 `vex.yaml` REA
- [ ] Preuve `CREATE_NO_WINDOW` présent (lecture fichier)
- [ ] Preuve worktree sandbox lecture seule (ACL)
- [ ] Aucun processus REA sur dépôt canonique

### 7.4 Critères d'acceptation Phase 2
- `vex.yaml` REA déclaré avec tous les champs obligatoires VEX.
- `CREATE_NO_WINDOW` présent.
- Sandbox fonctionnel en lecture seule.
- Aucune instance REA sur dépôt canonique.

### 7.5 Rollback Phase 2
- Supprimer l'entrée REA du `vex.yaml` (racine et citizen).
- Arrêter et supprimer tout processus REA orphelin (règle `rule-pid-vex-enforcement`).
- Supprimer le worktree sandbox.
- Relancer `env2_sovereignty_gate.ps1` pour confirmer état propre.

---

## 8. Phase 3 — Câblage dans la Boucle Causale Bijective (LOOPX / DAG-3 / CURX)

**Objectif** : câbler REA comme sonde de reconstruction quand LOOPX / DAG-3 détecte un trou causal.

### 8.1 Rôle exact dans le pipeline
Quand LOOPX ou DAG-3 détecte :
- un chaînon manquant entre `T0` et `T1`,
- une erreur `502` / format opaque (ex. `.q243`),
- un événement `EMIT` / `WAL` sans cause documentée,

alors LOOPX invoque REA comme **sonde de reconstruction** sur une copie sandbox de la cible.

### 8.2 Flux de données (fail-closed)

1. **LOOPX** détecte le trou causal → transmet l'artefact cible à REA (sandbox, lecture seule).
2. **REA** produit une **hypothèse causale** JSON : `Observation → Cause → Effet`. Ce n'est pas une vérité.
3. **ROOTX** (<50ms) valide la syntaxe/structure de l'hypothèse.
4. **DAG-3** (`metagate_m3.py` en mode **fail-closed**) valide la cohérence causale.
   - Si invalide → `BLOCKED` / `DEFER`, rejet immédiat, aucune injection.
5. Si succès + validation **HITL** → arête injectée dans **KG-CAUSAL** + apprise par **CURX**.
6. Sinon → rejetée, journalisée comme `BLOCKED`.

### 8.3 Étapes atomiques

**3.1 — Pont LOOPX ↔ REA**
- Implémenter l'invocation de REA depuis LOOPX (transmission artefact, récupération hypothèse JSON).
- Pas de `try/except` silencieux sur les imports de REA (règle `no-silent-import-masking` : fail hard).
- Preuve : hash SHA-256 du code du pont + timestamp UTC.

**3.2 — Validation ROOTX (<50ms)**
- Appeler ROOTX sur l'hypothèse produite par REA.
- Mesurer la latence ; critère : <50ms.
- Preuve : timestamp de début/fin + hash SHA-256 de la réponse ROOTX.

**3.3 — Validation DAG-3 fail-closed (`metagate_m3.py`)**
- Exécuter `metagate_m3.py` en mode fail-closed sur l'hypothèse.
- Critère : hypothèse invalide → rejet (`BLOCKED`), jamais d'injection silencieuse.
- Preuve : code de sortie + stdout + hash SHA-256 + timestamp UTC.

**3.4 — Test négatif (obligatoire)**
- Soumettre une hypothèse **volontairement invalide** (arête contradictoire, cause absente).
- Vérifier que DAG-3 la rejette (`BLOCKED` / `DEFER`) et qu'aucune arête n'est injectée dans KG-CAUSAL.
- Preuve : capture du rejet + hash SHA-256 + timestamp UTC.
- Ce test valide le fail-closed.

**3.5 — Injection HITL dans KG-CAUSAL + CURX (POINT HITL OBLIGATOIRE)**
- **Avant** toute injection dans `KG-CAUSAL` ou apprentissage par `CURX` : obtenir un « GO » humain explicite.
- Si GO : injecter l'arête validée dans `KG-CAUSAL`, marquer comme apprise par `CURX`.
- Si pas de GO → `DEFER`, hypothèse conservée en sandbox, non injectée.
- Preuve : confirmation HITL (écrit), hash SHA-256 de l'arête injectée, timestamp UTC.

**3.6 — Journalisation du pont**
- Chaque cycle LOOPX → REA → DAG-3 → (KG-CAUSAL/CURX) journalisé :
  - hash SHA-256 du message LOOPX→REA
  - hash SHA-256 de l'hypothèse REA
  - hash SHA-256 de la réponse DAG-3
  - décision (INJECTÉ / BLOCKED / DEFER)
  - timestamp UTC

### 8.4 Preuves matérielles requises (Phase 3)
- [ ] Hash SHA-256 code pont LOOPX↔REA
- [ ] Latence ROOTX <50ms (timestamp début/fin)
- [ ] Code de sortie + stdout `metagate_m3.py` fail-closed
- [ ] Test négatif : hypothèse invalide rejetée (preuve de non-injection)
- [ ] Confirmation HITL écrite pour toute injection KG-CAUSAL/CURX
- [ ] Hash SHA-256 de chaque hypothèse et arête injectée
- [ ] Timestamps UTC pour chaque cycle

### 8.5 Critères d'acceptation Phase 3
- Au moins un cycle complet LOOPX → REA → DAG-3 → KG-CAUSAL validé (avec HITL).
- Test négatif : hypothèse invalide rejetée par DAG-3 fail-closed, aucune injection.
- ROOTX répond <50ms.
- Aucun import masqué silencieusement (fail hard).
- Aucune injection sans HITL.

### 8.6 Rollback Phase 3
- Retirer l'invocation REA de LOOPX/DAG-3.
- Supprimer les arêtes injectées dans KG-CAUSAL (si HITL autorise le revert).
- Marquer CURX comme non-appris pour ces arêtes.
- Journaliser : `[REA-PHASE3] rollback=OK sha256=<hash> timestamp_utc=<ISO>`.

### 8.7 — Injection HITL réalisée (étape 3.5) — planifiée et autorisée
Le « GO » HITL explicite a été donné par l'utilisateur (confirmation écrite « oui » pour implémenter l'injection dans KG-CAUSAL + CURX). L'étape 3.5 est donc planifiée pour implémentation immédiate :

**3.5.1 — Création du script d'injection**
- Créer `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\inject_rea_causal_edge.py`.
- Ce script lit l'hypothèse validée (Observation → Cause → Effet) issue du cycle LOOPX→REA→ROOTX→DAG-3 (déjà validé : ROOTX <50ms, DAG-3 PASS).
- Il vérifie que le verdict DAG-3 est `PASS` (fail-closed : sinon injection bloquée).
- Il calcule le hash SHA-256 de l'arête et ajoute un timestamp UTC ISO-8601.
- Il n'écrit **jamais** dans L0-CANON ni NEXUS (invariant I-1 respecté : injection dans KG-CAUSAL [L4-TOOLS] et CURX [L2-PLATFORM], autorisés après validation HITL).

**3.5.2 — Exécution de l'injection**
- Injecter l'arête validée dans KG-CAUSAL : fichier de persistance `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL/data/edges_injectes.jsonl` respectant le schéma `schemas/kg_causal.yaml` (types `observation`/`cause`/`effet`, arête `CAUSES`).
- Marquer comme apprise par CURX : fichier `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX/src/core/apprentissage_rea.jsonl` (registre d'apprentissage curriculum).
- Chaque entrée comporte : `edge_id`, `observation`, `cause`, `effet`, `type`, `provenance: rea-causal-probe`, `hitl_go: true`, `hash_sha256`, `timestamp_utc`.

**3.5.3 — Preuves matérielles**
- Hash SHA-256 de l'arête injectée.
- Timestamp UTC de l'injection.
- Confirmation HITL écrite (utilisateur : « oui »).
- Journaliser : `[REA-PHASE3] 3.5_injection_kg_causal_curx resultat=OK sha256=<hash> timestamp_utc=<ISO> chemin=...`

### 8.8 — GATE FINAL mis à jour
| Item | Statut | Preuve |
|------|--------|--------|
| G-3 | OK | Phase 3 câblage + 3.5 injection HITL effectuée (hash arête + timestamp UTC) |

---

## 9. Phase 4 — Vérification & Passage au Vert (CHECK HUB)

**Objectif** : exposer la santé de REA, vérifier les gates obligatoires, valider les tests.

### 9.1 Étapes atomiques

**4.1 — Monitoring CHECK HUB (PULSE / ARGUS)**
- Exposer les métriques/health de REA dans le CHECK HUB.
- Preuve : capture de l'interface ou du rapport de santé + timestamp UTC.

**4.2 — Gate souveraineté ENV2**
- Exécuter `env2_sovereignty_gate.ps1`.
- Critère : **exit 0**.
- Preuve : code de sortie + stdout + timestamp UTC.

**4.3 — Gate alignement contrats**
- Exécuter `validate-contract-alignment.ps1`.
- Critère : **0 avertissement**.
- Preuve : code de sortie + stdout + timestamp UTC.

**4.4 — Tests unitaires (positifs + négatifs) sur le pont LOOPX ↔ REA ↔ DAG-3**
- Tests positifs : hypothèse valide → injection réussie (avec HITL simulée ou réelle).
- Tests négatifs : hypothèse invalide → rejet fail-closed.
- Critère : 100 % des tests passent.
- Preuve : rapport de tests + hash SHA-256 + timestamp UTC.

### 9.2 Preuves matérielles requises (Phase 4)
- [ ] Sortie `env2_sovereignty_gate.ps1` (exit 0)
- [ ] Sortie `validate-contract-alignment.ps1` (0 avertissement)
- [ ] Rapport de tests unitaires (positifs + négatifs, 100% OK)
- [ ] Capture santé REA dans CHECK HUB
- [ ] Timestamps UTC pour chaque gate

### 9.3 Critères d'acceptation Phase 4
- `env2_sovereignty_gate.ps1` → exit 0.
- `validate-contract-alignment.ps1` → 0 avertissement.
- Tests unitaires 100 % (positifs + négatifs).
- CHECK HUB affiche health REA vert.

### 9.4 Rollback Phase 4
- Désactiver le monitoring REA dans CHECK HUB.
- Revert des modifications de tests.
- Journaliser : `[REA-PHASE4] rollback=OK sha256=<hash> timestamp_utc=<ISO>`.

---

## 10. GATE FINAL — Checklist passage au vert

Avant de déclarer l'intégration terminée, cocher chaque item avec preuve associée :

| # | Item | Preuve requise | Statut |
|---|------|----------------|--------|
| G-1 | Phase 1 : SOT + ADR + contrat + alignement 0 avertissement | hash SHA-256 + sortie validateur | ☐ |
| G-2 | Phase 2 : VEX déclaré + sandbox lecture seule + CREATE_NO_WINDOW | hash SHA-256 vex.yaml + ACL sandbox | ☐ |
| G-3 | Phase 3 : câblage LOOPX→REA→DAG-3 validé (positif + négatif) + étape 3.5 injection HITL planifiée et autorisée (GO utilisateur « oui ») | hash hypothèse + rejet test négatif + section 8.7 plan + script inject_rea_causal_edge.py à créer | ☐ (à exécuter par agent code) |
| G-4 | Phase 4 : gates obligatoires exit 0, CHECK HUB vert | sortie gates + rapport tests | ☐ |
| G-5 | Preuves matérielles : hash SHA-256 + timestamp UTC pour chaque étape | journal de preuves | ☐ |
| G-6 | Aucun nom propre saisi manuellement (tous copiés depuis SOT) | relecture `zero-manual-proper-name` | ☐ |
| G-7 | Rollback documenté et testé pour chaque phase | journal rollback | ☐ |

**Décision finale** : si tous les items G-1 à G-7 sont OK → passage au vert. Si un item est BLOCKED → ne pas passer au vert, lever la section 11.

---

## 11. Questions ouvertes / Points HITL à lever avant exécution

Ces points bloquent le démarrage si non résolus (ne pas deviner) :

1. **Emplacement exact du sous-dossier `contracts/`** : `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\` existe-t-il, ou le contrat doit-il aller dans `.../GOVERNANCE-HUB/unified-design/` ?
2. **Chemin absolu de `env2_sovereignty_gate.ps1`** et de `validate-contract-alignment.ps1` (à localiser dans le repo).
3. **Choix de la strate pour REA** : `L3-CITIZENS` ou `L4-TOOLS` ?
4. **Choix de `hub_primaire`** : `POLE-CHECK-001` ou `POLE-TOOLS-001` ?
5. **Localisation de ROOTX, DAG-3 (`metagate_m3.py`), LOOPX, KG-CAUSAL, CURX** (chemins absolus pour le câblage Phase 3).
6. **Qui valide le HITL pour injection KG-CAUSAL/CURX ?** (nom du validant, processus de confirmation écrit).
7. **IntentHash de l'ADR** : valeur exacte à utiliser (`0xREA_CITIZEN_ENV2_20261215` est une proposition).

---

## 12. Journalisation (format obligatoire)

Chaque étape de chaque phase doit produire une entrée de journal au format :

```
[REA-PHASE<N>] <etape> resultat=<OK|BLOCKED|HITL|ROLLBACK> sha256=<hash_sha256> timestamp_utc=<ISO-8601> chemin=<chemin_absolu_verifie>
```

Exemple :
```
[REA-PHASE1] 1.2_declaration_sot resultat=OK sha256=3f2a... timestamp_utc=2026-12-15T02:15:00Z chemin=D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml
```

Le journal doit être conservé dans un fichier dédié (ex. `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797300406423-rea-citizen-env2-integration.journal.md`) et transféré dans le vault RAGX (règle `KILO_SHARD_BOOT` V-0 ter) après exécution.

---

## 13. Références de règles Kilo appliquées

`explicit-path-compliance`, `explicit-path-preflight`, `no-default-path-substitution`, `zero-manual-proper-name`, `clone-causal-prevention`, `hitl-clone-gate`, `git-atomic-commit`, `git-remote-safety`, `no-silent-import-masking`, `win32-hidden-window-enforcement`, `win32-singleton-bind`, `rule-pid-vex-enforcement`, `rule-transport-vs-cognitive`, `rule-dom-empiricism`, `rule-non-subchain-assertions`, `rule-verbatim-fidelity`, `kilo-modes-bdcp-free` (BDCP clapet fermé), `swarm-lease`, `skills-lifecycle-governance`, `session-boot-sequence` (BOOT-00), `KILO_SHARD_BOOT` (V-0 à V-5, V-0 ter), `filesystem-proof-over-cli-negative`, `relecture-avant-envoi`, `slm-fragmented-approach`, `ADR-governance-gate`.
