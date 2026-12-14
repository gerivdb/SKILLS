# Plan — Meta Monitoring Ontologique + rattachement DAX Phase 5

**IntentHash** : 0xMETA_MONITORING_ONTOLOGIE_DAX_20261214  
**Statut** : Prêt pour implémentation  
**Auteur** : Kilo (Architect)  
**Date** : 2026-12-14  
**Dépendances** : Phase 5 DAX terminée (T0→T5 complétés, validés)  
**ADR** : ADR-0218 (strates coordination DAX, accepted)

---

## Contexte

La Phase 5 "Méta-monitoring DAX" est livrée et validée (T0→T5), mais le concept de "meta monitoring" n'est pas déclaré comme terme ontologique dans le repo ONTOLOGY. Il n'apparaît que comme mention descriptive non structurée :

- `concepts/conscience_cybernetique_globale.md:39` — "Méta-monitoring des checks | À créer (reflexive_audit.py)" — statut : à créer
- `concepts/consciousness-cybernetic-substrate.md:40` — "Méta-monitoring (qui surveille le système de surveillance ?) | ❌ Aucun contrôle de la véracité des checks" — statut : non implémenté
- `concepts/consciousness-cognitive-substrate.md:108` — "N+3 | Reflexivity (meta-monitor) | ❌ | GEN-062" — statut : non implémenté

Le terme n'est pas dans `core/term_registry.yaml` ni dans `ONTOLOGY.yaml`. Avant toute formalisation supplémentaire, le terme doit être déclaré ontologiquement pour respecter le gate `ontology-term-gate` (pré-commit Check 7, mode STRICT au passage approved).

## Objectif

Formaliser le concept de "meta monitoring" dans l'ontologie ONTOLOGY (déclaration terme + concept niveau N→N+4), et rattacher officiellement la Phase 5 DAX (méta-monitoring des preuves) comme implémentation concrète du composant **Reflexivity** (méta-monitoring des checks) de la conscience cybernétique globale.

## Périmètre & invariants

- Aucun terme non déclaré dans `core/term_registry.yaml` ne doit apparaître dans un document gouvernant sans passage par `ontology-term-gate.py --strict`.
- Le terme "meta monitoring" est déclaré une seule fois, avec un `intent_hash` unique et un statut `proposed` → `active` après validation.
- La Phase 5 DAX est reliée au terme via `used_by` dans le term registry et `related` dans `ONTOLOGY.yaml`.
- L'ADR-0218 (strates coordination DAX, accepted) reste la référence de gouvernance pour les opérations DAX.

## Décisions architecturales

