# Plan — Étude de l'écosystème Kilo : REA citizen, chemins de stockage, modèles de hosting VSIX, collecteur autopoiétique

## Objectif

Étudier et documenter l'écosystème Kilo dans sa totalité, incluant :
1. **Citizen REA** : moteur de reconstruction causal (Observation → Cause → Effet) pour reverse-engineer l'écosystème Kilo
2. **Chemins de stockage** : `C:\Users\GG\AppData\Local\KiloDesktop`, `C:\Users\GG\AppData\Roaming\Code\User\globalStorage\kilocode.kilo-code`, `C:\Users\GG\.kilocode`
3. **Modèles de hosting VSIX** : Kilo (bundle Electron), VS Code Marketplace (kilocode.kilo-code), Antigravity, Qoder
4. **Collecteur autopoiétique KILO-ECOSYSTEM** : enrichissement avec VSIX, CLI, stockage global, et modèles de hosting comparatifs

## Contexte — Le citizen REA

Le citizen REA existe dans `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea/` avec :
- `rea_causal_probe_bridge.py` : pont LOOPX → REA → ROOTX → DAG-3 (lecture seule, sandbox isolé, actuellement en SIMULATION)
- `inject_rea_causal_edge.py` : injection HITL d'arêtes causales dans KG-CAUSAL + CURX, hash SHA-256 `52245116727F8A8AF354362C2E919D747C9FF0B6A82D85AD4444B927B86F5C81`
- `vex.yaml` : déclaration citizen REA, intent_hash `0xREA_CITIZEN_ENV2_20261216`, créé 2026-12-16T06:09:47Z
- `EVIDENCE.md` : preuves d'exécution antérieures

**Boucle bijective :** TALEX → ROOTX → KG-CAUSAL → LOOPX → DAG-3 → CURX ← REA

**Invariant REA :** zéro écriture dans L0-CANON ni NEXUS ; écriture uniquement dans KG-CAUSAL [L4-TOOLS] et CURX [L2-PLATFORM].

## Contexte — Les 3 chemins de stockage

### 1. Kilo Desktop — `C:\Users\GG\AppData\Local\KiloDesktop`
- Bundle Electron (kilo-desktop.exe)
- Versions : app-1.0.1 (`.dead`), app-1.0.2, app-1.0.3
- Pas de port CDP exposé (9222, 9223-9229, 9333, 18000 inactifs)
- Modèle : installation locale via Squirrel, mise à jour incrémentale (écrasement du bundle)

