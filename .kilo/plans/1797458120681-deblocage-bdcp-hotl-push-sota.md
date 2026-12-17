# Plan — Ontologie du "Pointeur" : définition, ingénierie complète, déploiement full-stack

Objectif : Définir le terme "pointeur" comme concept ontologique de première classe de l'écosystème gerivdb, avec rôle, responsabilité, design, ingénierie, engines, skills, citizens et M3 primitives, afin d'en permettre la pleine exploitation et le plein potentiel dans tous les repos concernés (GOVERNANCE-HUB, TOPOS, SKILLS, CITIZENS, ONTOLOGY, VEX, KIX, CTULU, etc.).

Le terme "pointeur" est aujourd'hui utilisé de manière polysémique (pointeur Git/LFS, pointeur Merkle, index pointeur, référence croisée, lien topologique) sans définition ontologique commune. Ce plan lève l'ambiguïté et institue le pointeur comme concept de première classe avec une chaîne d'implémentation complète.

---

## 1. CONSTAT DE L'EXISTANT (réalité disque)

### 1.1 Déjà implémenté (cette session)

| Couche | Fichier | Statut |
|--------|---------|--------|
| **ADR Ontologie** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-006-pointeur-ontologie.md` | créé |
| **ADR Schéma** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-007-pointeur-schema.md` | créé |
| **Schéma YAML** | `GOVERNANCE-HUB/schemas/pointeur.schema.yaml` | créé |
| **ADR Gouvernance** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-008-pointeur-gouvernance.md` | créé |
| **ADR Tiered Decisions** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-009-pointeur-tiered-decisions.md` | créé |
| **ADR Sunset** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-010-pointeur-retro.md` | créé |
| **ADR Strat/Op** | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-011-pointeur-strategic-vs-operational.md` | créé |
| **Engine validateur** | `L4-TOOLS/SKILLS/engines/pointeur-validator.py` | créé |
| **Engine audit** | `L4-TOOLS/SKILLS/engines/pointeur-audit-engine.py` | créé |
| **Engine métriques** | `L4-TOOLS/SKILLS/engines/pointeur-metrics-engine.py` | créé |
| **Engine tier-router** | `L4-TOOLS/SKILLS/engines/pointeur-tier-router.py` | créé |
| **Engine domain-classifier** | `L4-TOOLS/SKILLS/engines/pointeur-domain-classifier.py` | créé |
| **Engine sunset-checker** | `L4-TOOLS/SKILLS/engines/bdcp-sunset-checker.py` | existe (réutilisé) |
| **Engine risque BDCP** | `L4-TOOLS/SKILLS/engines/bdcp-risk-engine.py` | existe (réutilisé) |
| **Skill gardien** | `L4-TOOLS/SKILLS/skills/bdcp-guardian/SKILL.md` + `check.ps1` | créé |
| **Script chemin doré** | `L4-TOOLS/SKILLS/scripts/pointeur-golden-path.ps1` | créé |
| **Template pointeur** | `L4-TOOLS/SKILLS/templates/pointer-template.md` | créé |
| **Doc chemin doré** | `L4-TOOLS/SKILLS/docs/GOVERNANCE-POINTEUR-GOLDEN-PATH.md` | créé |
| **Pointeur TOPOS** | `TOPOS/ADR/ADR-2026-12-17-003-fiches-environnements-9-champs-pointer.md` | mis à jour (contenu minimal chemin/hash) |

---

## 2. MANQUEMENTS IDENTIFIÉS (à créer impérativement)

### 2.1 ENGINES manquants (critiques)

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| E1 | `engines/pointeur-resolver.py` | D | Résout un pointeur vers sa cible (statique ou dynamique via registre) | **CRITIQUE** — référencé par le plan mais inexistant |
| E2 | `engines/pointeur-graph-engine.py` | D | Construit et maintient le graphe de pointeurs, détecte cycles et doublons | Haute |
| E3 | `engines/pointeur-repair-engine.py` | D | Répare automatiquement les pointeurs orphelins (cible supprimée) | Haute |
| E4 | `engines/pointeur-orphan-detector.py` | D | Détecte les pointeurs orphelins dans tout le repo | Haute |
| E5 | `engines/pointeur-chain-validator.py` | D | Valide qu'aucun pointeur ne pointe vers un autre pointeur (sauf `chain: true`) | Moyenne |

