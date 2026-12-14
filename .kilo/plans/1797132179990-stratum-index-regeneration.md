# Plan détaillé — ENV2 consolidée : auto-guérison autopoïétique de l'identité des dépôts (stratum-index, PRDM, schéma, drift-detector)

**Plan file :** `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797132179990-stratum-index-regeneration.md`
**Statut :** Prêt à exécuter en Act mode

## Contexte et état de vérité

Le plan de clôture précédent (régénération de `stratum-index.json` + validation `strate-guard`) est **déjà exécuté** :
- `stratum-index.json` : 189 dépôts, 189 conformes, 0 non-conforme (2026-12-13T04:07:20Z)
- `strate-guard.py` audit lecture seule : OK, exit 0

Cet index est le **socle**. Le plan détaillé ci-dessous le fait évoluer vers une **auto-guérison autopoïétique** : construire des actifs (schéma, détection de dérive, citoyen, boucle `auto-dev`) qui empêchent la dette d'identité de réapparaître, avec `auto-dev` (L2-PLATFORM) comme tissu qui s'applique à lui-même les règles qu'il impose aux autres, formalisé par un **PRDM**.

## Actifs existants à réutiliser (pas de création from scratch)

| Actif | Chemin | Rôle dans le plan |
|-------|--------|-------------------|
| `regenerate-stratum-index.py` | `L4-TOOLS/SKILLS/` | Régénération de l'index (déjà corrigé) |
| `strate-guard.py` | `GOVERNANCE-HUB/sot/` | Audit `stratum`+`version` (déjà OK en lecture seule) |
| `stratum-index.json` | `GOVERNANCE-HUB/sot/` | Index de vérité (189/189) |
| `corrections-appliquees.yaml` | `GOVERNANCE-HUB/sot/` | Registre de traçabilité des corrections |
| `stratum-index-engine` | `L4-TOOLS/SKILLS/native/gericode/` | Engine d'indexation stratum (à réutiliser) |
| `strate-stratum-version-corrector` | `L4-TOOLS/SKILLS/native/gericode/` | Correcteur `stratum`/`version` (à réutiliser) |
| `sot-registry-guardian` | `L4-TOOLS/SKILLS/native/gericode/` | Gardien du registre SOT (à réutiliser) |
| `auto-dev` (L2) | `L2-PLATFORM/auto-dev/` | Tissu autopoïétique (WAL, batch queue, métacoherence, citizens, bridges, pipelines, PRD-MOC) |
| VEX | `L3-CITIZENS/VEX/vex.yaml` | Déclaration des citizens (ex: LOOPX) |
| REPO-STANDARDS | `L0-CANON/REPO-STANDARDS/` | Référentiel normatif (workflows, designs, conventions, TOPOS) |

## Tâches détaillées et ordonnées

### T1 — Vérification de l'état de vérité (lecture seule, prérequis)

Objectif : verrouiller l'état actuel avant toute écriture.

Actions :
1. Lire `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` : confirmer `total_depots`, `conformes`, `non_conformes`, et afficher un échantillon de 3 entrées pour comprendre le schéma exact des champs (`repo`, `local_path`, `fichier_identite`, `conforme`, `stratum`, `version`, etc.)
2. Confirmer l'emplacement réel de `strate-guard.py` (hypothèse : `GOVERNANCE-HUB/sot/` ; à vérifier, pas `L4-TOOLS/CTULU/`)
3. Lire un sous-manifest `sot/*.yaml` (ex: `sot/L0-CANON.yaml`) pour comprendre la structure des entrées et le champ `file` (relatif ou absolu)
4. Confirmer l'emplacement de `regenerate-stratum-index.py` (`L4-TOOLS/SKILLS/`)

Livrable : état de vérité documenté dans le plan (à compléter par l'agent d'implémentation).

### T2 — Créer le schéma JSON Schema d'identité de dépôt

Fichier cible : `D:\DO\WEB\TOOLS\L0-CANON\REPO-STANDARDS\repo-identity.schema.json`

