# PLAN-REMEDIATION-ENFORCEMENT-UNIFIED-DESIGN

**Statut :** in-progress  
**Version :** 2.1.0  
**Date :** 2026-12-15  
**Propriétaire :** GOVERNANCE-HUB / standards  
**IntentHash :** 0xREMEDIATION_ENFORCEMENT_UNIFIED_DESIGN_20261215  
**Plan file :** `.kilo/plans/PLAN-REMEDIATION-ENFORCEMENT-UNIFIED-DESIGN.md`

---

## 0. Contexte & Problème Résolu

L'audit de la chaîne de contrainte entre `unified-design`, `RULES`, `GOVERNANCE-HUB` et `REPO-STANDARDS` a révélé 5 lacunes majeures :

1. **Déconnexion** `env2_sovereignty_gate.ps1` ↔ `unified-design/contracts/` : le gate ne parse ni ne valide les contrats L0.
2. **Référencement purement déclaratif** dans `multi-repo-governance.yaml` : aucun script ne lit la clé `post_mortem_sota_contract` pour l'imposer aux dépôts cibles.
3. **Absence de pont exécutable** `RULES` ↔ `REPO-STANDARDS` ↔ `unified-design` : pas de validateur croisé.
4. **Enforcement volontaire (opt-in)** contournable via `git commit --no-verify` sans blocage serveur/CI.
5. **Doublons physiques sur disque** : `unified-design` et `REPO-STANDARDS` existent chacun en deux exemplaires (`L0-CANON` et `L2-PLATFORM` / `L4-TOOLS`).

Le plan formalise la remédiation en 5 étapes pour câbler l'enforcement, puis ajoute une **6ème étape** : formaliser le pipeline unifié causal bijective (`TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX`) dans un contrat L0 de `unified-design`, avec `LOOPX` comme moteur de récursivité et boucle perpétuelle.

---

## 0-bis. État des lieux réaliste (éléments non terminés / à renforcer)

### Éléments déjà implémentés ✅
| Élément | Chemin | Statut |
|---------|--------|--------|
| `Invoke-UnifiedDesignContractCheck` | `env2_sovereignty_gate.ps1` | Écrit, non testé en exécution (bloqué par ADR manquant) |
| `Get-GovernanceContractReference` | `env2_sovereignty_gate.ps1` | Écrit, non testé en exécution (bloqué par ADR manquant) |
| `Invoke-LoopxCausalBijectionCheck` | `env2_sovereignty_gate.ps1` | Écrit, non testé en exécution (bloqué par ADR manquant) |
| `validate-contract-alignment.ps1` | `GOVERNANCE-HUB/scripts/` | Créé + exécutable |
| Contrat `loopx-causal-bijection.yaml` | `unified-design/contracts/` | Créé |
| `OBSOLETE.md` doublon `unified-design` | `L2-PLATFORM/unified-design/` | Créé |
| `OBSOLETE.md` doublon `REPO-STANDARDS` | `L0-CANON/REPO-STANDARDS/` | Créé |
| Pre-push hook appelant le gate | `REPO-STANDARDS/.githooks/pre-push.ps1` | Mis à jour |
| Documentation anti-`--no-verify` | `env2_sovereignty_gate.ps1` (entête) | Ajouté |

### Éléments non terminés / bloquants ⚠️

#### 1. Blocage amont : `ADR-CODE-CREATION.md` manquant
Le gate `env2_sovereignty_gate.ps1` échoue sur l'ADR `ADR-CODE-CREATION.md` absent **avant** d'atteindre `Invoke-UnifiedDesignContractCheck`, `Get-GovernanceContractReference` et `Invoke-LoopxCausalBijectionCheck`. Ces 3 fonctions n'ont donc **pas encore été testées en exécution réelle**.
- **Action requise** : Créer `ADR-CODE-CREATION.md` (status: accepted) dans l'un des répertoires ADR scannés par le gate.

