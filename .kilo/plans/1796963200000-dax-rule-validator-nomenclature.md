# Plan — Ingénierie de nomenclature : Renommage CLAWX-Validator → dax-rule-validator + Désambiguïsation structurelle

**Objectif :** Corriger le glissement sémantique entre `CLAWX-Validator` (validateur d'invariants Rust/Rhai hors navigateur) et `CLAW-X` (extension Chromium MV3 dans le navigateur). Mettre en place une ingénierie de nomenclature unifiée à travers tous les dépôts concernés pour prévenir toute collision future.

---

## 1. Diagnostic du glissement sémantique

| Nom utilisé | Ce qu'il est réellement | Ce qu'il suggère faussement | Sévérité |
|-------------|------------------------|------------------------------|----------|
| `CLAWX-Validator` | Validateur d'invariants Rust/Rhai (hors navigateur, lit DAX SQLite) | Extension Chromium CLAW-X (dans le navigateur, CDP 9222, Profil 2) | 🔴 Critique |
| `dax_sot.db` | Base SQLite locale de validation | Base de données distribuée DAX | 🟠 Moyen |
| `CLAW-X` | Extension MV3 Chromium Profil 2 CDP 9222, bras d'exécution universel ENV2↔ENV6 | — | 🟢 Protégé (nom propre) |

## 2. Répertoires impactés et actions requises

| Repo | Rôle | Action spécifique |
|------|------|-------------------|
| `unified-design` | Métamodèle de nomenclature | Définir le pattern de nommage unifié (préfixes, suffixes, séparateurs, casse) |
| `REPO-STANDARDS` | Normes d'ingénierie | Règle : interdiction de collision de noms d'outils entre extension et validateur |
| `RULES` | Gouvernance des règles | Règle d'interdiction de noms d'outils ambigus |
| `TOPOS` | Topologie des noms | Registre des noms d'outils et de leur territoire (navigateur vs hors navigateur) |
| `ONTOLOGY` | Sémantique des rôles | Désambiguïsation role/responsabilité : validateur vs exécuteur |
| `DAX` | Base de vérité | Enregistrement canonique des noms d'outils dans la table `tools_registry` |
| `JEVX` | Sélection d'outils | Résolution sans ambiguïté au runtime via le registre DAX |

## 3. Renommage : CLAWX-Validator → dax-rule-validator

| Ancien nom | Nouveau nom | Raison |
|------------|-------------|--------|
| `CLAWX-Validator` | `dax-rule-validator` | Préfixe `dax-` = appartient à la base de vérité DAX ; `rule-validator` = valide les règles invariantes ; pas de lien avec CLAW-X |
| `clawx-validator` (binaire) | `dax-rule-validator` | Même raison |
| `CLAWX-Validator/` (dossier) | `dax-rule-validator/` | Même raison |
| `CLAWX-Validator` (crate Rust) | `dax-rule-validator` | Même raison |

### Fichiers à renommer/déplacer

| Ancien chemin | Nouveau chemin |
|--------------|----------------|
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\CLAWX-Validator\` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator\` |
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1796963200000-clawx-validator-rhai.md` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1796963200000-dax-rule-validator.md` |
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db` | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db` (inchangé, déjà correct) |

## 4. Ingénierie de nomenclature — Règles unifiées

### 4.1. Préfixes réservés

| Préfixe | Domaine | Exemple | Interdit ailleurs |
|---------|---------|---------|-------------------|
| `dax-` | Base de vérité DAX | `dax-rule-validator`, `dax-query` | Extensions Chromium |
| `claw-x-` | Extension Chromium MV3 | `claw-x-core`, `claw-x-dom` | Validateurs Rust |
| `kilo-` | Agents KiloCode | `kilo-config-guardian`, `kilo-rule-check` | — |
| `citizen-` | Citizens L3 | `citizen-m3-driver`, `citizen-cline-dev` | — |
| `skill-` | Skills L4 | `skill-cline-citizen`, `skill-dax-query` | — |

### 4.2. Règles de nommage

1. **Un outil = un nom unique** dans tout l'écosystème gerivdb
2. **Préfixe obligatoire** selon le domaine (dax-, claw-x-, kilo-, citizen-, skill-)
3. **Pas de collision** entre extension navigateur et validateur hors navigateur
4. **Casse** : kebab-case pour les noms d'outils, CamelCase pour les crates Rust
5. **Enregistrement** : tout nouvel outil doit être enregistré dans DAX avant utilisation

## 5. Tâches ordonnées

| ID | Tâche | Livrable | Repo | Preuve |
|----|-------|----------|------|--------|
| N-01 | Créer le pattern de nommage unifié dans `unified-design` | Document de nomenclature | unified-design | Fichier créé |
| N-02 | Ajouter la règle de non-collision dans `REPO-STANDARDS` | Règle d'ingénierie | REPO-STANDARDS | Fichier créé |
| N-03 | Ajouter la règle d'interdiction de noms ambigus dans `RULES` | Règle de gouvernance | RULES | Fichier créé |
| N-04 | Créer le registre des noms d'outils dans `TOPOS` | Registre topologique | TOPOS | Fichier créé |
| N-05 | Désambiguïsé role/responsabilité dans `ONTOLOGY` | Document ontologique | ONTOLOGY | Fichier créé |
| N-06 | Enregistrer `dax-rule-validator` dans DAX (table `tools_registry`) | Entrée DAX | DAX | Base mise à jour |
| N-07 | Configurer JEVX pour résoudre `dax-rule-validator` sans ambiguïté | Configuration JEVX | JEVX | Config créée |
| N-08 | Renommer le dossier `CLAWX-Validator` → `dax-rule-validator` | Dossier renommé | L4-TOOLS/SKILLS | `git mv` |
| N-09 | Renommer le plan `clawx-validator-rhai.md` → `dax-rule-validator.md` | Plan renommé | L4-TOOLS/SKILLS | `git mv` |
| N-10 | Mettre à jour `Cargo.toml` (crate name) | `dax-rule-validator` | L4-TOOLS/SKILLS | Fichier modifié |
| N-11 | Mettre à jour toutes les références dans le code (main.rs, validator.rs, etc.) | Code mis à jour | L4-TOOLS/SKILLS | Compilation OK |
| N-12 | Recompiler et tester (29 vérifications, code 0) | Binaire `dax-rule-validator.exe` | L4-TOOLS/SKILLS | Code 0 |
| N-13 | Tester de violation (code 1) | Rapport de violation | L4-TOOLS/SKILLS | Code 1 |

## 6. Critères de sortie (Definition of Done)

- [ ] Aucun outil ne porte un nom ambigu avec `CLAW-X`
- [ ] `dax-rule-validator` est le nom unique et officiel du validateur
- [ ] Le pattern de nomenclature est documenté dans `unified-design`
- [ ] La règle de non-collision est dans `REPO-STANDARDS`
- [ ] La règle d'interdiction est dans `RULES`
- [ ] Le registre des noms est dans `TOPOS`
- [ ] La désambiguïsation ontologique est dans `ONTOLOGY`
- [ ] `dax-rule-validator` est enregistré dans DAX
- [ ] JEVX peut résoudre `dax-rule-validator` sans ambiguïté
- [ ] Le binaire `dax-rule-validator.exe` compile et retourne code 0
- [ ] Le test de violation retourne code 1

## 7. Livrables

- Document de nomenclature unifiée (`unified-design/`)
- Règle de non-collision (`REPO-STANDARDS/`)
- Règle d'interdiction (`RULES/`)
- Registre des noms d'outils (`TOPOS/`)
- Document ontologique désambiguïsé (`ONTOLOGY/`)
- Entrée `dax-rule-validator` dans DAX
- Configuration JEVX pour résolution sans ambiguïté
- Dossier `dax-rule-validator/` avec tout le code Rust
- Plan `1796963200000-dax-rule-validator.md`
- Binaire `dax-rule-validator.exe` (29 vérifications, code 0)

---

Le plan est prêt pour implémentation.