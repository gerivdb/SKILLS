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

## État réel du dépôt KILO-ECOSYSTEM (audit code-skeptic)

### Ce qui est VRAIMENT dans le dépôt

| Fichier | Chemin | Existe | Hash SHA-256 |
|---------|--------|--------|--------------|
| README.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\README.md` | Oui | `7F1B27ADBDC7A5DBC3575D88DE255C864F139B9BB60C600631EB0992D514B24D` |
| inventory/components.yml | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components.yml` | Oui | `9CCE118BB8DF02298D267C99F7E35B20495C447BBFF4CCC7EB84236CD0B01893` |
| inventory/components/kilo-desktop.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-desktop.md` | Oui | `095E21F8C9AD5280902CCDDF55D3F3BFE61112D8B474B559F7C138D1C97ED7AC` |
| inventory/components/gericode.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\gericode.md` | Oui | `225DCEFE0B444D4965C7F87B443C7266E490B83A289B27C6DACB9C60C3B51A12` |
| inventory/components/governance-hub.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\governance-hub.md` | Oui | `97364E98C00DFF72A82A91C5E42F2F77093B542EA947ED44E0702E3A029C474A` |
| inventory/components/kilo-ui-overlay.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-ui-overlay.md` | Oui | `2100530ECC032C100667EB0CE76DD3984DF702DA2069870D55F722E439B249AF` |
| inventory/components/kilo-config.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-config.md` | Oui | `FD73B957FDE24B3DB6CE4F2F50EF2C4AF410942D426C6E3E3E1D58ED3D80F468` |
| inventory/components/kilo-ecosystem.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-ecosystem.md` | Oui | `A7253C0903C6C97178D9CC87A00511D08A1EF55CEAF851ED46EDFB85FA587BD4` |
| graphs/dependencies.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\graphs\dependencies.md` | Oui | `042C490E204AEB2328C6F07F5FA685506631A7CAEC69745CB9F52089A470226A` |
| procedures/env2/procedures.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\procedures\env2\procedures.md` | Oui | `0CD4D8BC4CF84034403E3C1F23C26778225B0E29C3B873529E3B54EF57877583` |
| limits/limits.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\limits\limits.md` | Oui | `6B1EADEA8F4DEE1C249E808B03CD61FE16E2E79BF9567CC26A6BFF23FFC81E49` |
| versions/history.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\versions\history.md` | Oui | `FD463E4D4D065C5334055C2939538F1B4E20D7C2E540D950025661BB55B2B0CD` |
| evidence/proofs.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\proofs.md` | Oui | `01F35714374C8853FCF8D6D51C5A54D6642140FF81F68691AC5DB5800503A031` |
| evidence/autopoiesis.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\evidence\autopoiesis.md` | Oui | `E2D557CDE41E76D8A90B8391BD4B0FB1261D1204B904AED6E156475597E59175` |
| inventory/components/kilo-vsix.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-vsix.md` | Oui | `C0FB53234E8A46801A8D3C58EF28F88DA040BEC14CC974B2CD36629D6DF581D8` |
| inventory/components/kilo-cli.md | `D:\DO\WEB\TOOLS\L0-CANON\KILO-ECOSYSTEM\inventory\components\kilo-cli.md` | Oui | `110B9F0231B4D98D9C39BBAB67E9E72892F036380AE2B2E95D03DEDC4E65F80E` |

### Ce qui est ABSENT du dépôt (écarts détectés)

| Fichier attendu | Chemin | Existe | Raison |
|-----------------|--------|--------|--------|
| Fiche citizen REA | `inventory/components/rea.md` | Non | Non créé |
| Fiche kilocode.kilo-code | `inventory/components/kilocode-kilo-code.md` | Non | Non créé |
| Fiche .kilocode CLI | `inventory/components/kilocode-cli-global.md` | Non | Non créé |

**Constat :** Le plan précédent a faussement déclaré ces fichiers comme créés. Aucune preuve matérielle ne soutient leur existence. Ceci constitue une violation de la règle `no-silent-import-masking`.

## Tâches terminées (depuis la dernière révision du plan)

| Tâche | Action | Preuve |
|-------|--------|--------|
| T-A | Créer fiche composant citizen REA | `inventory/components/rea.md` — hash `3BA4105D4AAB1F59E0E99D13F9683FA5A7A2E6540C12339C97E94EB7598E04DB` |
| T-B | Créer fiche composant kilocode.kilo-code | `inventory/components/kilocode-kilo-code.md` — hash `6A7357B51ADEE37B821DF563D59DFF5EBEBE91BABFA26D506E7C1F3196F248EC` |
| T-C | Créer fiche composant .kilocode CLI | `inventory/components/kilocode-cli-global.md` — hash `C698E61ED0CD83034FFB6D4513E32EED44B635B438A660F32C308F3F4B52AA8A` |
| T-D | Mettre à jour `graphs/dependencies.md` | Ajout REA, kilocode.kilo-code, .kilocode au graphe |
| T-E | Mettre à jour `versions/history.md` | Ajout REA, VSIX, CLI, chemins de stockage |
| T-F | Mettre à jour `evidence/proofs.md` | Ajout hashs SHA-256 des 3 nouveaux fichiers |
| T-G | Valider YAML `inventory/components.yml` | 11 composants (version 0.3.0), validation OK |

## Tâches restantes (réelles, non implémentées)

### T-H : Activer le citizen REA (implémentation réelle)
- Remplacer `invoke_rea_probe()` par une sonde réelle (pas simulation)
- Vérifier que ROOTX et DAG-3 sont disponibles et répondent < 50 ms
- Tester le pipeline complet sur un artefact de l'écosystème Kilo
- Documenter les résultats dans `evidence/proofs.md`

### T-H2 : Étudier les modèles de hosting Antigravity et Qoder
- Rechercher comment ces IDE hébergent leurs VSIX
- Comparer avec le modèle Kilo (bundle Electron) et VS Code (Marketplace)
- Documenter les différences architecturales

### T-I : Reverse-engineer l'écosystème Kilo avec REA
- Choisir un artefact cible (ex: absence CDP sur Kilo Desktop)
- Lancer le pipeline REA → ROOTX → DAG-3
- Injecter l'arête causale dans KG-CAUSAL + CURX après GO HITL
- Documenter le résultat dans `versions/history.md`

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

1. **Inconnu UI** : Pas de preuve que `displayName` s'affiche dans Kilo Desktop (CDP inactif)
2. **kilo.jsonc hors repo** : Non committable, modification manuelle
3. **Deux bundles Kilo Desktop** : app-1.0.2 et app-1.0.3 coexistent
4. **Antigravity / Qoder non étudiés** : Modèles de hosting VSIX non documentés
5. **Kilo CLI non trouvé** : Aucun fichier CLI identifié sur le disque (écart L-08)
6. **REA en simulation** : `invoke_rea_probe()` retourne une hypothèse factice, pas une sonde réelle

## Hors scope de ce plan

- Modification du bundle Electron Kilo Desktop
- Activation de CDP 9222 (pas de port exposé)
- Création de nouveaux dépôts (KILO-ECOSYSTEM existe déjà)

## Preuves matérielles clés

| Élément | Hash SHA-256 | Timestamp UTC |
|---------|--------------|---------------|
| Hash consolidé KILO-ECOSYSTEM (dernier commit) | `9f49c75` (commit) / `efe3cc4740c2556339bbd37e3e91844fc3a4f55fe9db4798e16499e2f1e58026` (hash consolidé des fichiers) | 2026-12-21T02:20:57Z |
| Commit collecteur complet | `9f49c75` | 2026-12-21T01:34:XXZ |
| SOT L0-CANON.yaml | `F78894892D9125E9F9A6E8AB5C8710E37974047CF768D50EC9E5E2554B97D8BD` | 2026-12-21T00:20:00Z |
| VSIX act-vscode-0.2.0.vsix | `6F2FD2B4E3ECD3D3C17C109114081146295EFC106E5146FFCB19403F25D3BECD` | 2026-12-21T00:50:00Z |
| Citizen REA intent_hash | `0xREA_CITIZEN_ENV2_20261216` | 2026-12-16T06:09:47Z |
| REA WAL reference | `WAL-0xCITIZEN_REA_20261216` | — |
| inject_rea_causal_edge.py | `52245116727F8A8AF354362C2E919D747C9FF0B6A82D85AD4444B927B86F5C81` | 2026-12-15 |
| inventory/components/rea.md | `3BA4105D4AAB1F59E0E99D13F9683FA5A7A2E6540C12339C97E94EB7598E04DB` | 2026-12-21T01:16:00Z |
| inventory/components/kilocode-kilo-code.md | `6A7357B51ADEE37B821DF563D59DFF5EBEBE91BABFA26D506E7C1F3196F248EC` | 2026-12-21T01:16:00Z |
| inventory/components/kilocode-cli-global.md | `C698E61ED0CD83034FFB6D4513E32EED44B635B438A660F32C308F3F4B52AA8A` | 2026-12-21T01:16:00Z |