#### 2. E6-2 — `DAG-3` (`metagate_m3.py`) en fail-closed
Contrairement à une affirmation précédente, `metagate_m3.py` **existe bien** sur disque :
- `D:\DO\WEB\TOOLS\L2-PLATFORM\DAG-3\src\DAG3\metagate_m3.py`
- Il reste à le passer en **fail-closed** (supprimer le `fallback allow` sur JEVX).

#### 3. E6-3 — `CURX` boucle d'apprentissage des échecs de gates
La boucle `BLOCKED` / `DEFER` → `CURX` → `KG-CAUSAL` reste à câbler. Aucun code ne relie actuellement les verdicts du gate à CURX.

#### 4. Alignement incomplet (`RULES` ↔ `REPO-STANDARDS` ↔ `unified-design`)
`validate-contract-alignment.ps1` remonte **8 avertissements** pour des contrats L0 de `unified-design/contracts/` non liés à aucune règle dans `RULES` ni hook dans `REPO-STANDARDS` :
- `entity-startup-contract`
- `git-cache-policy`
- `git-commit-contract`
- `git-flow-policy`
- `git-push-contract`
- `git-sync-contract`
- `ontology-keel-mapping`
- `ontology-keel`

#### 5. Doublons sur disque — archivage inachevé
`L2-PLATFORM/unified-design` et `L0-CANON/REPO-STANDARDS` sont seulement marqués `OBSOLETE.md`. Il reste à :
- Migrer les éventuelles références actives vers les chemins canoniques
- Archiver ou supprimer les dossiers doublons

#### 6. CHECK HUB (`POLE-CHECK-001`) absent
- Absent de `repos_poles_final.txt` dans `GOVERNANCE-HUB`
- `PULSE`, `ARGUS`, `RLM-METRICS` ne sont pas encore câblés dans `multi-repo-governance.yaml`

---

## 1. Pré-requis transverses

| Pré-requis | Chemin | Statut |
|------------|--------|--------|
| `env2_sovereignty_gate.ps1` existe | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\env2_sovereignty_gate.ps1` | ✅ Confirmé |
| `multi-repo-governance.yaml` existe (référence `post_mortem_sota_contract`) | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\multi-repo-governance.yaml` | ✅ Déjà mis à jour |
| Contrat `post-mortem-sota.yaml` existe | `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\post-mortem-sota.yaml` | ✅ Déjà committé |
| Répertoire `RULES` existe | `D:\DO\WEB\TOOLS\L0-CANON\RULES` et `.kilocode/rules/` | ✅ Confirmé |
| Répertoire `REPO-STANDARDS` existe | `D:\DO\WEB\TOOLS\L4-TOOLS\REPO-STANDARDS` (canonique SOT) | ✅ Confirmé |
| `known_repositories.yaml` pour SOT | `gerivdb/GOVERNANCE-HUB/known_repositories.yaml` | ✅ Confirmé |
| Moteurs de causalité (KG-CAUSAL, DAG-3, ROOTX, CURX, TIMX, TALEX, LLUX) | `L2-PLATFORM/`, `L4-TOOLS/` | À auditer (étape 6) |

---

## 2. Axe 1 — Parser les contrats L0 dans `env2_sovereignty_gate.ps1`

**Objectif :** Faire en sorte que le gate lise et valide les contrats de `unified-design/contracts/` sur toutes les actions courantes, pas seulement sur `modify_design`.

### Étapes

#### E1-1 — Ajouter `Invoke-UnifiedDesignContractCheck`
Fonction qui :
1. Parcourt `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts/*.yaml`
2. Valide les clés obligatoires : `contract_id`, `version`, `layer`, `intent_hash`
3. Vérifie l'invariant de bijection : état IDE == état Gate pour le dépôt ciblé
4. Retourne `DEFER` / `BLOCKED` si un contrat L0 est manquant ou invalide

#### E1-2 — Étendre le déclenchement au-delà de `modify_design`
Le gate doit appeler `Invoke-UnifiedDesignContractCheck` sur les actions :
- `build`
- `create_file`
- `pre-commit`
- `post-mortem`

### Critères de succès E1
- [ ] Le gate parse au moins un contrat dans `unified-design/contracts/`
- [ ] Le gate retourne `DEFER`/`BLOCKED` si un contrat L0 est invalide ou absent
- [ ] Le déclenchement n'est plus limité à `modify_design`

