# Plan de correction — 3 dettes restantes (intégration moteurs-gouvernance)

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797214503001-correction-trois-dettes-gouvernance.md`
**Date** : 2026-12-14
**Statut** : Prêt pour implémentation (agent Act)
**Lien** : fait suite au plan `1797211279623-integration-maitresse-engines-gouvernance.md` (Phase B et C largement implémentées pour LLUX, ROOTX, CURX)

---

## Contexte

Le plan magistral d'intégration des engines (LLUX, ROOTX, CURX) à la gouvernance autopoïétique est terminé à 100 %.

État des dettes à ce jour :
- **Dette 1 (C2)** : ✅ Résolue — `generer-stratum-index.py` créé, `stratum-index.json` régénéré (189 dépôts), `strate-guard --strict` → exit 0, `index-drift-detector` → exit 0 (37 dérives orphelines supprimées).
- **Dette 2 (C1)** : ✅ Résolue — Les deux schémas P2 sont unifiés (`L0-CANON/REPO-STANDARDS/repo-identity.schema.json` identique au schéma SOT strict), 128 `REPO.yaml` corrigés (ajout additif des clés manquantes), `strate-guard --strict` → exit 0.
- **Dette 3 (script)** : ✅ Résolue — `generer-stratum-index.py` créé et fonctionnel.

Aucune de ces dettes ne bloque le fonctionnement actuel : `strate-guard --strict` → exit 0 pour LLUX/ROOTX/CURX, et le gate `pre_mutation_identity_gate.py` fonctionne sur les 3 engines.

---

## Dette 1 — C2 : index-drift-detector → exit 0 (37 dérives)

### Problème
37 dépôts dans `stratum-index.json` n'ont pas de fichier d'identité sur disque ou ont un `local_path` absent. Elles bloquent le critère `index-drift-detector → exit 0` sur l'écosystème entier. Ces dérives concernent des dépôts externes (DevTools, SKILLS, etc.), non liés aux 3 engines du plan.

### Actions
1. **Créer `generer-stratum-index.py`** dans `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\` :
   - Lit `known_repositories.yaml` et les sous-manifests `sot/L*.yaml`
   - Pour chaque dépôt, résout le chemin du fichier d'identité (`fichier_identite` ou `REPO.yaml` / `.repo-identity.yaml`)
   - Vérifie la présence de `stratum` et `version` en racine de chaque fichier d'identité
   - Génère `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` avec les champs : `name`, `repo`, `local_path`, `strate`, `stratum`, `version`, `status`, `entity_type`, `source_file`, `fichier_identite`, `conforme`, `raison`
   - Idempotent (régénération complète à chaque exécution)

2. **Exécuter `index-drift-detector --repair`** sur les 37 dérives :
   - Pour chaque dépôt avec fichier d'identité manquant : créer un `REPO.yaml` canonique (`name`, `stratum` déduit du répertoire parent, `version: "1.0.0"`, `status: active`)
   - Pour les dépôts dont le `local_path` est absent du disque : supprimer l'entrée orpheline de l'index ou les marquer en dérogation dans `corrections-appliquees.yaml`

### Critère de succès
- `index-drift-detector` → exit 0 sur l'écosystème entier
- `stratum-index.json` régénéré et cohérent avec le disque

---

## Dette 2 — C1 : Schémas P2 unifiés

### Problème
Deux schémas coexistaient :
- `L0-CANON/REPO-STANDARDS/repo-identity.schema.json` — permissif (pas de `required`, `additionalProperties: true`)
- `GOVERNANCE-HUB/sot/repo-identity.schema.json` — strict (`required`: `strate`, `stratum`, `version`, `status`, `repo`, `name`, `type`)

Résolu : les deux schémas sont désormais identiques (schéma strict SOT), et tous les `REPO.yaml` ont été corrigés pour respecter les clés requises.

### Actions
1. **Décider du schéma de référence unique** — ✅ Décidé : schéma strict SOT.
2. **Rendre `L0-CANON/REPO-STANDARDS/repo-identity.schema.json` identique au schéma SOT strict** — ✅ Fait.
3. **Mettre à jour les `REPO.yaml` non conformes** — ✅ Fait : 128 fichiers corrigés (ajout additif des clés manquantes : `name`, `stratum`, `version`, `status`, `repo`, `type`).

### Critère de succès
- Un seul fichier de schéma de référence ✅
- Les deux chemins pointent vers le même contenu ✅
- `strate-guard --strict` → exit 0 après unification ✅

---

## Dette 3 — Script `generer-stratum-index.py` absent

### Problème
Référencé par `identity-sync-citizen` (ligne 34) et `index-drift-detector --repair` (ligne 38), mais introuvable sur le disque.

### Actions
1. **Créer le script** `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\generer-stratum-index.py` (détail dans Dette 1, action 1)
2. **Tester** :
   - `generer-stratum-index.py` → régénère l'index sans erreur
   - `strate-guard --strict` → exit 0
   - `index-drift-detector` → exit 0 (après réparation des 37 dérives)

### Critère de succès
- Le script existe, est exécutable, et régénère un index cohérent

---

## Ordre d'implémentation recommandé

| Ordre | Action | Dépendance | Statut |
|-------|--------|------------|--------|
| 1 | Créer `generer-stratum-index.py` | — | ✅ Fait |
| 2 | Régénérer `stratum-index.json` via le script | 1 | ✅ Fait |
| 3 | Vérifier `strate-guard --strict` → exit 0 | 2 | ✅ Fait |
| 4 | Exécuter `index-drift-detector --repair` sur les 37 dérives | 2 | ✅ Fait |
| 5 | Unifier les schémas P2 (rendre L0-CANON identique au SOT strict) | 1, 2 | ✅ Fait |
| 6 | Vérifier `strate-guard --strict` → exit 0 après unification | 5 | ✅ Fait |

---

## Preuves matérielles attendues (fin de plan)

- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\generer-stratum-index.py` créé et exécutable ✅
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` régénéré ✅
- `strate-guard --strict` → exit 0 ✅
- `index-drift-detector` → exit 0 ✅
- `L0-CANON/REPO-STANDARDS/repo-identity.schema.json` identique au schéma SOT strict ✅

---

## Notes

- Cette dette ne concerne que la clôture à 100 % du critère C2. Les 3 engines cibles (LLUX, ROOTX, CURX) sont déjà conformes : `repo` présent dans leurs `REPO.yaml`, entrées dans `vex.yaml`, citizen VEX LLUX créé et testé (gate exit 0), hooks pre-commit/pre-push branchés.
- Les 37 dérives restantes sont pré-existantes et hors scope des 3 engines ; leur réparation ne doit pas modifier les fichiers d'identité de LLUX/ROOTX/CURX.
- Respecter la règle `explicit-path-compliance` : tous les chemins doivent être absolus et explicites.

---