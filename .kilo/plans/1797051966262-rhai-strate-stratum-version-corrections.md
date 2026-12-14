# Plan — Corrections RHAI strate/stratum/version (L0 à L6)

## Contexte
Série d'édits séquentiels sur les dépôts RHAI pour mettre les blocs YAML/frontmatter dans l'ordre canonique `strate` → `stratum` → `version` (ou ajouter les clés manquantes `stratum`/`version`).
La phase L3 à L6 est déjà implémentée. Cette mise à jour étend la normalisation aux strates L0, L1, L2, L3 et inclut L4.

## État déjà fait (cette session, implémenté)
- **LOOPX** (L3-CITIZENS) : `strate` → `stratum` dans `src/loopx_routines/repo/register.py` ; YAML validé
- **N243** (L4-TOOLS) : ajout `stratum: L4-TOOLS` + `version: "0.1.0"` après `strate: L4` dans `REPO.yaml` ; validé
- **KG-CAUSAL** (L4-TOOLS) : frontmatter `PRD-MOC-KG-CAUSAL.md` réordonné `strate`→`stratum`→`version` ; validé
- **JEVX** (L4-TOOLS) : ajout `stratum: L4-TOOLS` + `version: "1.0.0"` après `strate: L4` dans `REPO.yaml` ; validé

## Phase 2 — Extension L0/L1/L2 (à implémenter)

Pour chaque dépôt cible : localiser le fichier de design/registre, corriger le bloc `strate`/`stratum`/`version` selon l'ordre canonique, valider le YAML. Un seul fichier édité à la fois ; lecture du bloc exact avant chaque edit.

### L0-CANON
- **GOVERNANCE-HUB** : `known_repositories.yaml` et tout frontmatter/doc de gouvernance contenant `strate`/`stratum`/`version`
- **RHAI** : fichier de design/registre du dépôt RHAI (strate L0-CANON)

### L1-INFRA
- **BOINC-LLM-P2P**
- **DAX**
- **NEXUS**
- **KIVA**
- (et tout autre dépôt L1-INFRA contenant un bloc `strate`/`stratum`/`version`)

### L2-PLATFORM
- **QUANTX**
- **WISPX**
- **KIX**
- **unified-design**
- (et tout autre dépôt L2-PLATFORM contenant un bloc `strate`/`stratum`/`version`)

### L3-CITIZENS
- **LORX** : `REPO.yaml` contient `strate: L3-CITIZENS` sans `stratum`/`version`
- **lorx-memory-wt** : `REPO.yaml` contient `strate: L3-CITIZENS` sans `stratum`/`version`
- **VEX** : `REPO.yaml` contient `stratum: L3-CITIZENS` sans `strate`/`version`
- **LOOPX** : déjà fait (voir état déjà fait)
- (et tout autre dépôt L3-CITIZENS contenant un bloc `strate`/`stratum`/`version`)

### L4-TOOLS
- **BUZZ-X** : `REPO.yaml` contient `strate: L4` sans `stratum`/`version`
- **WAZAA** : `REPO.yaml` contient `strate: L4-TOOLS` sans `stratum`/`version`
- **DEEP-X** : `REPO.yaml` contient `strate: L4` sans `stratum`/`version`
- **FLEX** : `REPO.yaml` contient `strate: L4-TOOLS` + `version: 1.0.0` sans `stratum`
- **FLEX-wt-wazaa** : `REPO.yaml` contient `strate: L4-TOOLS` + `version: 1.0.0` sans `stratum`
- **INFX** : `REPO.yaml` à vérifier
- **KALA** : `REPO.yaml` à vérifier
- **KORX** : `REPO.yaml` à vérifier
- **OBS** : `REPO.yaml` à vérifier
- **REPO-STANDARDS** : `.repo-identity.yaml` à vérifier
- **SPIDX** : `REPO.yaml` à vérifier
- **TALEX** : `REPO.yaml` à vérifier
- **CTULU** : `.repo-identity.yaml` et `REPO.yaml` à vérifier
- **TRIX** : `.repo-identity.yaml` à vérifier
- **UNKERNEL-X** : `REPO.yaml` à vérifier
- **WAZAA** : `.repo-identity.yaml` à vérifier
- (et tout autre dépôt L4-TOOLS contenant un bloc `strate`/`stratum`/`version`)

## Tâches restantes (séquentielles, un fichier à la fois)
Pour chaque dépôt : lire le bloc exact (fichier + lignes), corriger `strate`/`stratum`/`version` selon l'ordre canonique, valider le YAML.

1. **GOVERNANCE-HUB** (L0-CANON) : localiser le bloc, corriger, valider
2. **RHAI** (L0-CANON) : idem
3. **BOINC-LLM-P2P** (L1-INFRA) : idem
4. **DAX** (L1-INFRA) : idem
5. **NEXUS** (L1-INFRA) : idem
6. **KIVA** (L1-INFRA) : idem
7. **QUANTX** (L2-PLATFORM) : idem
8. **WISPX** (L2-PLATFORM) : idem
9. **KIX** (L2-PLATFORM) : idem
10. **unified-design** (L0-CANON) : idem
11. **LORX** (L3-CITIZENS) : `REPO.yaml` — ajouter `stratum: L3-CITIZENS` + `version` après `strate`, valider
12. **lorx-memory-wt** (L3-CITIZENS) : `REPO.yaml` — ajouter `stratum: L3-CITIZENS` + `version` après `strate`, valider
13. **VEX** (L3-CITIZENS) : `REPO.yaml` — ajouter `strate: L3-CITIZENS` avant `stratum` + `version` après, valider
14. **BUZZ-X** (L4-TOOLS) : `REPO.yaml` — ajouter `stratum: L4-TOOLS` + `version` après `strate`, valider
15. **WAZAA** (L4-TOOLS) : `REPO.yaml` — ajouter `stratum: L4-TOOLS` + `version` après `strate`, valider
16. **DEEP-X** (L4-TOOLS) : `REPO.yaml` — ajouter `stratum: L4-TOOLS` + `version` après `strate`, valider
17. **FLEX** (L4-TOOLS) : `REPO.yaml` — ajouter `stratum: L4-TOOLS` après `strate`, valider
18. **FLEX-wt-wazaa** (L4-TOOLS) : `REPO.yaml` — ajouter `stratum: L4-TOOLS` après `strate`, valider
19. **Validation globale** : tous les YAML modifiés passent `yaml.safe_load`

## Règles de contrainte
- Un seul fichier édité à la fois ; lecture du bloc exact avant chaque edit.
- Pas de modification à l'aveugle : si le bloc `strate`/`stratum`/`version` est introuvable, arrêter et demander précision.
- Validation YAML après chaque edit : `python -c "import yaml; yaml.safe_load(open(<fichier>))"`.
- Mode HOTL : actions additives uniquement, pas de suppression de lignes existantes sauf correction de l'ordre des clés.

## Critère de fin
Tous les dépôts L0/L1/L2/L3/L4 cibles sont corrigés et tous les YAML validés sans erreur.