---

## 3. Axe 2 — Lire la clé `post_mortem_sota_contract` dans `multi-repo-governance.yaml`

**Objectif :** Transformer le référencement déclaratif en enforcement exécutable.

### Étapes

#### E2-1 — Ajouter `Get-GovernanceContractReference`
Fonction qui :
1. Lit `multi-repo-governance.yaml`
2. Extrait `post_mortem_sota_contract.path` et `.intent_hash`
3. Vérifie que le fichier existe sur disque
4. Vérifie que l'IntentHash correspond au contrat réel
5. Fait échouer le gate si le contrat référencé est absent ou incohérent

### Critères de succès E2
- [ ] Le gate lit la clé `post_mortem_sota_contract` depuis `multi-repo-governance.yaml`
- [ ] Le gate échoue si le chemin du contrat n'existe pas sur disque
- [ ] Le gate échoue si l'IntentHash ne correspond pas

---

## 4. Axe 3 — Créer le pont exécutable `RULES` ↔ `REPO-STANDARDS` ↔ `unified-design`

**Objectif :** Créer un validateur croisé qui vérifie la cohérence entre règles, hooks et contrats L0.

### Étapes

#### E3-1 — Créer `validate-contract-alignment.ps1`
Script placé dans `GOVERNANCE-HUB/scripts/` qui :
1. Liste toutes les règles actives dans `RULES/*.md` et `.kilocode/rules/`
2. Liste tous les hooks dans `REPO-STANDARDS/.githooks/`
3. Vérifie que chaque règle/hook référençant un contrat L0 pointe vers un contrat existant dans `unified-design/contracts/`
4. Signale tout écart : règle sans contrat, contrat sans règle, chemin invalide

#### E3-2 — Intégrer le validateur dans le flux de gate
Appeler `validate-contract-alignment.ps1` depuis `env2_sovereignty_gate.ps1` ou depuis un pre-commit/pre-push hook.

### Critères de succès E3
- [ ] Le script `validate-contract-alignment.ps1` existe et est exécutable
- [ ] Il détecte les écarts entre règles/hooks et contrats L0
- [ ] Il est invoqué dans le flux de gate ou de hook

---

## 5. Axe 4 — Renforcer l'enforcement (anti-contournement `--no-verify`)

**Objectif :** Empêcher le contournement du gate via `git commit --no-verify`.

### Étapes

#### E4-1 — Vérification côté gate indépendante de `--no-verify`
Ajouter dans `env2_sovereignty_gate.ps1` une vérification qui refuse toute action si le contrat L0 du dépôt n'est pas satisfait, indépendamment du flag `--no-verify`.

#### E4-2 — Documentation du contournement
Documenter que `git commit --no-verify` ne dispense pas du gate `env2_sovereignty_gate.ps1`.

#### E4-3 — Pre-push hook (optionnel)
Ajouter un pre-push hook dans `REPO-STANDARDS` (canonique `L4-TOOLS`) qui appelle `env2_sovereignty_gate.ps1` avant tout push.

### Critères de succès E4
- [ ] Le gate bloque même avec `--no-verify` quand un contrat L0 est insatisfait
- [ ] La documentation mentionne explicitement ce comportement
- [ ] Le pre-push hook appelle le gate

---

## 6. Axe 5 — Résoudre les doublons physiques sur disque

**Objectif :** Éliminer les doublons `unified-design` et `REPO-STANDARDS` qui créent un risque de dérive SOT.

### Étapes