Contraintes :
- Clés obligatoires : `name`, `stratum`, `version`, `status`
- `stratum` : enum des 16 strates valides (L0-CANON, L1-INFRA, L2-PLATFORM, L3-CITIZENS, L4-TOOLS, L5-ARCHIVE, L6-WORK, exceptions, external)
- `version` : pattern semver `^\d+\.\d+\.\d+$`
- `status` : enum (`active`, `archived`, `dormant`)
- `deviation` : optionnel, booléen, défaut `false`
- `deviation_reason`, `deviation_expires_at` (format date-time), `deviation_reviewer`, `deviation_review_cycle` : optionnels
- Contrainte `oneOf` : soit `strate` soit `stratum` (pas les deux), `strate` = alias legacy

Règle de gouvernance : Explicit Path Compliance — chemin absolu et explicite, pas de substitution.

### T3 — Intégrer le schéma dans `strate-guard.py`

Fichier cible : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strate-guard.py`

Actions :
1. Ajouter une fonction `validate_against_schema(text, schema_path)` utilisant `jsonschema` si disponible, sinon validation manuelle sans dépendance externe
2. En mode audit (sans `--fix`) : pour chaque dépôt actif, valider le fichier d'identité contre le schéma ; signaler les écarts structurels (clés manquantes, mauvais type, mauvais enum)
3. En mode `--fix` : appliquer uniquement des ajouts additifs (`stratum`, `version` en racine), jamais de suppression ni de renommage de clés existantes
4. Conserver la liste IMMUNE (PHOTON, KG-TEST) jusqu'à décision sur les dérogations expirantes (voir T5)

Livrable : `strate-guard.py` mis à jour avec validation structurelle, code de sortie 0 si tout conforme.

### T4 — Créer `index-drift-detector.py`

Fichier cible : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\repo-identity-guard\index-drift-detector.py`

Actions :
1. Lire `stratum-index.json`
2. Pour chaque dépôt, résoudre le fichier d'identité (`.repo-identity.yaml` ou `REPO.yaml`) et vérifier `stratum` + `version` en racine
3. Comparer avec l'index : si l'index dit `conforme: true` mais le disque dit `false` (ou inversement), émettre une dérive
4. Détecter les dépôts présents sur disque mais absents de l'index (et inversement)
5. Émettre un rapport JSON des écarts
6. Code de sortie 1 si dérive détectée (bloquant en CI)
7. Optionnel : déclencher `regenerate-stratum-index.py` pour resynchroniser l'index

Livrable : `index-drift-detector.py` + `SKILL.md` documentant rôle, périmètre, commande de scan, format de rapport.

### T5 — Registre de dérogations avec expiration

Fichier cible : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\corrections-appliquees.yaml`

Actions :
1. Ajouter aux entrées de dérogation les champs : `deviation_expires_at`, `deviation_reviewer`, `deviation_review_cycle`
2. Décider du sort des dérogations « immune » actuelles (PHOTON, KG-TEST) : soit normaliser (ajouter les clés et supprimer IMMUNE), soit convertir en dérogation expirante documentée
3. Règle : une dérogation « temporaire » ne devient pas permanente par oubli

### T6 — Déclarer le citoyen `repo-identity-guard` dans VEX

Fichier cible : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml`

Actions :
1. Ajouter une entrée `repo-identity-guard` avec `stratum`, `role: identity_guardian`, `path`, `auto_start`, `restart_policy`
2. Le citoyen exécute `strate-guard` + `index-drift-detector` à intervalle régulier sur son propre périmètre

### T7 — Boucle autopoïétique sur `auto-dev` (L2-PLATFORM)

Objectif : `auto-dev` s'applique à lui-même les règles qu'il impose aux autres, puis étend à l'écosystème whitelisté.

Actions :
1. Valider le propre `REPO.yaml` de `auto-dev` contre `repo-identity.schema.json`
2. Configurer `auto-dev` (via ses pipelines existants : bridge-transport-sync, cycle_piano, etc.) pour exécuter `strate-guard` + `index-drift-detector` à intervalle régulier sur `L2-PLATFORM/auto-dev/`
3. Étendre le périmètre à un sous-ensemble whitelisté de l'écosystème (chemins absolus explicites, pas de modification hors périmètre sans droits)
4. `auto-dev` régénère son propre `stratum-index` local et le compare au disque en boucle fermée

### T8 — Formaliser le PRDM (Processus de Régulation du Développement Métier)

Fichier cible : document PRDM dans `GOVERNANCE-HUB/sot/` (ou `L0-CANON/REPO-STANDARDS/`)

