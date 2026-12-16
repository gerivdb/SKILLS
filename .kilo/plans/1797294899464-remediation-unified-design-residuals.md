# PLAN-REMEDIATION-ENFORCEMENT-UNIFIED-DESIGN-RESIDUALS

**Statut :** draft  
**Version :** 3.0.0  
**Date :** 2026-12-15  
**Propriétaire :** GOVERNANCE-HUB / standards  
**IntentHash :** 0xREMEDIATION_UNIFIED_DESIGN_RESIDUALS_20261215  
**Plan file :** `.kilo/plans/1797294899464-remediation-unified-design-residuals.md`  
**Plan parent :** `.kilo/plans/PLAN-REMEDIATION-ENFORCEMENT-UNIFIED-DESIGN.md`

---

## 0. Contexte

Le plan v2.1.0 a résolu les 2 blocages principaux (E6-2 fail-closed JEVX, débloquage `env2_sovereignty_gate.ps1`), câblé la boucle CURX (E6-3), aligné les 8 contrats L0, et câblé le CHECK HUB POLE-CHECK-001.

Il reste **4 lacunes résiduelles** identifiées lors de la vérification sur disque :

| # | Lacune | Impact |
|---|--------|--------|
| 1 | Doublons physiques non migrés/supprimés (`L2-PLATFORM/unified-design`, `L0-CANON/REPO-STANDARDS`) | Risque de dérive SOT, scripts pointent encore vers les doublons |
| 2 | 2 contrats L0 encore non référencés (`post-mortem-sota`, `loopx-causal-bijection`) | `validate-contract-alignment.ps1` remonte 2 avertissements |
| 3 | Édition manuelle de `repos_poles_final.txt` (fichier généré) | Serait écrasé par `hub_registry_build.py` sans passage en source |
| 4 | Tests unitaires non relancés après E6-2 / E6-3 | Aucune preuve que les cas négatifs (`deny`/`defer` + injection CURX) fonctionnent |

---

## 1. Tâches séquentielles

### Tâche 1.1 — Migrer puis supprimer les doublons physiques

**Objectif :** Éliminer les doublons `unified-design` et `REPO-STANDARDS` pour garantir un SOT unique.

**Étapes :**

1. **Auditer `L2-PLATFORM/unified-design/`** : contient `atoms/` (19 fichiers M3), `scripts/gate_metacohherence.py`, `PRD-MOC/`, `PRD-OPERATIONNEL/`, `OBSOLETE.md`.
2. **Migrer les actifs uniques** vers `D:\DO\WEB\TOOLS\L0-CANON\unified-design/` (canonique) si absent du canonique.
3. **Migrer les références actives** pointant vers `L2-PLATFORM/unified-design` (plans `.kilo/plans/`, scripts `cross-repo-pr-orchestrator`, `mox-validator`, `korx-path-resolver.ps1`) vers le chemin canonique.
4. **Auditer `L0-CANON/REPO-STANDARDS/`** : contient `tools/`, `TOPOS/`, `TRIX/`, `VERSES/`, `unified-design/`, `workflows/`, `OBSOLETE.md`.
5. **Migrer les références actives** pointant vers `L0-CANON/REPO-STANDARDS` vers `D:\DO\WEB\TOOLS\L4-TOOLS\REPO-STANDARDS` (canonique SOT).
6. **Supprimer** `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design/` et `D:\DO\WEB\TOOLS\L0-CANON\REPO-STANDARDS/` après vérification qu'aucune référence active ne reste.

**Critère de succès :** `known_repositories.yaml` cohérent, aucun script/plan ne référence plus les chemins doublons, les dossiers doublons supprimés.

---

### Tâche 1.2 — Référencer les 2 contrats L0 manquants dans RULES

**Objectif :** Lever les 2 avertissements restants de `validate-contract-alignment.ps1` pour `post-mortem-sota` et `loopx-causal-bijection`.

**Étapes :**

1. **Étendre `REGLE-ALIGNEMENT-CONTRATS-L0.md`** (ou créer une règle dédiée) pour référencer explicitement :
   - `post-mortem-sota` → `unified-design/contracts/post-mortem-sota.yaml`
   - `loopx-causal-bijection` → `unified-design/contracts/loopx-causal-bijection.yaml`
2. **Relancer `validate-contract-alignment.ps1`** et confirmer 0 avertissement sur les 10 contrats.