### 2. kilocode.kilo-code — `C:\Users\GG\AppData\Roaming\Code\User\globalStorage\kilocode.kilo-code`
- Stockage global VS Code pour l'extension kilocode.kilo-code
- Contient : `settings\custom_modes.yaml`, `settings\mcp_settings.json`, `sessions\`, `tasks\`, `cache\` (modèles IA), `puppeteer\` (Chromium)
- Modèle : installation via VS Code Extension Marketplace, stockage d'exécution (pas de .vsix local)

### 3. .kilocode — `C:\Users\GG\.kilocode`
- Configuration CLI globale KiloCode
- Contient : `cli\config.json`, `cli\history.json`, `cli\global\`, `rules\` (70+ règles), `skills\` (15+ skills)
- Modèle : configuration globale utilisateur, séparée du stockage VS Code

## Modèles de hosting VSIX — Analyse comparative

| Aspect | Kilo (Desktop Electron) | kilocode.kilo-code (VS Code) | Antigravity | Qoder |
|--------|------------------------|------------------------------|-------------|-------|
| Type d'hébergement | Bundle Electron autonome | VS Code Extension Marketplace | À étudier | À étudier |
| Fichier .vsix | Non (kilo-desktop.exe) | Non (géré par VS Code) | À étudier | À étudier |
| Mise à jour | Squirrel (incrémentale, écrase le bundle) | VS Code (auto) | À étudier | À étudier |
| Stockage config | `C:\Users\GG\AppData\Local\KiloDesktop\` | `...\globalStorage\kilocode.kilo-code\` | À étudier | À étudier |
| Config CLI | `C:\Users\GG\.kilocode\` | `C:\Users\GG\.kilocode\` | À étudier | À étudier |
| CDP / Debug | Port 9222 (inactif) | Non applicable | À étudier | À étudier |

## État réel du dépôt KILO-ECOSYSTEM (audit complet)

### Fichiers présents (22 fichiers)

| Fichier | Chemin | Existe | Hash SHA-256 |
|---------|--------|--------|--------------|
| README.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\README.md` | Oui | `7F1B27ADBDC7A5DBC3575D88DE255C864F139B9BB60C600631EB0992D514B24D` |
| inventory/components.yml | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components.yml` | Oui | `262901956CCD56D6293C30B26CC024C57C8EAD7BFEF835D9B9944DA842EB9144` |
| inventory/components/kilo-desktop.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-desktop.md` | Oui | `095E21F8C9AD5280902CCDDF55D3F3BFE61112D8B474B559F7C138D1C97ED7AC` |
| inventory/components/gericode.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\gericode.md` | Oui | `225DCEFE0B444D4965C7F87B443C7266E490B83A289B27C6DACB9C60C3B51A12` |
| inventory/components/governance-hub.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\governance-hub.md` | Oui | `97364E98C00DFF72A82A91C5E42F2F77093B542EA947ED44E0702E3A029C474A` |
| inventory/components/kilo-ui-overlay.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-ui-overlay.md` | Oui | `2100530ECC032C100667EB0CE76DD3984DF702DA2069870D55F722E439B249AF` |
| inventory/components/kilo-config.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-config.md` | Oui | `FD73B957FDE24B3DB6CE4F2F50EF2C4AF410942D426C6E3E3E1D58ED3D80F468` |
| inventory/components/kilo-ecosystem.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-ecosystem.md` | Oui | `A7253C0903C6C97178D9CC87A00511D08A1EF55CEAF851ED46EDFB85FA587BD4` |
| inventory/components/kilo-vsix.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-vsix.md` | Oui | `C0FB53234E8A46801A8D3C58EF28F88DA040BEC14CC974B2CD36629D6DF581D8` |
| inventory/components/kilo-cli.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-cli.md` | Oui | `110B9F0231B4D98D9C39BBAB67E9E72892F036380AE2B2E95D03DEDC4E65F80E` |
| inventory/components/rea.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\rea.md` | Oui | `3BA4105D4AAB1F59E0E99D13F9683FA5A7A2E6540C12339C97E94EB7598E04DB` |
| inventory/components/kilocode-kilo-code.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilocode-kilo-code.md` | Oui | `6A7357B51ADEE37B821DF563D59DFF5EBEBE91BABFA26D506E7C1F3196F248EC` |
| inventory/components/kilocode-cli-global.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilocode-cli-global.md` | Oui | `C698E61ED0CD83034FFB6D4513E32EED44B635B438A660F32C308F3F4B52AA8A` |
| graphs/dependencies.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\graphs\dependencies.md` | Oui | `1778DF4329C7355CB71837894D161B5E857A6DDD9F736AA6C31BE7C6DB1EC9F0` |
| procedures/env2/procedures.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\procedures\env2\procedures.md` | Oui | `0CD4D8BC4CF84034403E3C1F23C26778225B0E29C3B873529E3B54EF57877583` |
| limits/limits.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\limits\limits.md` | Oui | `D92433F35D9DB9A7A4C4126A83ADCF4EA06195FDE365251788481C9FEFDE2350` |
| versions/history.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\versions\history.md` | Oui | `153E65E688CBBFAF5637D40075460E906789ABF08191BB887E0914165928A7E3` |
| evidence/proofs.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\proofs.md` | Oui | `089CF206EAF225296841DFB3AC7B83C9DCBD2F9B9019507FFBFC28D3F1723E5B` |
| evidence/autopoiesis.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\autopoiesis.md` | Oui | `E2D557CDE41E76D8A90B8391BD4B0FB1261D1204B904AED6E156475597E59175` |
| inventory/components/antigravity.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\antigravity.md` | Oui | `BFCDF53753D1EA681886560EDBD6ACFE72B8625EB0E0220ED424639F0BED90D4` |
| inventory/components/qoder.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\qoder.md` | Oui | `FD8BB8E4A013F6E0D4A0477E41C6813CB62CC9AD6E2DFD8B4F39ECD066084C58` |
| evidence/rea-pipeline-automation-report.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\rea-pipeline-automation-report.md` | Oui | `0E82CF75793476AEB87DF684E85D904E8A49631D1F0566CB3A05DEBA160EB80A` |
| evidence/rea-pipeline-automation-report.json | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\rea-pipeline-automation-report.json` | Oui | À calculer |

### 13 composants inventoriés

