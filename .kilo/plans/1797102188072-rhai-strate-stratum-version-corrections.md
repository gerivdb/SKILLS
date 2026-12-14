# Plan — Corrections strate/stratum/version (L0 à L6) — Version de clôture révisée

**Plan file:** `.kilo\plans\1797102188072-rhai-strate-stratum-version-corrections.md`
**Status:** Implementation-ready (architectural, closable)
**IntentHash:** (n/a — operational maintenance, no ADR change)

---

## 0. Clarification fondamentale : `strate` ≡ `stratum`

À la lumière de la revue critique, `strate`, `stratum` et `strata` désignent le **même concept** (stratum de l'écosystème). Le canonical order `strate → stratum → version` devient donc **redondant** : avoir les deux clés côte à côte dans un même fichier est une duplication, pas une erreur.

Le bloc pertinent par fichier d'identité est plutôt :

```
strate: <Lx>      OU   stratum: <Lx>      OU   strata: <Lx>
version: "x.y.z"
```

**Une seule clé parmi `strate`/`stratum`/`strata` suffit ; `version` est la clé qui manque vraiment.**

**Recommandation clé canonique :** `stratum` (terme anglais standard, déjà majoritaire dans les REPO.yaml conformes). `strate` et `strata` acceptés en alias/legacy.

---

## 1. Contexte & objectif

Série d'édits séquentiels pour normaliser les blocs YAML `strate`/`stratum`/`version` (ou ajouter les clés manquantes) dans l'ordre canonique sur les dépôts RHAI et l'écosystème gerivdb, strates L0 à L6. Phase L3 à L6 déjà implémentée (LOOPX, N243, KG-CAUSAL, JEVX).

**Objectif architectural :** converger vers un schéma d'identité unique par dépôt (`stratum` + `version`), éliminer les redondances `strate`+`stratum` en double, et outiller l'écosystème pour ne plus dépendre de recherches glob vastes.

Règle HOTL : actions additives uniquement, pas de suppression de lignes existantes sauf déduplication `strate`+`stratum` (option a) ou réordre.

---

## 2. État actuel (constat de terrain, réévalué)

### Déjà fait (validé YAML)
- `known_repositories.yaml` : 9 entrées `sub_manifests` avec `stratum` + `version` ajoutés
- `sot\L0-CANON.yaml` : entrée TALEX réordonnée + `version` ajouté
- LOOPX, N243, KG-CAUSAL, JEVX (phase L3/L6 déjà faite)

### Corrections manuelles effectuées (14 fichiers, tous `yaml.safe_load` OK)

| # | Dépôt | Fichier | Action |
|---|-------|---------|--------|
| 1 | NEXUS | L0-CANON/REPO.yaml | ajouté `strate` + `version` |
| 2 | KIX | L2-PLATFORM/REPO.yaml | dédoublonné `stratum`, réordonné `version` |
| 3 | KORX | L4-TOOLS/REPO.yaml | ajouté `strate` + `version` |
| 4 | SPIDX | L4-TOOLS/REPO.yaml | ajouté `strate` + `version` |
| 5 | CTULU | L4-TOOLS/REPO.yaml | ajouté `strate` + `version` |
| 6 | OBS | L4-TOOLS/REPO.yaml | ajouté `stratum` + `version` |
| 7 | TALEX | L4-TOOLS/REPO.yaml | ajouté `stratum` + `version` |
| 8 | UNKERNEL-X | L4-TOOLS/REPO.yaml | ajouté `stratum` + `version` |
| 9 | REPO-STANDARDS | L4-TOOLS/REPO.yaml | ajouté `stratum` + `version` |
| 10 | REPO-STANDARDS | L4-TOOLS/.repo-identity.yaml | ajouté `stratum` + `version` |
| 11 | FLEX | L4-TOOLS/REPO.yaml | déplacé `version` après `stratum` |
| 12 | FLEX-wt-wazaa | L4-TOOLS/REPO.yaml | déplacé `version` après `stratum` |
| — | unified-design, LORX, lorx-memory-wt, VEX, BUZZ-X, WAZAA, DEEP-X, WISPX | REPO.yaml | déjà conformes (aucune action) |

### Outils structurants créés (présents, compilables)

- `stratum-index-engine` : `L4-TOOLS/SKILLS/native/gericode/stratum-index-engine/` (SKILL.md + `stratum_index_engine.py`)
- `mcp-filesystem-server` : `.../mcp-filesystem-server/` (SKILL.md + `mcp_server.py`, merge dans `C:\DevTools\.mcp.json`)
- `strate-stratum-version-corrector` : `.../strate-stratum-version-corrector/` (SKILL.md + `strate_stratum_version_corrector.py`, dry_run validé)

### Alignement transversal

- `vex.yaml` : citizen `mcp-filesystem` déclaré (stratum L4-TOOLS)
- `mcp-guardian SKILL.md` : chemins corrigés (`C:\DevTools\.mcp.json`), probes/critères filesystem ajoutés

---

## 3. Problématiques restantes — réévaluées avec `strate ≡ stratum`

### 3.1 Schémas différents (4 cas)

| Dépôt | Fichier | État actuel | Verdict (`strate ≡ stratum`) | Action |
|-------|---------|-------------|------------------------------|--------|
| **CTULU** | `.repo-identity.yaml` | `strata: L2`, `version: "2.0.0"`, pas de `stratum` | ✅ Déjà conforme (`strata` = `stratum`) | Aucune (optionnel : ajouter `stratum` en alias) |
| **CTULU** | `REPO.yaml` | `strate` + `stratum` + `version` (les 3) | ⚠️ Redondant (`strate` et `stratum` en double) | Optionnel : déduplication |
| **INFX** | `REPO.yaml` | Registre enveloppant `repos: INFX: {...}`, pas de clés | ❌ Manquant | Ajouter `stratum` + `version` |
| **KALA** | `REPO.yaml` | `layer: L4-DevTools`, `version: 0.1.0`, pas de `strate`/`stratum` | ⚠️ `layer` = `stratum` ? à confirmer | Ajouter `stratum` si `layer` ne compte pas |
| **TRIX** | `.repo-identity.yaml` | Aucun des trois champs | ❌ Manquant | Ajouter `stratum` + `version` |

### 3.2 Aucun fichier d'identité à la racine (5 cas)

| Dépôt | Emplacement | Constat | Action |
|-------|-------------|---------|--------|
| RHAI | `L0-CANON\RHAI\` | Seul `proof_registration_20261212.json` | Créer `REPO.yaml` |
| BOINC-LLM-P2P | `L1-INFRA\BOINC-LLM-P2P\` | Aucun fichier d'identité | Créer `REPO.yaml` |
| DAX | `L1-INFRA\DAX\` | Aucun fichier d'identité | Créer `REPO.yaml` |
| KIVA | `L1-INFRA\KIVA\` / `KIVA-CLI\` | Aucun fichier d'identité | Créer `REPO.yaml` |
| QUANTX | `L2-PLATFORM\QUANTX\` | Aucun fichier d'identité | Créer `REPO.yaml` |

### 3.3 Index résiduel (à recalculer)

Avec `strate ≡ stratum`, le chiffre de 57 "missing stratum" est surestimé (ceux qui n'ont que `strate` ou `strata` ne manquent de rien). Les vrais manquants sont :
- Repos sans **aucun** de `strate` / `stratum` / `strata`
- Repos sans `version` (ce chiffre de 59 reste valide)

Le `stratum-index-engine` doit être régénéré pour traiter les trois clés comme équivalents.

---

## 4. Plan de clôture (5 phases)

### Phase 1 — Clarifier le schéma cible (décision requise)

Choisir une clé canonique parmi `strate` / `stratum` / `strata`.

**Recommandation :** Option A — `stratum` comme clé canonique, `strate` et `strata` acceptés en alias/legacy.

**Décision du correcteur :**
- **(a)** Fusionner `strate` + `stratum` en une seule quand les deux sont présents (déduplication), ou
- **(b)** Accepter indifféremment l'un ou l'autre sans jamais supprimer.

→ Recommandé : **Option (a)** pour la déduplication quand les deux sont présentes, **Option (b)** sinon (jamais de suppression à l'aveugle).

---

### Phase 2 — Traiter les 4 schémas différents

| Dépôt | Fichier | Action proposée |
|-------|---------|-----------------|
| CTULU | `.repo-identity.yaml` | Aucune (déjà conforme). Optionnel : ajouter `stratum: L4-TOOLS` en alias de `strata: L2`. |
| CTULU | `REPO.yaml` | Optionnel : dédupliquer `strate`/`stratum` (garder un seul). |
| INFX | `REPO.yaml` | Ajouter `stratum: <Lx>` + `version: "x.y.z"` au niveau d'identité approprié. |
| KALA | `REPO.yaml` | Confirmer si `layer: L4-DevTools` = `stratum`. Sinon ajouter `stratum: L4-DEVTOOLS`. Garder `version: 0.1.0`. |
| TRIX | `.repo-identity.yaml` | Ajouter `stratum: <Lx>` + `version: "x.y.z"`. |

**Validation Phase 2 :** `yaml.safe_load` OK + chaque fichier a au moins une clé `strate`/`stratum`/`strata` et `version`.

---

### Phase 3 — Créer les fichiers d'identité manquants (5 cas)

Template révisé (à adapter par dépôt) :

```yaml
name: <NOM>
stratum: <Lx-STRATE>
version: "1.0.0"
status: active
description: <description courte>
```

| Dépôt | Fichier cible | Strate |
|-------|---------------|--------|
| RHAI | `L0-CANON\RHAI\REPO.yaml` | `L0-CANON` |
| BOINC-LLM-P2P | `L1-INFRA\BOINC-LLM-P2P\REPO.yaml` | `L1-INFRA` |
| DAX | `L1-INFRA\DAX\REPO.yaml` | `L1-INFRA` |
| KIVA | `L1-INFRA\KIVA\REPO.yaml` | `L1-INFRA` |
| QUANTX | `L2-PLATFORM\QUANTX\REPO.yaml` | `L2-PLATFORM` |

**Validation Phase 3 :** chaque nouveau fichier passe `yaml.safe_load` et contient `stratum` (ou `strate`/`strata`) + `version`.

---

### Phase 4 — Recalcul de l'index résiduel

1. Régénérer `stratum-index.json` avec `stratum-index-engine` en traitant `strate`/`stratum`/`strata` comme équivalents.
2. Exporter la liste des vrais manquants (sans aucune clé stratum-like, ou sans `version`).
3. Pour chaque candidat : revue HITL → décision (corriger / ignorer / dérogation documentée) → application additive uniquement.
4. Tenir un registre de décisions (`corrections-appliquees.yaml` ou similaire) pour traçabilité.

**Règle de sécurité :** si aucune clé `strate`/`stratum`/`strata` n'est présente et non déductible → stopper et demander précision.

---

### Phase 5 — Validation globale et clôture (Definition of Done)

- [ ] Chaque dépôt a au moins une clé parmi `strate` / `stratum` / `strata`
- [ ] Chaque dépôt a `version`
- [ ] `strate` et `stratum` ne sont pas obligatoirement tous les deux présents (un seul suffit)
- [ ] Tous les fichiers modifiés/passés en revue passent `yaml.safe_load`
- [ ] `stratum-index.json` regénéré : 0 `missing stratum` (au sens strict), 0 `missing version`
- [ ] Les 3 outils `.py` sont présents, compilables (`py_compile`), et documentés (SKILL.md)
- [ ] Registre des décisions de la Phase 4 archivé

---

## 5. Templates et commandes de validation

**Commande de validation YAML :**
```powershell
python -c "import yaml,sys; [yaml.safe_load(open(f, encoding='utf-8')) for f in sys.argv[1:]]" <fichier1> <fichier2> ...
```

**Commande de vérification de la présence d'une clé stratum-like (PowerShell) :**
```powershell
Select-String -Pattern '^(strate|stratum|strata|version):' <fichier> | Select-Object -ExpandProperty Line
```

**Compilation des outils Python :**
```powershell
python -m py_compile <fichier.py>
```

---

## 6. Règles de contrainte

- Un seul fichier édité à la fois ; lecture du bloc exact (fichier + lignes) avant chaque edit.
- Pas de modification à l'aveugle : si aucune clé `strate`/`stratum`/`strata` n'est trouvée et qu'elle n'est pas déductible, arrêter et demander précision.
- Validation YAML après chaque edit : `python -c "import yaml; yaml.safe_load(open(<fichier>))"`.
- Mode HOTL : actions additives uniquement, pas de suppression de lignes existantes sauf déduplication `strate`+`stratum` quand les deux sont présentes (Option a).
- Une clé parmi `strate`/`stratum`/`strata` suffit ; `version` est obligatoire.

---

## 7. Rollback

- Aucun rollback automatique. En cas d'erreur, restaurer depuis git (`git checkout -- <fichier>`) ou depuis une sauvegarde manuelle avant edit.
- Le `stratum-index.json` peut être régénéré à tout moment par `stratum-index-engine` (idempotent).
- Le `C:\DevTools\.mcp.json` a été sauvegardé (`.mcp.json.bak.*`) avant modification.

---

## 8. Références

- `vex.yaml` : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml`
- `mcp-guardian` : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\mcp-guardian\SKILL.md`
- `known_repositories.yaml` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml`
- `stratum-index.json` (cible) : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`
- Outils : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\stratum-index-engine\`, `mcp-filesystem-server\`, `strate-stratum-version-corrector\`
- Règle HOTL : `C:\Users\GG\.kilocode\rules\hotl-execution-guardrails.md`
- Règle explicit-path-compliance : `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`

---

## 9. Décision en attente (HITL)

**Clé canonique :** valider que `stratum` est la clé canonique (Option A) avec `strate`/`strata` en alias, et que le correcteur applique l'option (a) (déduplication quand les deux sont présentes) sans suppression à l'aveugle.

Une fois cette décision confirmée, le plan est prêt pour passage en Act mode.