#### E5-1 — Auditer les deux emplacements de `unified-design`
- `D:\DO\WEB\TOOLS\L0-CANON\unified-design` (source de vérité candidate)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design` (doublon à évaluer)

#### E5-2 — Auditer les deux emplacements de `REPO-STANDARDS`
- `D:\DO\WEB\TOOLS\L0-CANON\REPO-STANDARDS` (doublon à évaluer)
- `D:\DO\WEB\TOOLS\L4-TOOLS\REPO-STANDARDS` (source de vérité canonique SOT)

#### E5-3 — Déterminer la source de vérité via SOT
Consulter `known_repositories.yaml` et `path-registry.yaml` pour identifier le `local_path` canonique :
- `unified-design` → `D:\DO\WEB\TOOLS\L0-CANON\unified-design`
- `REPO-STANDARDS` → `D:\DO\WEB\TOOLS\L4-TOOLS\REPO-STANDARDS`

#### E5-4 — Marquer les doublons comme obsolètes
Créer un fichier `OBSOLETE.md` dans chaque doublon indiquant le chemin canonique.

### Critères de succès E5
- [ ] Un seul emplacement canonique pour `unified-design` (`L0-CANON`)
- [ ] Un seul emplacement canonique pour `REPO-STANDARDS` (`L4-TOOLS`)
- [ ] Marqueurs `OBSOLETE.md` présents dans les doublons
- [ ] `known_repositories.yaml` cohérent avec les chemins réels

---

## 7. Axe 6 — Formaliser le pipeline causal bijective (`TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX`) dans un contrat L0

**Objectif :** Passer d'une collection d'engines juxtaposés à une **causalité bijective déterministe auto-corrective** (`Vibe ↔ Résultat`), avec `LOOPX` comme moteur de récursivité et boucle perpétuelle au centre du système.

### Contexte actuel (gap identifié)

Les moteurs existent mais fonctionnent comme des **moteurs juxtaposés** :

| Engine | Rôle actuel | Limite |
|--------|-------------|--------|
| `KG-CAUSAL` | Graphe causal déterministe | Passif : pas de boucle de rétroaction temps réel sur les gates |
| `DAG-3` | Mémoire récursive + `metagate_m3.py` (7 étapes) | `fallback allow` sur JEVX brise la causalité (fail-open) |
| `ROOTX` | Validateur de causalité systémique (<50ms) | Contrôle ponctuel, pas câblé en pré-requis systématique |
| `CURX` | Curriculum Engine (ternary scheduler, KG-L) | Déconnecté du cycle post-mortem |
| `TIMX` | Dimension temporelle / séquencement | Non unifié avec les snapshots `T0 / T1` LOOPX |
| `TALEX` | Moteur narratif (`extract / structure / narrate`) | Sans contrat de bijection vérifiable vers `unified-design` |
| `LLUX` | Moteur d'inférence natif TRIX (Base 243) | Sans preuve causale attachée par défaut |

### Étapes

#### E6-1 — Créer le contrat L0 `loopx-causal-bijection.yaml`
Fichier cible : `D:\DO\WEB\TOOLS\L0-CANON\unified-design\contracts\loopx-causal-bijection.yaml`

Contenu :
- **Invariant de bijection `Vibe ↔ IntentHash ↔ Contrat → Preuve`** : TALEX extrait la *vibe* et la compile en `IntentHash` + critères vérifiables ; ROOTX valide la cohérence causale dans `KG-CAUSAL` avant exécution.
- **Cycle LOOPX au centre** : `T0 → Action → T1 → Verdict` avec budget d'itérations borné et condition d'arrêt prouvée.
- **TIMX** capture l'état différentiel `T1 - T0` à chaque tour.
- **LLUX** exécute dans le périmètre strict de l'`IntentHash`.
- **DAG-3** en mode **fail-closed** (sans `fallback allow`) évalue le tour et émet le verdict (`PASS`, `PASS_WITH_EXCEPTIONS`, `DEFER`, `BLOCKED`).
- **Boucle auto-corrective** : verdict `BLOCKED`/`DEFER` réinjecté dans `CURX` (apprentissage contre-exemple) + mise à jour `KG-CAUSAL`, puis relance jusqu'à convergence ou épuisement du budget (escalade HITL).
- **Verdict PASS** : preuve bijective scellée dans CHECK HUB (`PULSE` / `ARGUS`) et clôture de la routine.

#### E6-2 — Câbler `DAG-3` en mode fail-closed
Supprimer le `fallback allow` sur JEVX dans `metagate_m3.py` (ou configuration associée) pour imposer la causalité stricte.

#### E6-3 — Câbler `CURX` comme boucle d'apprentissage des échecs de gates
Tout verdict `BLOCKED` ou `DEFER` injecté automatiquement dans `CURX` comme contre-exemple d'apprentissage, tracé dans `KG-CAUSAL`.

#### E6-4 — Référencer le contrat dans `env2_sovereignty_gate.ps1`
Ajouter la vérification du contrat `loopx-causal-bijection.yaml` dans le flux du gate.

### Critères de succès E6
- [ ] Le contrat `loopx-causal-bijection.yaml` existe et est committé dans `unified-design/contracts/`
- [ ] `DAG-3` fonctionne en mode fail-closed (pas de `fallback allow`)
- [ ] `CURX` reçoit les contre-exemples des verdicts bloqués/différés
- [ ] Le gate `env2_sovereignty_gate.ps1` vérifie le contrat L0 de boucle causal
- [ ] `LOOPX` est identifié comme moteur de récursivité central du système

---

## 8. Ordre d'exécution recommandé

| Ordre | Étape | Raison |
|-------|-------|--------|
| 1 | **Étape 1** — Parser les contrats dans `env2_sovereignty_gate.ps1` | Foundation : le gate doit d'abord lire les contrats |
| 2 | **Étape 2** — Lire la clé de gouvernance | Lie la déclaration à l'exécution |
| 3 | **Étape 5** — Résoudre les doublons | Nettoyage SOT avant le validateur croisé |
| 4 | **Étape 3** — Pont exécutable croisé | Dépend des chemins canoniques résolus |
| 5 | **Étape 4** — Renforcement anti-contournement | Durcissement final, après que tout est câblé |
| 6 | **Étape 6** — Pipeline causal bijective | Dépend des contrats L0 existants (post-mortem-sota) |

---

## 9. Critères de succès globaux & Livrables

| Livrable | Chemin | Statut cible |
|----------|--------|--------------|
| Fonction `Invoke-UnifiedDesignContractCheck` | `env2_sovereignty_gate.ps1` | Implémentée |
| Fonction `Get-GovernanceContractReference` | `env2_sovereignty_gate.ps1` | Implémentée |
| Script `validate-contract-alignment.ps1` | `GOVERNANCE-HUB/scripts/` | Créé + exécutable |
| Enforcement anti-`--no-verify` | `env2_sovereignty_gate.ps1` | Actif |
| Pre-push hook appelant le gate | `REPO-STANDARDS/.githooks/pre-push.ps1` | Mis à jour |
| Un seul `unified-design` canonique | `L0-CANON/unified-design` | Doublon résolu |
| Un seul `REPO-STANDARDS` canonique | `L4-TOOLS/REPO-STANDARDS` | Doublon résolu |
| Marqueurs `OBSOLETE.md` dans les doublons | `L2-PLATFORM/unified-design/`, `L0-CANON/REPO-STANDARDS/` | Créés |
| Contrat causal bijective `loopx-causal-bijection.yaml` | `unified-design/contracts/` | Créé + committé |
| `DAG-3` en mode fail-closed | `metagate_m3.py` ou config | Modifié |
| `CURX` boucle d'apprentissage échecs gates | `CURX` / `KG-CAUSAL` | Câblé |
| `known_repositories.yaml` cohérent | `GOVERNANCE-HUB/known_repositories.yaml` | À jour |

---

## 10. Références

- **ADR** : ADR-2026-12-07-001-CHROMIUM-PROFILE2-AGENTIQUE.md
- **ADR** : ADR-2026-11-16-002-ISOLATION-FIRST
- **Règle** : `hotl-execution-guardrails.md`
- **Règle** : `rule-non-subchain-assertions.md`
- **Règle** : `verbatim-fidelity.md`
- **Plan précédent** : `.kilo/plans/POST_MORTEM_SOTA_SPEC.md` (Axe 1 et Axe 2 déjà implémentés)
- **SOT** : `known_repositories.yaml`
- **Engines de causalité** : `KG-CAUSAL`, `DAG-3`, `ROOTX`, `CURX`, `TIMX`, `TALEX`, `LLUX`, `LOOPX`

---

*Fin du plan.*