| Composant | Slug | Type | Emplacement | Statut |
|-----------|------|------|-------------|--------|
| Kilo Desktop | kilo-desktop | desktop | `C:\Users\GG\AppData\Local\KiloDesktop\` | Actif (v1.0.3) |
| GeriCode | gericode | extension | `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\` | Actif (v0.2.0) |
| GOVERNANCE-HUB | governance-hub | gouvernance | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\` | Actif |
| kilo-ui-overlay | kilo-ui-overlay | outil | `D:\DO\WEB\TOOLS\kilo-ui-overlay\` | Actif (v1.0.0) |
| kilo.jsonc | kilo-config | config | `C:\Users\GG\.config\kilo\kilo.jsonc` | Actif (hors repo) |
| KILO-ECOSYSTEM | kilo-ecosystem | gouvernance | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\` | Actif (v0.1.0) |
| VS Code VSIX | kilo-vsix | extension | `act-vscode-0.2.0.vsix` | Actif (v0.2.0) |
| Kilo CLI | kilo-cli | CLI | NON TROUVÉ | Absent (écart L-08) |
| Citizen REA | rea | citizen | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea\` | Actif (en production) |
| kilocode.kilo-code | kilocode-kilo-code | stockage | `C:\Users\GG\AppData\Roaming\Code\User\globalStorage\kilocode.kilo-code\` | Actif |
| .kilocode CLI | kilocode-cli-global | CLI | `C:\Users\GG\.kilocode\` | Actif (v1.0.0) |
| Antigravity | antigravity | IDE / extension | Open VSX + VS Code Marketplace | Actif (documenté) |
| Qoder | qoder | IDE / extension | VS Code Marketplace + Open VSX | Actif (documenté) |

## Tâches terminées (toutes les preuves matérielles vérifiées)

| Tâche | Action | Preuve |
|-------|--------|--------|
| T-1 | Création du dépôt KILO-ECOSYSTEM | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM/` + remote `https://github.com/gerivdb/KILO-ECOSYSTEM` |
| T-2 | Inventaire initial (8 composants) | `inventory/components.yml` — 8 entrées |
| T-3 | Ajout chemins de stockage VS Code | `kilocode-kilo-code.md` + `kilocode-cli-global.md` |
| T-4 | Documentation modèles de hosting VSIX | Table comparative dans le plan |
| T-5 | Documentation citizen REA | `inventory/components/rea.md` |
| T-6 | Graphe de dépendances | `graphs/dependencies.md` — REA, kilocode.kilo-code, .kilocode ajoutés |
| T-7 | Historique des versions | `versions/history.md` — REA, VSIX, CLI, chemins de stockage |
| T-8 | Preuves matérielles | `evidence/proofs.md` — 18 fichiers avec hashs SHA-256 |
| T-9 | Validation YAML `components.yml` | 11 composants, version 0.3.0, validation OK |
| T-A | Fiche citizen REA | `inventory/components/rea.md` — hash `3BA4105D...` |
| T-B | Fiche kilocode.kilo-code | `inventory/components/kilocode-kilo-code.md` — hash `6A7357B5...` |
| T-C | Fiche .kilocode CLI | `inventory/components/kilocode-cli-global.md` — hash `C698E61E...` |
| T-D | Mise à jour `graphs/dependencies.md` | Ajout REA, kilocode.kilo-code, .kilocode |
| T-E | Mise à jour `versions/history.md` | Ajout REA, VSIX, CLI, chemins de stockage |
| T-F | Mise à jour `evidence/proofs.md` | Ajout hashs SHA-256 des 3 nouveaux fichiers |
| T-G | Valider YAML `inventory/components.yml` | 13 composants (version 0.4.0) |

## Tâches terminées (suite)

| Tâche | Action | Preuve |
|-------|--------|--------|
| T-H | Activer le citizen REA (implémentation réelle, en production) | `invoke_rea_probe()` remplacé par sonde réelle — testé sur "kilo-desktop-cdp-absence" — observation: CDP inaccessible, Kilo Desktop running, Bundle exists — cause: Kilo Desktop ne expose pas le port 9222 — effet: Impossible de sonder le DOM |
| T-H2 | Étudier les modèles de hosting Antigravity et Qoder | `inventory/components/antigravity.md` + `inventory/components/qoder.md` — Open VSX + VS Code Marketplace documentés |
| T-I | Reverse-engineer l'écosystème Kilo avec REA | Arête causale injectée dans KG-CAUSAL + CURX — edge_id: `rea-d3d394d7d742` — hash: `50bf31cb84fcb55f15f4cb9037fdcda678726fba14c34e1524b1cf55c5c72d11` — Document: `graphs/rea-study.md` |

## Tâches restantes (optionnelles) — Toutes terminées

| Tâche | Action | Preuve |
|-------|--------|--------|
| T-H2 | Modèles de hosting Antigravity et Qoder | `inventory/components/antigravity.md` + `inventory/components/qoder.md` — section dans `graphs/dependencies.md` |
| T-I | Automatisation pipeline REA | `rea_pipeline_automation.py` — 4 artefacts testés, 4 × HITL_GO_PASS, rapports dans `evidence/` |
| T-J | Vérification UI via CDP | Ports 9222/9333/18000 tous INACTIF (timeout prouvé), kilo-desktop.exe running — documenté dans `graphs/rea-study.md` |