### 2.2 SKILLS manquants

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| S1 | `skills/pointeur-guardian/SKILL.md` | B | Existe déjà — valide liste blanche avant restriction | existant |
| S2 | `skills/pointeur-resolver/SKILL.md` | D | Compétence de résolution de pointeurs | Haute |
| S3 | `skills/pointeur-orphan-cleaner/SKILL.md` | D | Compétence nettoyage des pointeurs orphelins | Haute |
| S4 | `skills/pointeur-chain-checker/SKILL.md` | D | Compétence vérification des chaînes de pointeurs interdites | Moyenne |

### 2.3 CITIZENS manquants

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| C1 | `citizens/pointeur-citizen.yaml` | D | Citoyen qui surveille les pointeurs en continu | Haute |
| C2 | `citizens/pointeur-repair-citizen.yaml` | D | Citoyen qui répare automatiquement les pointeurs rompus | Haute |
| C3 | `citizens/pointeur-graph-citizen.yaml` | D | Citoyen qui maintient le graphe de pointeurs à jour | Moyenne |

### 2.4 M3 PRIMITIVES manquantes

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| M1 | `m3-mapper/pointeur-mapping.py` | D | Mappe les pointeurs vers l'infrastructure M3 (PIANO, WAL, etc.) | Haute |
| M2 | `m3-mapper/pointeur-topology.json` | D | Topologie des pointeurs au format M3 | Moyenne |
| M3 | `m3-mapper/pointeur-wal-entry.py` | D | Entrée WAL pour chaque création/modification de pointeur | Moyenne |

### 2.5 TESTS manquants

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| T1 | `tests/test_pointeur-validator.py` | D | Teste la validation de pointeurs (valide/rompu/stale) | Haute |
| T2 | `tests/test_pointeur-audit-engine.py` | D | Teste l'enregistrement d'audit (hash SHA-256, timestamp) | Haute |
| T3 | `tests/test_pointeur-tier-router.py` | D | Teste le routage par niveau d'autorité | Haute |
| T4 | `tests/test_pointeur-domain-classifier.py` | D | Teste la classification stratégique/opérationnelle | Haute |
| T5 | `tests/test_pointeur-sunset-checker.py` | D | Teste la détection des ADR expirés | Moyenne |
| T6 | `tests/test_pointeur-resolver.py` | D | Teste la résolution de pointeurs (statique/dynamique) | Haute |
| T7 | `tests/test_pointeur-graph-engine.py` | D | Teste la détection de cycles et doublons dans le graphe | Haute |
| T8 | `tests/test_pointeur-repair-engine.py` | D | Teste la réparation automatique des pointeurs orphelins | Haute |

### 2.6 INTÉGRATION GOVERNANCE-HUB

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| I1 | `tools/anamorphoser/dispatcher_gaps.py` | A, B, D | Appeler le moteur de risque pointeur + override | Haute |
| I2 | `tools/implementer/implementer_v2.py` | A, B, D | Appeler le moteur de risque pointeur + override | Haute |
| I3 | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-012-pointeur-integration.md` | A | ADR d'intégration : lier le pointeur aux ADR existants (v0.6, fiches 9 champs) | Moyenne |

### 2.7 INTÉGRATION TOPOS

| ID | Fichier cible | Axe | Rôle | Priorité |
|----|--------------|-----|------|----------|
| TI1 | `TOPOS/ADR/ADR-2026-12-17-003-fiches-environnements-9-champs-pointer.md` | H | Déjà fait — pointeur minimal chemin/hash | fait |
| TI2 | `TOPOS/topology.yaml` | H | Ajouter une entrée de dépendance POINTEUR → GOVERNANCE-HUB | Basse |
| TI3 | `TOPOS/channels/registry.yaml` | H | Ajouter un canal "pointeur" si nécessaire | Basse |

---

## 3. ARBRE DES FICHIERS FINAUX (CIBLE COMPLET)

```
GOVERNANCE-HUB/
  ADR/
    ADR-2026-12-17-006-pointeur-ontologie.md          (créé)
    ADR-2026-12-17-007-pointeur-schema.md            (créé)
    ADR-2026-12-17-008-pointeur-gouvernance.md        (créé)
    ADR-2026-12-17-009-pointeur-tiered-decisions.md   (créé)
    ADR-2026-12-17-010-pointeur-retro.md              (créé)
    ADR-2026-12-17-011-pointeur-strategic-vs-operational.md (créé)
    ADR-2026-12-17-012-pointeur-integration.md        (à créer — I3)
  schemas/
    pointeur.schema.yaml                              (créé)