**Critère de succès :** `validate-contract-alignment.ps1` retourne exit 0 avec 0 avertissement pour les 10 contrats L0.

---

### Tâche 1.3 — Porter `POLE-CHECK-001` dans la source `HUB_REGISTRY.yaml`

**Objectif :** Éviter que l'ajout manuel de `POLE-CHECK-001` dans `repos_poles_final.txt` ne soit écrasé par `hub_registry_build.py`.

**Étapes :**

1. **Localiser `HUB_REGISTRY.yaml`** (source de `repos_poles_final.txt` généré par `scripts/hub_registry_build.py`).
2. **Ajouter l'entrée `POLE-CHECK-001`** avec le pôle `POLE-CHECK-001` dans le YAML source.
3. **Relancer `hub_registry_build.py`** pour régénérer `repos_poles_final.txt` et confirmer que `POLE-CHECK-001|POLE-CHECK-001` y figure.
4. **Supprimer l'édition manuelle** de `repos_poles_final.txt` si le fichier est régénéré proprement.

**Critère de succès :** `repos_poles_final.txt` contient `POLE-CHECK-001|POLE-CHECK-001` après régénération depuis la source, sans édition manuelle du fichier généré.

---

### Tâche 1.4 — Relancer les tests unitaires après E6-2 / E6-3

**Objectif :** Prouver que les cas négatifs (`deny`/`defer` + injection CURX) fonctionnent.

**Étapes :**

1. **Lister les tests existants** pour `jevx_gate.py` et `metagate_m3.py` dans `DAG-3/tests/` et `CURX/tests/`.
2. **Ajouter des tests unitaires** :
   - `jevx_gate.py` : JEVX indisponible → décision `deny`, `jevx_available=False`, `blocked=True`.
   - `jevx_gate.py` : JEVX retourne `deny` → `blocked=True`.
   - `metagate_m3.py` : décision bloquée → `curx_injection.injected=True`, fichier `.causal` écrit dans `KG-CAUSAL/migrated/`.
   - `metagate_m3.py` : décision autorisée → `curx_injection=null`.
3. **Lancer `pytest`** sur `DAG-3/tests/` et `CURX/tests/` et confirmer 100% de tests passent.
4. **Vérifier** que `metagate_m3.py` et `jevx_gate.py` passent la syntaxe et l'import.

**Critère de succès :** Tous les tests passent, y compris les nouveaux cas négatifs de fail-closed et d'injection CURX.

---

## 2. Critères de succès globaux

| Livrable | Chemin | Statut cible |
|----------|--------|--------------|
| Doublons supprimés, références migrées | `L2-PLATFORM/unified-design/`, `L0-CANON/REPO-STANDARDS/` | Supprimés |
| 2 contrats L0 référencés | `L0-CANON/RULES/REGLE-ALIGNEMENT-CONTRATS-L0.md` | Mis à jour |
| `validate-contract-alignment.ps1` 0 avertissement | `GOVERNANCE-HUB/scripts/validate-contract-alignment.ps1` | exit 0 |
| `POLE-CHECK-001` dans source générée | `HUB_REGISTRY.yaml` + `repos_poles_final.txt` | Présent sans édition manuelle |
| Tests unitaires E6-2 / E6-3 | `DAG-3/tests/`, `CURX/tests/` | 100% passent |

---

## 3. Références

- Plan parent : `.kilo/plans/PLAN-REMEDIATION-ENFORCEMENT-UNIFIED-DESIGN.md`
- `env2_sovereignty_gate.ps1` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\env2_sovereignty_gate.ps1`
- `validate-contract-alignment.ps1` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\validate-contract-alignment.ps1`
- `metagate_m3.py` : `D:\DO\WEB\TOOLS\L2-PLATFORM\DAG-3\src\DAG3\metagate_m3.py`
- `jevx_gate.py` : `D:\DO\WEB\TOOLS\L2-PLATFORM\DAG-3\src\DAG3\jevx_gate.py`
- `REGLE-ALIGNEMENT-CONTRATS-L0.md` : `D:\DO\WEB\TOOLS\L0-CANON\RULES\REGLE-ALIGNEMENT-CONTRATS-L0.md`
- `multi-repo-governance.yaml` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\multi-repo-governance.yaml`
- `repos_poles_final.txt` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\repos_poles_final.txt`

---

*Fin du plan.*