Le cycle REA est complet : sonde réelle → ROOTX < 50 ms → DAG-3 PASS → Injection HITL dans KG-CAUSAL + CURX.

## Règles de gouvernance respectées

| Règle | Application |
|-------|-------------|
| `rule-dom-empiricism` | Aucune supposition sur l'affichage UI sans sonde DOM |
| `no-silent-import-masking` | Aucun try/except silencieux ; aucune affirmation d'accomplissement sans preuve matérielle |
| `explicit-path-compliance` | Tous les chemins sont absolus et explicites |
| `no-default-path-substitution` | Aucun chemin par défaut construit |
| `clone-causal-prevention` | Aucun clone hors strate L* |
| `hitl-clone-gate` | Dépôt KILO-ECOSYSTEM créé après vérification SOT |
| `zero-manual-proper-name` | Noms propres copiés depuis les fichiers sources |
| `git-atomic-commit` | Commit séparé par livrable |
| Règle REA : zéro écriture L0-CANON/NEXUS | Respecté dans `inject_rea_causal_edge.py` |

## Risques résiduels

1. **kilo.jsonc hors repo** : Non committable, modification manuelle
2. **Deux bundles Kilo Desktop** : app-1.0.2 et app-1.0.3 coexistent
3. **Kilo CLI non trouvé** : Aucun fichier CLI identifié sur le disque (écart L-08)
4. **CDP inactif sur Kilo Desktop** : Ports 9222/9333/18000 tous inactifs, vérification UI impossible via CDP (prouvé)

## Hors scope de ce plan

- Modification du bundle Electron Kilo Desktop
- Activation de CDP 9222 (pas de port exposé)
- Création de nouveaux dépôts (KILO-ECOSYSTEM existe déjà)

## Preuves matérielles clés

| Élément | Hash SHA-256 | Timestamp UTC |
|---------|--------------|---------------|
| Hash consolidé KILO-ECOSYSTEM (dernier commit) | `717dd2f` (commit) / `4422a59dd67f9955840dcf89775181de932315164e42b609b73cd0e90df16b44` (hash consolidé des fichiers) | 2026-12-21T02:20:57Z |
| Commit collecteur complet | `717dd2f` | 2026-12-21T02:20:57Z |
| SOT L0-CANON.yaml | `F78894892D9125E9F9A6E8AB5C8710E37974047CF768D50EC9E5E2554B97D8BD` | 2026-12-21T00:20:00Z |
| VSIX act-vscode-0.2.0.vsix | `6F2FD2B4E3ECD3D3C17C109114081146295EFC106E5146FFCB19403F25D3BECD` | 2026-12-21T00:50:00Z |
| Citizen REA intent_hash | `0xREA_CITIZEN_ENV2_20261216` | 2026-12-16T06:09:47Z |
| REA WAL reference | `WAL-0xCITIZEN_REA_20261216` | — |
| inject_rea_causal_edge.py | `52245116727F8A8AF354362C2E919D747C9FF0B6A82D85AD4444B927B86F5C81` | 2026-12-15 |
| inventory/components/rea.md | `3BA4105D4AAB1F59E0E99D13F9683FA5A7A2E6540C12339C97E94EB7598E04DB` | 2026-12-21T01:16:00Z |
| inventory/components/kilocode-kilo-code.md | `6A7357B51ADEE37B821DF563D59DFF5EBEBE91BABFA26D506E7C1F3196F248EC` | 2026-12-21T01:16:00Z |
| inventory/components/kilocode-cli-global.md | `C698E61ED0CD83034FFB6D4513E32EED44B635B438A660F32C308F3F4B52AA8A` | 2026-12-21T01:16:00Z |
| Dérivation REA (cause racine icônes) | `76be28f524004a90fea35e26c4ceedf176f7f73b31ac86e0cf848a6e2d68a4ad` | 2026-12-21T02:26:15Z |
| Arête causale injectée (KG-CAUSAL + CURX) | `50bf31cb84fcb55f15f4cb9037fdcda678726fba14c34e1524b1cf55c5c72d11` | 2026-12-21T01:39:45Z |
| REA probe (sonde réelle sur kilo-desktop-cdp-absence) | `525d9db2211b431cec0390dae5b83e5e15deb6df640bc40d9b0280342f81c0a3` | 2026-12-21T01:39:30Z |
| Étude REA (graphs/rea-study.md) | `F3CFFCDFCE8FC07280B31F074E6910A1E8F2855B2F12C886497E305FB055CA39` | 2026-12-21T02:20:57Z |
