# Plan — Déploiement des Skills, Citizens et Primitives pour l'écosystème

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797140135002-skills-citizens-primitives-ecosystem.md`
**Date** : 2026-12-13
**Statut** : Prêt pour implémentation (agent Act)
**Permissions requises** : écriture fichiers `.py`, `.yaml`, `.json`, `.md` dans `L4-TOOLS/SKILLS/`, `L3-CITIZENS/VEX/`, `L0-CANON/GOVERNANCE-HUB/sot/`

---

## 1. Contexte et objectif

L'écosystème dispose déjà de l'infrastructure de base :
- `strate-guard.py` (`.kilo/scripts/`) — garde-fou de conformité fichiers d'identité
- `scan-identite-depots.py` (`.kilo/scripts/`) — scan du SOT vers rapport JSON
- `generer-stratum-index.py` (`.kilo/scripts/`) — génération de `stratum-index.json`
- `appliquer-comblement-lacunes.py` (`.kilo/scripts/`) — correction additive + génération REPO.yaml
- Skill `strate-stratum-version-corrector` (`native/gericode/`) — ordre canonique `strate→stratum→version`
- Skill `index-drift-detector` (`native/gericode/repo-identity-guard/`) — dérive index ↔ disque
- Citizen VEX (`vex.yaml`) — cycle de vie des daemons résidents

**Problème** : ces pièces sont déconnectées. Il n'existe pas de boucle autopoïétique complète :
`détecter écart → corriger fichier identité → régénérer index → mettre à jour citizen VEX → surveiller en continu`.

Le plan déduit 5 skills, 3 citizens et 3 primitives pour combler ce manque.

---

## 2. Tableau récapitulatif des 11 éléments

| Couche | Élément | Action | Fichier/chemin cible |
|--------|---------|--------|----------------------|
| Skill S1 | `strate-stratum-version-corrector` | Mettre à jour | `L4-TOOLS/SKILLS/native/gericode/strate-stratum-version-corrector/` |
| Skill S2 | `index-drift-detector` | Mettre à jour (réparation auto) | `L4-TOOLS/SKILLS/native/gericode/repo-identity-guard/index-drift-detector.py` |
| Skill S3 | `skill-auto-enroller` | Mettre à jour (lien VEX) | `L4-TOOLS/SKILLS/native/gericode/skill-auto-enroller/` |
| Skill S4 | `repo-identity-guard-skill` | Créer | `L4-TOOLS/SKILLS/native/gericode/repo-identity-guard/` |
| Skill S5 | `stratum-enum-validator` | Créer | `L4-TOOLS/SKILLS/native/gericode/stratum-enum-validator/` |
| Citizen C1 | `stratum-guard-citizen` | Créer | `L3-CITIZENS/VEX/citizens/stratum-guard-citizen/` |
| Citizen C2 | `identity-sync-citizen` | Créer | `L3-CITIZENS/VEX/citizens/identity-sync-citizen/` |
| Citizen C3 | `vex-citizen-lifecycle` | Mettre à jour | `L3-CITIZENS/VEX/citizen.yaml` |
| Primitive P1 | Enum des strates canoniques | Créer | `L0-CANON/GOVERNANCE-HUB/sot/strata-enum.json` |
| Primitive P2 | Schéma JSON fichier d'identité | Créer | `L0-CANON/GOVERNANCE-HUB/sot/repo-identity.schema.json` |
| Primitive P3 | Contrat autopoïétique | Créer | `L0-CANON/GOVERNANCE-HUB/sot/autopoietic-identity-contract.md` |

---

## 3. Détail par élément

### S1 — strate-stratum-version-corrector (MISE À JOUR)

**Objectif** : étendre le skill existant pour valider l'enum des strates, le `status: active`, et le `repo` en string, en plus de l'ordre canonique actuel.

**Modifications** :
- Ajouter validation de `stratum` contre l'enum des strates (P1)
- Ajouter validation de `status` (`active` uniquement pour dépôts actifs)
- Ajouter validation de `repo` (type string, pas de dict)
- Ajouter probe P-3004, P-3005, P-3006
- Maintenir le mode HOTL (additif uniquement, pas de suppression sauf réordre)

**Fichiers** :
- `strate_stratum_version_corrector.py` (logique)
- `SKILL.md` (documentation, triggers, critères)

**Tests attendus** :
- `test_enum_stratum_valide` — rejet si stratum hors enum
- `test_status_active` — rejet si status != active pour dépôt actif
- `test_repo_string` — rejet si repo est un dict

---

### S2 — index-drift-detector (MISE À JOUR vers réparation autopoïétique)

**Objectif** : passer du mode détection pure au mode détection + réparation automatique.

**Modifications** :
- Ajouter option `--repair` pour corriger automatiquement :
  - Création de `REPO.yaml` canonique pour dépôts sans fichier d'identité
  - Suppression des entrées orphelines de l'index (dossier absent)
  - Mise à jour de `stratum-index.json` après réparation
- Intégrer `appliquer-comblement-lacunes.py` comme sous-routine de réparation
- Code de sortie 0 si réparation réussie, 1 si réparation impossible

**Fichiers** :
- `index-drift-detector.py` (logique étendue)

---

### S3 — skill-auto-enroller (MISE À JOUR vers lien VEX)

**Objectif** : connecter l'auto-enregistrement de skills au cycle de vie VEX.

**Modifications** :
- Lorsqu'un nouveau fichier d'identité est créé ou un skill promu, enregistrer automatiquement le citoyen associé dans `vex.yaml`
- Régénérer `stratum-index.json` après enregistrement
- Lien bidirectionnel : skill → citizen, citizen → skill

**Fichiers** :
- `skill_auto_enroller.py`
- `SKILL.md`

---

### S4 — repo-identity-guard-skill (CRÉATION)

**Objectif** : garde-fou préventif. Avant toute mutation sur un dépôt, vérifier que son fichier d'identité est conforme (strate, stratum, version, status, repo string).

**Fichiers à créer** :
- `repo_identity_guard.py` — CLI : `check <local_path>`, `validate <fichier>`
- `SKILL.md` — documentation, triggers (`vérifier identité`, `garde identité dépôt`)
- `tests/` — tests unitaires

**Intégration** : appelé en pre-commit / pre-push via `.githooks/`

---

### S5 — stratum-enum-validator (CRÉATION)

**Objectif** : validation autonome de l'enum des strates. Rejette toute valeur hors enum (`L0`, `L4`, `L1_CAUSALITY`, `L4-DEVTOOLS`, etc.).

**Fichiers à créer** :
- `stratum_enum_validator.py` — charge P1 (strata-enum.json), valide une valeur
- `SKILL.md` — documentation

**Enum canonique (P1)** : `L0-CANON`, `L1-INFRA`, `L2-PLATFORM`, `L3-CITIZENS`, `L4-TOOLS`, `L5-ARCHIVE`, `L6-WORK`

---

### C1 — stratum-guard-citizen (CRÉATION)

**Objectif** : citoyen VEX résident qui surveille en continu la conformité des fichiers d'identité.

**Daemon** :
- Commande : `python stratum_guard_daemon.py --interval 300`
- Lance `strate-guard.py` + `index-drift-detector.py` périodiquement
- Alerte si écart détecté (log + fichier d'alerte)

**Fichiers** :
- `L3-CITIZENS/VEX/citizens/stratum-guard-citizen/stratum_guard_daemon.py`
- `L3-CITIZENS/VEX/citizens/stratum-guard-citizen/vex.yaml` (déclaration citizen)

---

### C2 — identity-sync-citizen (CRÉATION)

**Objectif** : citoyen VEX qui propage les changements de fichier d'identité vers `stratum-index.json` et `vex.yaml`.

**Daemon** :
- Commande : `python identity_sync_daemon.py --watch-dir <racine depots>`
- Détecte création/modification de `REPO.yaml` / `.repo-identity.yaml`
- Régénère `stratum-index.json` via `generer-stratum-index.py`
- Met à jour `vex.yaml` si nouveau citizen requis

**Fichiers** :
- `L3-CITIZENS/VEX/citizens/identity-sync-citizen/identity_sync_daemon.py`
- `L3-CITIZENS/VEX/citizens/identity-sync-citizen/vex.yaml`

---

### C3 — vex-citizen-lifecycle (MISE À JOUR)

**Objectif** : déclarer les nouveaux citizens C1, C2 et les skills S1-S5 dans le cycle de vie VEX.

**Fichier** : `L3-CITIZENS/VEX/citizen.yaml`

**Ajouts** :
- Entrée `stratum-guard` avec daemon périodique
- Entrée `identity-sync` avec daemon de surveillance
- Dépendances vers skills S1, S2, S4, S5

---

### P1 — Enum des strates canoniques (CRÉATION)

**Fichier** : `L0-CANON/GOVERNANCE-HUB/sot/strata-enum.json`

```json
{
  "strates": [
    "L0-CANON", "L1-INFRA", "L2-PLATFORM", "L3-CITIZENS",
    "L4-TOOLS", "L5-ARCHIVE", "L6-WORK"
  ],
  "generated_at_utc": "...",
  "source": "SOT known_repositories.yaml + sous-manifests sot/"
}
```

Utilisé par S1, S5, strate-guard.py.

---

### P2 — Schéma JSON fichier d'identité (CRÉATION)

**Fichier** : `L0-CANON/GOVERNANCE-HUB/sot/repo-identity.schema.json`

Schema JSON Schema validant :
- `strate` : string, dans l'enum P1
- `stratum` : string, dans l'enum P1
- `version` : string, format semver
- `status` : string, `active` ou `dormant` ou `archived`
- `repo` : string (pas de dict)
- `name` : string
- `type` : string

Utilisé par S4, strate-guard.py (mode strict).

---

### P3 — Contrat autopoïétique identity↔index↔VEX (CRÉATION)

**Fichier** : `L0-CANON/GOVERNANCE-HUB/sot/autopoietic-identity-contract.md`

Déclare le flux :
1. Fichier d'identité créé/modifié sur disque
2. `identity-sync-citizen` détecte le changement
3. `stratum-index.json` régénéré via `generer-stratum-index.py`
4. `vex.yaml` mis à jour si nouveau citizen
5. `strate-guard.py` valide la conformité globale
6. Boucle fermée : détection → correction → régénération → enregistrement → surveillance

---

## 4. Ordre d'implémentation (séquentiel)

| Ordre | Élément | Dépendance |
|-------|---------|------------|
| 1 | P1 (strata-enum.json) | — |
| 2 | P2 (repo-identity.schema.json) | P1 |
| 3 | P3 (contrat autopoïétique) | P1, P2 |
| 4 | S5 (stratum-enum-validator) | P1 |
| 5 | S1 (mise à jour corrector) | P1, P2 |
| 6 | S4 (repo-identity-guard) | P1, P2, P3 |
| 7 | S2 (mise à jour drift-detector) | P1, P2 |
| 8 | S3 (mise à jour auto-enroller) | P3 |
| 9 | C1 (stratum-guard-citizen) | S1, S2 |
| 10 | C2 (identity-sync-citizen) | S2, S3 |
| 11 | C3 (mise à jour vex-citizen-lifecycle) | C1, C2 |

---

## 5. Critères de validation (exit 0 requis)

Après implémentation complète :

1. **strate-guard** : `python strate-guard.py` → exit 0, tous les dépôts actifs conformes
2. **strate-guard --strict** : exit 0 (aucune dérogation non documentée)
3. **index-drift-detector** : `python index-drift-detector.py` → exit 0, 0 dérive
4. **stratum-enum-validator** : validation de toutes les 189 entrées de `stratum-index.json` → 0 rejet
5. **repo-identity-guard** : `check` sur un échantillon de dépôts → tous conformes
6. **VEX** : `citizen.yaml` contient C1, C2 avec daemons déclarés
7. **Boucle autopoïétique** : modification d'un REPO.yaml → régénération index → mise à jour VEX (test manuel)

---

## 6. Risques et atténuation

| Risque | Atténuation |
|--------|-------------|
| Régression sur les 13 fichiers déjà corrigés | Sauvegarde `.bak` avant chaque modification (mode HOTL) |
| Conflit entre `strate` et `stratum` dans SOT | P1 et S1 imposent l'égalité `strate == stratum` canonique |
| Citizen VEX en double | C3 vérifie l'absence d'entrée existante avant ajout |
| `index-drift-detector` en mode réparation supprime par erreur | Option `--dry-run` par défaut, `--repair` explicite requis |

---

## 7. Preuves matérielles attendues

- `strata-enum.json` créé et valide (JSON parsable)
- `repo-identity.schema.json` créé et valide (JSON Schema draft-07)
- `autopoietic-identity-contract.md` créé avec le flux documenté
- 5 skills avec `SKILL.md` conforme (frontmatter YAML, triggers, critères, probes)
- 2 citizens avec `vex.yaml` et daemon Python
- `citizen.yaml` VEX mis à jour avec C1, C2
- `strate-guard` exit 0
- `index-drift-detector` exit 0

---

Fin du plan. Cet objet est prêt pour implémentation par un agent Act. Le plan est sauvegardé à :

`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797140135002-skills-citizens-primitives-ecosystem.md`