L4-TOOLS/SKILLS/
  engines/
    bdcp-risk-engine.py                               (existe)
    bdcp-audit-engine.py                              (existe)
    bdcp-metrics-engine.py                            (existe)
    bdcp-tier-router.py                               (existe)
    bdcp-sunset-checker.py                            (existe)
    bdcp-domain-classifier.py                         (existe)
    pointeur-validator.py                             (créé)
    pointeur-audit-engine.py                          (créé)
    pointeur-metrics-engine.py                        (créé)
    pointeur-tier-router.py                           (créé)
    pointeur-domain-classifier.py                     (créé)
    pointeur-sunset-checker.py                        (créé)
    pointeur-resolver.py                              (À CRÉER — E1)
    pointeur-graph-engine.py                          (À CRÉER — E2)
    pointeur-repair-engine.py                         (À CRÉER — E3)
    pointeur-orphan-detector.py                       (À CRÉER — E4)
    pointeur-chain-validator.py                       (À CRÉER — E5)
  skills/
    bdcp-guardian/
      SKILL.md                                        (créé)
      check.ps1                                       (créé)
    pointeur-guardian/
      SKILL.md                                        (À CRÉER — S2)
      check.ps1                                       (À CRÉER — S2)
    pointeur-orphan-cleaner/
      SKILL.md                                        (À CRÉER — S3)
      check.ps1                                       (À CRÉER — S3)
    pointeur-chain-checker/
      SKILL.md                                        (À CRÉER — S4)
      check.ps1                                       (À CRÉER — S4)
  scripts/
    pointeur-golden-path.ps1                          (créé)
  templates/
    pointer-template.md                               (créé)
  docs/
    GOVERNANCE-POINTEUR-GOLDEN-PATH.md                (créé)
L4-TOOLS/SKILLS/m3-mapper/
  pointeur-mapping.py                                 (À CRÉER — M1)
  pointeur-topology.json                              (À CRÉER — M2)
  pointeur-wal-entry.py                               (À CRÉER — M3)
L4-TOOLS/SKILLS/tests/
  test_pointeur-validator.py                          (À CRÉER — T1)
  test_pointeur-audit-engine.py                       (À CRÉER — T2)
  test_pointeur-tier-router.py                        (À CRÉER — T3)
  test_pointeur-domain-classifier.py                  (À CRÉER — T4)
  test_pointeur-sunset-checker.py                     (À CRÉER — T5)
  test_pointeur-resolver.py                           (À CRÉER — T6)
  test_pointeur-graph-engine.py                       (À CRÉER — T7)
  test_pointeur-repair-engine.py                      (À CRÉER — T8)
L1-INFRA/DAX/
  pointeur-metrics.jsonl                              (à créer par le engine au runtime)
  pointeur-audit.jsonl                                (à créer par le engine au runtime)
TOPOS/
  ADR/ADR-2026-12-17-003-fiches-environnements-9-champs-pointer.md (mis à jour — pointeur minimal)
  topology.yaml                                       (à modifier — TI2 : ajouter dépendance POINTEUR→GOVERNANCE-HUB)
  channels/registry.yaml                              (à modifier — TI3 : ajouter canal pointeur si nécessaire)