Contenu :
- Objet : garantir que tout dépôt du SOT gerivdb possède une identité conforme (`stratum` + `version` en racine), détectée, corrigée et prévenue de manière autopoïétique
- Acteurs : `strate-guard`, `regenerate-stratum-index.py`, `index-drift-detector`, citoyen `repo-identity-guard`, `auto-dev`, schéma JSON Schema
- Cycle fermé : Détection → Diagnostic → Décision → Réparation → Vérification → Archivage → Boucle
- Règles de gouvernance : additif uniquement, dérogation expirante, pre-commit gate, index toujours à jour

## Critères de définition de « terminé » (étendu)

- [ ] `stratum-index.json` régénéré (réalité du disque) — déjà fait, à confirmer
- [ ] `strate-guard` retourne code de sortie 0 — déjà fait, à confirmer après intégration du schéma
- [ ] `repo-identity.schema.json` créé dans `L0-CANON/REPO-STANDARDS/` et valide
- [ ] `strate-guard.py` valide contre le schéma (validation structurelle, pas seulement `yaml.safe_load`)
- [ ] `index-drift-detector.py` créé et retourne 0 (ou signale les dérives réelles)
- [ ] `audit_non_conformes.yaml` produit si des non-conformes existent
- [ ] `corrections-appliquees.yaml` contient toutes les corrections avec `valide: true` + champs de dérogation si applicable
- [ ] Tous les fichiers `.repo-identity.yaml` / `REPO.yaml` modifiés passent `yaml.safe_load` et le schéma JSON
- [ ] Citoyen `repo-identity-guard` déclaré dans `vex.yaml`
- [ ] `auto-dev` exécute la boucle autopoïétique sur son propre périmètre
- [ ] PRDM formalisé et documenté

## Règles de gouvernance applicables

- **Explicit Path Compliance** : tous les chemins sont absolus et explicites, aucun chemin par défaut construit par l'agent
- **Shell-Only No Interactive** : les scripts PowerShell sont lancés via `cmd /c` ou directement avec `python`, jamais `pwsh -File` interactif
- **Git Atomic Commit** : un commit par livrable (schéma, détection, citoyen, PRDM, intégration strate-guard)
- **No Double Charge** : l'exécution est directe sans confirmation utilisateur (cible déjà désignée)
- **Filesystem Proof Over CLI Negative** : la conformité est vérifiée par lecture réelle des fichiers d'identité, pas par déduction CLI
- **Additif uniquement** : jamais de suppression de clés existantes dans les fichiers d'identité

## Risques et mitigations

| Risque | Niveau | Mitigation |
|--------|--------|------------|
| Sur-conception (8 assets à la fois) | Élevé | Approche incrémentale : T1→T2→T3 d'abord, puis T4+ |
| Dépendance transversale (`auto-dev` modifie hors `L2-PLATFORM/`) | Moyen | Périmètre whitelisté, chemins absolus, pas de modification hors périmètre sans droits |
| Faux positifs du drift-detector (migration légitime) | Moyen | Champ `migration_until` optionnel dans l'index pour exclure temporairement |
| Métapoïèse infinie sans livrable métier | Moyen | Lier chaque asset à une métrique (nombre de dépôts non conformes, temps de détection de dérive) |
| Dépendance `jsonschema` non disponible | Moyen | Validation manuelle fallback si `jsonschema` absent |

## Questions ouvertes (à résoudre avant l'exécution Act)

1. **État de vérité de `stratum-index.json`** : confirmer le contenu actuel (189/189 conformes ?) et montrer un échantillon de 2-3 entrées pour le schéma exact ?
2. **Emplacement réel de `strate-guard.py`** : `GOVERNANCE-HUB/sot/` ou `L4-TOOLS/CTULU/` ?
3. **Périmètre d'action de `auto-dev`** : modifier des dépôts en dehors de `L2-PLATFORM/auto-dev/` (ex: `L0-CANON/`, `L1-INFRA/`) ?
4. **Priorité** : commencer par T2 (schéma JSON Schema) ou d'abord auditer les non-conformes restants ?
5. **Validation** : `jsonschema` disponible dans l'environnement Python de `auto-dev`, ou validation manuelle sans dépendance externe ?