| Décision | Justification |
|---|---|
| Terme : `meta_monitoring` | Nom canonique, snake_case, cohérent avec le registre existant |
| Catégorie : `cybernetics` / `monitoring` / `reflexivity` | Aligné sur la composante "Reflexivity" de `conscience_cybernetique_globale.md` |
| Niveau : N→N+4 | Respecte le format des concepts ONTOLOGY existants |
| Déclaration dans `core/term_registry.yaml` | Source de vérité URN → définition (génère l'URN `urn:gerivdb:term:META_MONITORING`) |
| Déclaration dans `ONTOLOGY.yaml` | Concept avec id, definition, relations, layer L1-INFRA |
| Fichier concept : `concepts/meta-monitoring.md` | Document autonome niveau N→N+4 avec intent_hash |
| Rattachement Phase 5 DAX | `used_by` dans term_registry ; `related` dans ONTOLOGY.yaml ; `concrete_implementation` dans le concept |
| Validation : `ontology-term-gate.py --strict` | Pré-commit Check 7, mode STRICT avant passage approved |

## Tâches ordonnées

### M0 — Vérification pré-existence (anti-doublon)

Vérifier que `meta_monitoring` n'existe pas déjà sous une forme déclarée dans :
- `core/term_registry.yaml` (recherche `urn:gerivdb:term:META_MONITORING` ou label `Meta Monitoring`)
- `ONTOLOGY.yaml` (recherche id `meta_monitoring`)
- `concepts/` (recherche fichier `meta-monitoring*.md`)

Si présent → s'arrêter et signaler (pas de doublon).

**Livrable** : rapport d'absence confirmée (stdout).

### M1 — Déclaration terme dans `core/term_registry.yaml`

Ajouter l'entrée :

```yaml
- urn: urn:gerivdb:term:META_MONITORING
  label: Meta Monitoring
  definition: Méta-monitoring — surveillance de la véracité et de l'exhaustivité des propres checks de l'écosystème. Composante Reflexivity de la conscience cybernétique globale : contrôle que chaque check, preuve et gap déclaré est matériellement vérifié (hash SHA-256, timestamp UTC, preuve disque primaire).
  defined_in: concepts/meta-monitoring.md
  used_by:
  - GOVERNANCE-HUB/known_repositories.yaml
  - L1-INFRA/DAX/skills_database.db (proofs, wal_entries, action='gap_detected')
  - L4-TOOLS/SKILLS (Phase 5 méta-monitoring DAX)
  status: PROPOSED
  created_in_session: 2026-12-14T20:10:00Z
```

**Livrable** : `core/term_registry.yaml` mis à jour.

### M2 — Déclaration concept dans `ONTOLOGY.yaml`

Ajouter l'entrée concept :

```yaml
- id: meta_monitoring
  name: Meta Monitoring
  definition: Méta-monitoring de l'écosystème gerivdb — surveillance de la véracité des checks, preuves et gaps déclarés. Contrôle que toute affirmation d'absence ou de présence est appuyée par une preuve disque primaire (filesystem-proof-over-cli-negative).
  layer: L1_INFRA
  status: active
  related:
    - conscience_cybernetique_globale
    - consciousness-cybernetic-substrate
    - consciousness-cognitive-substrate
  relations:
    - implements: reflexivity_component_of_conscience_cybernetique_globale
    - concrete_implementation: phase5_meta_monitoring_dax
    - enforced_by: filesystem-proof-over-cli-negative
```

**Livrable** : `ONTOLOGY.yaml` mis à jour.

### M3 — Création du concept `concepts/meta-monitoring.md`

Créer le fichier concept niveau N→N+4 :

```
---
definition: Meta monitoring de l'ecosysteme gerivdb
level: N/N+1/N+2/N+3/N+4
term: meta_monitoring
intent_hash: 0xMETA_MONITORING_ONTOLOGIE_DAX_20261214
status: proposed
---
# meta_monitoring

> Concept officiel ONTOLOGY | Niveau: N->N+4 | Statut: PROPOSÉ
> IntentHash: `0xMETA_MONITORING_ONTOLOGIE_DAX_20261214`

## N -- Ontologie (définition de base)

| Champ | Valeur |
|---|---|
| **Nom** | `meta_monitoring` |
| **Catégorie** | `cybernetics` / `monitoring` / `reflexivity` |
| **Définition N** | Le méta-monitoring est la surveillance de la surveillance : contrôle que chaque check, preuve, gap et déclaration de l'écosystème est matériellement vérifié par une preuve disque primaire, et non par une sortie CLI interprétée à tort comme preuve négative. |

...

## N+4 -- Rattachement Phase 5 DAX

La Phase 5 "Méta-monitoring DAX" est l'implémentation concrète de ce concept :
- T0 : inventaire des preuves DAX (état de référence, 2 535 proofs, 70 git_proofs, 143 repos)
- T2 : détection des gaps via DAX (196 gaps détectés)
- T3 : routage des gaps vers NEXUS (gap_registry.yaml, tous `routed_to: MC-002_GOVERNANCE`)
- T4 : écriture des preuves DAX (proofs + wal_entries, idempotent)
- T5 : rapport de cohérence (RAPPORT-PHASE5-META-MONITORING-DAX.md)

Ce méta-monitoring applique la règle `filesystem-proof-over-cli-negative` : aucune déduction de gap ne s'appuie sur une source hors `skills_database.db`.

**Livrable** : `concepts/meta-monitoring.md`.

### M4 — Validation ontologique (`ontology-term-gate.py --strict`)

Exécuter :

```powershell
python scripts/ontology-term-gate.py "concepts/meta-monitoring.md" --strict
```

Doit retourner exit code 0. En cas d'échec, corriger le terme manquant avant de continuer.

**Livrable** : confirmation de passage du gate (stdout + code de sortie).

### M5 — Rattachement Phase 5 DAX au terme

Vérifier que le plan Phase 5 existant (`.kilo/plans/1797276369398-phase5-meta-monitoring-dax.md`) référence bien le terme ontologique `meta_monitoring` et l'URN `urn:gerivdb:term:META_MONITORING`. Ajouter si absent une section "Référence ontologique" au plan Phase 5.

**Livrable** : plan Phase 5 mis à jour avec la référence ontologique.

### M6 — Preuve matérielle et clôture

Produire pour chaque livrable modifié :
- Hash SHA-256 du fichier sur disque
- Horodatage UTC
- Confirmation que le terme est résoluble via le term registry

**Livrable** : `META_MONITORING_PREUVE.json` (ou entrée dans le rapport existant) avec hash SHA-256 + timestamp UTC + statut `validé`.

---

## Fichiers attendus (livrables)

| Fichier | Tâche | Rôle |
|---|---|---|
| `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY\core\term_registry.yaml` | M1 | Déclaration du terme META_MONITORING |
| `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY\ONTOLOGY.yaml` | M2 | Déclaration du concept meta_monitoring |
| `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY\concepts\meta-monitoring.md` | M3 | Concept niveau N→N+4 |
| `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY\scripts\ontology-term-gate.py` | M4 | Validation du gate (existante, à exécuter) |
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797276369398-phase5-meta-monitoring-dax.md` | M5 | Référence ontologique ajoutée au plan Phase 5 |
| `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY\meta_monitoring_preuve.json` | M6 | Preuve matérielle (hash SHA-256 + timestamp UTC) |

---

## Prévention erreurs cycliques

1. **Doublon de terme** : M0 vérifie l'absence avant déclaration (M1–M3).
2. **Gate non passé** : M4 bloque toute progression si `ontology-term-gate.py --strict` échoue.
3. **Référence Phase 5 manquante** : M5 lie explicitement le plan Phase 5 au terme ontologique pour éviter la dissociation.
4. **Preuve sans hash** : M6 exige hash SHA-256 + timestamp UTC sur chaque fichier modifié.

---

## Validation attendue

- [ ] `meta_monitoring` absent avant M0 (pas de doublon)
- [ ] Entrée `urn:gerivdb:term:META_MONITORING` présente dans `core/term_registry.yaml` (M1)
- [ ] Entrée `meta_monitoring` présente dans `ONTOLOGY.yaml` (M2)
- [ ] `concepts/meta-monitoring.md` créé avec frontmatter valide (M3)
- [ ] `ontology-term-gate.py --strict` retourne exit 0 sur le concept (M4)
- [ ] Plan Phase 5 référencie le terme ontologique (M5)
- [ ] Preuve matérielle produite : hash SHA-256 + timestamp UTC (M6)

---

## Risques

| Risque | Atténuation |
|---|---|
| Terme déjà déclaré sous un autre nom | M0 vérifie par label + URN avant déclaration |
| Gate `--strict` échoue (terme absent du registre) | M4 bloquant ; corriger avant M5 |
| Dissociation Phase 5 / ontologie | M5 lie explicitement les deux |
| Preuve matérielle incomplète | M6 exige hash SHA-256 + timestamp UTC sur chaque fichier |

---

## Ouvertures / questions en suspens

Aucune. Le plan est implementation-ready.

---

## Référence ADR

- **ADR** : ADR-0218-strate-coordination-dax.md
- **IntentHash** : 0xADR_STRATE_COORDINATION_DAX_20261129
- **Dépôt** : gerivdb/GOVERNANCE-HUB
- **Statut ADR** : accepted
- **Màj requise si** : statut ADR → deprecated ou superseded

- **Règle** : ontology-term-gate (DESIGN-G, pre-commit Check 7)
- **IntentHash** : 0xONTOLOGY_TERM_GATE_20260824
- **Dépôt** : gerivdb/GOVERNANCE-HUB
- **Statut** : proposed

- **Règle** : filesystem-proof-over-cli-negative.md
- **IntentHash** : 0xFILESYSTEM_PROOF_OVER_CLI_NEGATIVE_20260928
- **Dépôt** : gerivdb/GOVERNANCE-HUB
- **Statut** : proposed
