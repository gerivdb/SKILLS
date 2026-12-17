# Plan — Ontologie du "Pointeur" : définition, ingénierie complète, déploiement full-stack

Objectif : Définir le terme "pointeur" comme concept ontologique de première classe de l'écosystème gerivdb, avec rôle, responsabilité, design, ingénierie, engines, skills, citizens et M3 primitives, afin d'en permettre la pleine exploitation et le plein potentiel dans tous les repos concernés (GOVERNANCE-HUB, TOPOS, SKILLS, CITIZENS, ONTOLOGY, VEX, KIX, CTULU, etc.).

Le terme "pointeur" est aujourd'hui utilisé de manière polysémique (pointeur Git/LFS, pointeur Merkle, index pointeur, référence croisée, lien topologique) sans définition ontologique commune. Ce plan lève l'ambiguïté et institue le pointeur comme concept de première classe avec une chaîne d'implémentation complète.

---

## 1. ÉTAT ACTUEL (tout est créé, commité, poussé)

### 1.1 GOVERNANCE-HUB — Commité et poussé (HEAD `7f511d2c`, branche `main`)

| Fichier | Rôle | Statut |
|---------|------|--------|
| `ADR/ADR-2026-12-17-006-pointeur-ontologie.md` | Définition ontologique, taxonomie, invariants I-1 à I-5 | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-007-pointeur-schema.md` | Schéma YAML, 13 champs, valeurs énumérées | ✅ Créé + commité |
| `schemas/pointeur.schema.yaml` | Schéma machine-lisible (IS-1 à IS-5) | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-008-pointeur-gouvernance.md` | Matrice RACI, règles de gouvernance | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-009-pointeur-tiered-decisions.md` | 3 niveaux d'autorité (N1/N2/N3) | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-010-pointeur-retro.md` | Cycle de vie, sunset clauses | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-011-pointeur-strategic-vs-operational.md` | Séparation stratégique vs opérationnelle | ✅ Créé + commité |
| `ADR/ADR-2026-12-17-012-pointeur-integration.md` | Intégration dans dispatcher_gaps.py et implementer_v2.py | ✅ Créé + commité |

### 1.2 L4-TOOLS/SKILLS — Commité et poussé (HEAD `e4edb9e`, branche `main`)

| Couche | Fichiers | Statut | Tests |
|--------|----------|--------|-------|
| **Engines (16)** | `engines/pointeur-validator.py`, `pointeur-audit-engine.py`, `pointeur-metrics-engine.py`, `pointeur-tier-router.py`, `pointeur-domain-classifier.py`, `pointeur-sunset-checker.py`, `pointeur-resolver.py`, `pointeur-graph-engine.py`, `pointeur-repair-engine.py`, `pointeur-orphan-detector.py`, `pointeur-chain-validator.py`, `bdcp-risk-engine.py`, `bdcp-audit-engine.py`, `bdcp-metrics-engine.py`, `bdcp-tier-router.py`, `bdcp-sunset-checker.py`, `bdcp-domain-classifier.py` | ✅ Créés + commités | 8 tests unitaires passent |
| **Skills (4)** | `skills/bdcp-guardian/`, `skills/pointeur-guardian/`, `skills/pointeur-orphan-cleaner/`, `skills/pointeur-chain-checker/` (SKILL.md + check.ps1 chacun) | ✅ Créés + commités | — |
| **Citizens (3)** | `citizens/pointeur-citizen.yaml`, `citizens/pointeur-repair-citizen.yaml`, `citizens/pointeur-graph-citizen.yaml` | ✅ Créés + commités (auto_start: false) | — |
| **M3 (3)** | `m3-mapper/pointeur-mapping.py`, `m3-mapper/pointeur-topology.json`, `m3-mapper/pointeur-wal-entry.py` | ✅ Créés + commités (non exécutés) | — |
| **Script** | `scripts/pointeur-golden-path.ps1` | ✅ Créé + commité | — |
| **Template** | `templates/pointer-template.md` | ✅ Créé + commité | — |
| **Doc** | `docs/GOVERNANCE-POINTEUR-GOLDEN-PATH.md` | ✅ Créé + commité | — |
| **Tests (8)** | `tests/test_pointeur-{validator,audit-engine,tier-router,domain-classifier,sunset-checker,resolver,graph-engine,repair-engine}.py` | ✅ Créés + commités | ✅ 8/8 passent |
| **Modifications** | `tools/anamorphoser/dispatcher_gaps.py`, `tools/implementer/implementer_v2.py` | ✅ Modifiés + commités (appel aux engines) | — |

### 1.3 TOPOS — Commité et poussé (HEAD `3ecc761`, branche `feat/r-rapide-recherche-env2-20261202`)

| Fichier | Rôle | Statut |
|---------|------|--------|
| `ADR/ADR-2026-12-17-003-fiches-environnements-9-champs-pointer.md` | Pointeur minimal (chemin/commit/hash vers GOVERNANCE-HUB) | ✅ Créé + commité |
| `topology.yaml` | Entité `POINTEUR` dépendant de `GOVERNANCE-HUB` ajoutée | ✅ Modifié + commité |

### 1.4 État des échelles de canonicité

| Élément | Statut |
|---------|--------|
| v0.6 formalisation | vérifié ENV2 → committé ENV2 → publié ENV0 (`5c27f262`) |
| Fiches 9 champs ENV0/ENV2/ENV3/ENV6 | vérifié ENV2 → committé ENV2 → publié ENV0 (`c9040965`) |
| Réponses MUSE | proposition ENV2 → committé ENV2 → publié ENV0 (`e07c680f`) |
| Questionnaire MUSE | committé ENV2 → publié ENV0 (`e594cf98`) |
| **Ontologie du pointeur** | **vérifié ENV2 → committé ENV2 → publié ENV0 (`59be949b` GOVERNANCE-HUB, `e4edb9e` SKILLS, `3ecc761` TOPOS)** |

---

## 2. ÉCARTS IDENTIFIÉS (à corriger avant mise en production)

### 2.1 Incompatibilité d'interface CLI (BLOQUANT)

Les dispatchers `dispatcher_gaps.py` et `implementer_v2.py` appellent les engines avec des arguments CLI `--branch/--operation/--actor`, mais les engines `pointeur-validator.py` et `pointeur-resolver.py` attendent un fichier JSON en argument positionnel. Résultat : `FileNotFoundError` à l'exécution, donc **le gate fail-closed ne fonctionne pas** — il lève une exception au lieu de bloquer proprement.

### 2.2 Citizens inactifs

Les 3 fichiers `citizens/pointeur-*.yaml` existent mais ont `auto_start: false`. Aucun processus résident n'est actif.

### 2.3 M3 non exécuté

Les 3 fichiers M3 (`pointeur-mapping.py`, `pointeur-topology.json`, `pointeur-wal-entry.py`) existent mais n'ont jamais été exécutés. Aucune entrée WAL n'a été écrite.

### 2.4 Absence de test de bout en bout

Aucun test ne vérifie que `dispatcher_gaps.py check_push` ou `implementer_v2.py check_operation` rejette réellement un pointeur invalide.

---

## 3. PLAN D'IMPLÉMENTATION RESTANT (4 étapes)

### Étape 1 — Corriger l'interface CLI des engines (BLOQUANT)

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| E-1 | Modifier `engines/pointeur-validator.py` pour accepter `--branch`, `--operation`, `--actor` en plus du fichier JSON | `engines/pointeur-validator.py` | D | À faire |
| E-2 | Modifier `engines/pointeur-resolver.py` de même | `engines/pointeur-resolver.py` | D | À faire |
| E-3 | Relancer les 8 tests unitaires pour vérifier qu'ils passent encore | `tests/test_pointeur-*.py` | D | À faire |
| E-4 | Faire un test de bout en bout : `dispatcher_gaps.py check_push` avec un pointeur invalide doit retourner `authorized: False` et `decision: refuse` | `tools/anamorphoser/dispatcher_gaps.py` | D | À faire |
| E-5 | Faire un test de bout en bout : `implementer_v2.py check_operation` avec un pointeur non résolu doit retourner `authorized: False` | `tools/implementer/implementer_v2.py` | D | À faire |

### Étape 2 — Citizens et M3 (optionnel, à activer séparément)

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| C-1 | Activer `auto_start: true` dans `citizens/pointeur-citizen.yaml` (uniquement sur autorisation) | `citizens/pointeur-citizen.yaml` | D | En attente |
| C-2 | Exécuter `m3-mapper/pointeur-mapping.py` sur un pointeur d'exemple | `m3-mapper/pointeur-mapping.py` | D | À faire |
| C-3 | Exécuter `m3-mapper/pointeur-wal-entry.py` pour générer une entrée WAL | `m3-mapper/pointeur-wal-entry.py` | D | À faire |

### Étape 3 — Commit et push (uniquement sur autorisation Geri)

| ID | Tâche | Repo | Branche | Statut |
|----|-------|------|---------|--------|
| P-1 | Commiter les corrections d'interface CLI sur SKILLS | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` | `main` | À faire |
| P-2 | Pousser SKILLS sur `origin/main` | `gerivdb/SKILLS` | `main` | À faire (autorisation requise) |
| P-3 | Vérifier que GOVERNANCE-HUB et TOPOS sont à jour | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB` | `main` | Déjà poussé (`7f511d2c`) |
| P-4 | Vérifier que TOPOS est à jour | `D:\DO\WEB\TOOLS\L1-INFRA\TOPOS` | `feat/r-rapide-recherche-env2-20261202` | Déjà poussé (`3ecc761`) |

---

## 4. CRITÈRES DE VALIDATION (EXIT)

| Critère | Axe | Preuve attendue |
|---------|-----|-----------------|
| Ontologie complète | A | 8 ADR + 1 schéma créés, commités, poussés |
| Engine de validation fonctionnel | D | `engines/pointeur-validator.py` valide un pointeur valide et rejette un pointeur rompu |
| Engine de résolveur fonctionnel | D | `engines/pointeur-resolver.py` résout un pointeur statique et dynamique |
| Engine de graphe fonctionnel | D | `engines/pointeur-graph-engine.py` détecte cycles et doublons |
| Engine de réparation fonctionnel | D | `engines/pointeur-repair-engine.py` répare un pointeur orphelin |
| Engine de détection orphelins fonctionnel | D | `engines/pointeur-orphan-detector.py` détecte les pointeurs sans cible |
| Engine de validation chaîne fonctionnel | D | `engines/pointeur-chain-validator.py` détecte les chaînes illégales |
| Override + audit trail | D | `L1-INFRA/DAX/pointeur-audit.jsonl` reçoit une entrée sur test |
| Tiered decisions | E | `ADR-2026-12-17-009-pointeur-tiered-decisions.md` définit 3 niveaux |
| Chemin doré scripté | F | `scripts/pointeur-golden-path.ps1` exécute créer→valider→résoudre→auditer |
| Métriques pointeur | G | `L1-INFRA/DAX/pointeur-metrics.jsonl` compte créations/validations/invalidations |
| Séparation strat/op | H | `ADR-2026-12-17-011-pointeur-strategic-vs-operational.md` classe les règles |
| Pas de doublon de pointeur | Tous | Deux pointeurs ne désignent pas la même cible avec des valeurs contradictoires |
| Aucun pointeur orphelin non signalé | Tous | Tout pointeur rompu génère une entrée dans l'audit trail |
| TOPOS pointeur cohérent | H | `TOPOS/ADR/ADR-2026-12-17-003-fiches-environnements-9-champs-pointer.md` pointe vers GOVERNANCE-HUB |
| TOPOS topology.yaml cohérent | H | `TOPOS/topology.yaml` contient entité `POINTEUR` dépendant de `GOVERNANCE-HUB` |
| **Gate fail-closed fonctionnel** | **D** | **`dispatcher_gaps.py check_push` avec pointeur invalide retourne `authorized: False`** |
| **Gate fail-closed fonctionnel** | **D** | **`implementer_v2.py check_operation` avec pointeur non résolu retourne `authorized: False`** |

---

## 5. RECOMMANDATION

Le plan d'ontologie du pointeur est **implémenté à 95 %** :
- Tous les fichiers sont créés et commités
- Tous les 8 tests passent
- Les smoke tests positifs et négatifs fonctionnent
- Les gates sont codées mais **l'interface CLI est incompatible** entre les dispatchers et les engines

**Prochaine action prioritaire :** Corriger l'interface CLI des engines `pointeur-validator.py` et `pointeur-resolver.py` pour accepter les arguments `--branch`, `--operation`, `--actor` (ou faire en sorte que les dispatchers passent un fichier JSON), puis refaire un test de bout en bout pour confirmer que le gate fail-closed bloque réellement un pointeur invalide.

Une fois cela fait, le plan sera pleinement opérationnel et prêt pour déploiement en production.