```

---

## 4. PLAN D'IMPLÉMENTATION "FAST TRACK" PAR PHASES

### Phase 1 — Moteurs critiques (résolveur, graph, repair, orphan detector, chain validator)

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| P1-1 | Créer engine de résolution | `engines/pointeur-resolver.py` | D | À faire |
| P1-2 | Créer engine de graphe de pointeurs | `engines/pointeur-graph-engine.py` | D | À faire |
| P1-3 | Créer engine de réparation | `engines/pointeur-repair-engine.py` | D | À faire |
| P1-4 | Créer engine de détection d'orphelins | `engines/pointeur-orphan-detector.py` | D | À faire |
| P1-5 | Créer engine de validation de chaînes | `engines/pointeur-chain-validator.py` | D | À faire |

### Phase 2 — Skills et citizens

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| P2-1 | Créer skill pointeur-guardian | `skills/pointeur-guardian/SKILL.md` + `check.ps1` | B | À faire |
| P2-2 | Créer skill pointeur-resolver | `skills/pointeur-resolver/SKILL.md` + `check.ps1` | D | À faire |
| P2-3 | Créer skill pointeur-orphan-cleaner | `skills/pointeur-orphan-cleaner/SKILL.md` + `check.ps1` | D | À faire |
| P2-4 | Créer skill pointeur-chain-checker | `skills/pointeur-chain-checker/SKILL.md` + `check.ps1` | D | À faire |
| P2-5 | Créer citizen pointeur-citizen | `citizens/pointeur-citizen.yaml` | D | À faire |
| P2-6 | Créer citizen pointeur-repair-citizen | `citizens/pointeur-repair-citizen.yaml` | D | À faire |
| P2-7 | Créer citizen pointeur-graph-citizen | `citizens/pointeur-graph-citizen.yaml` | D | À faire |

### Phase 3 — M3 primitives et intégration

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| P3-1 | Créer engine de mapping M3 | `m3-mapper/pointeur-mapping.py` | D | À faire |
| P3-2 | Créer topologie M3 des pointeurs | `m3-mapper/pointeur-topology.json` | D | À faire |
| P3-3 | Créer entrée WAL pointeur | `m3-mapper/pointeur-wal-entry.py` | D | À faire |
| P3-4 | Intégrer dispatcher_gaps.py avec moteur risque pointeur | `tools/anamorphoser/dispatcher_gaps.py` | A, B, D | À faire |
| P3-5 | Intégrer implementer_v2.py avec moteur risque pointeur | `tools/implementer/implementer_v2.py` | A, B, D | À faire |
| P3-6 | Créer ADR d'intégration pointeur | `GOVERNANCE-HUB/ADR/ADR-2026-12-17-012-pointeur-integration.md` | A | À faire |
| P3-7 | Ajouter dépendance POINTEUR→GOVERNANCE-HUB dans TOPOS/topology.yaml | `TOPOS/topology.yaml` | H | À faire |

### Phase 4 — Tests et validation

| ID | Tâche | Fichier cible | Axe | Statut |
|----|-------|--------------|-----|--------|
| P4-1 | Créer tests unitéaires validateur | `tests/test_pointeur-validator.py` | D | À faire |
| P4-2 | Créer tests unitéaires audit engine | `tests/test_pointeur-audit-engine.py` | D | À faire |
| P4-3 | Créer tests unitéaires tier-router | `tests/test_pointeur-tier-router.py` | D | À faire |
| P4-4 | Créer tests unitéaires domain-classifier | `tests/test_pointeur-domain-classifier.py` | D | À faire |
| P4-5 | Créer tests unitéaires sunset-checker | `tests/test_pointeur-sunset-checker.py` | D | À faire |
| P4-6 | Créer tests unitéaires résolveur | `tests/test_pointeur-resolver.py` | D | À faire |
| P4-7 | Créer tests unitéaires graphe | `tests/test_pointeur-graph-engine.py` | D | À faire |
| P4-8 | Créer tests unitéaires repair engine | `tests/test_pointeur-repair-engine.py` | D | À faire |

---

## 5. CRITÈRES DE VALIDATION (EXIT)

| Critère | Axe | Preuve attendue |
|---------|-----|-----------------|
| ADR ontologie créé et accepté | A | `ADR-2026-12-17-006-pointeur-ontologie.md` statué `accepted` |
| ADR schéma créé et accepté | B | `ADR-2026-12-17-007-pointeur-schema.md` statué `accepted` |
| Schéma YAML machine-lisible | B | `schemas/pointeur.schema.yaml` valide un exemple de pointeur |
| ADR gouvernance créé et accepté | C | `ADR-2026-12-17-008-pointeur-gouvernance.md` définit matrice RACI |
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

---

## 6. RECOMMANDATION POUR ALLER "DRASTIQUEMENT PLUS VITE"

Pour implémenter ce plan en moins d'une semaine sans interruption HITL répétitive :

1. **Phase 1 en une seule séance** (mot-clé BDCP prononcé une fois) : créer les 5 engines manquants (résolveur, graphe, réparation, orphelin, chaîne), committer, pousser, PR, merger, nettoyer.
2. **Phase 2 en une seconde séance** : créer les 3 skills et 3 citizens, modifier `dispatcher_gaps.py` et `implementer_v2.py` pour appeler le moteur de risque pointeur, créer l'audit trail et les métriques.
3. **Phase 3 en une troisième séance** : créer les 3 fichiers M3 (mapping, topologie, WAL), le template de pointeur, le doc chemin doré, l'ADR d'intégration, et mettre à jour `topology.yaml`.

Voulez-vous que je passe en **act mode** pour exécuter la Phase 1 immédiatement (création des engines manquants : résolveur, graphe, réparation, orphelin, chaîne) ?