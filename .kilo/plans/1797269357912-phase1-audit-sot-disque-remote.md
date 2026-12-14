# Plan d'implémentation — Phase 1 : Audit lecture seule SOT ↔ disque ↔ remote

**Plan parent** : `.kilo/plans/1797266490341-industrialisation-assainissement-env2.md`
**Phase** : 1 (lecture seule — aucune modification de fichier)
**Objectif** : Produire le rapport d'écarts consolidé `RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md` + fichiers JSON bruts.

---

## Contexte déjà rassemblé (ne pas refaire)

### SOT (known_repositories.yaml + sous-manifests sot/*.yaml)
Fichiers lus :
- `known_repositories.yaml` : agrégat, 10 sous-manifests (L0-CANON..L6-WORK, exceptions, external, forks)
- `sot/L0-CANON.yaml` : 34 entrées (VOLTX, BRAIN, ONTOLOGY, GOVERNANCE-HUB, RHAI, RAGX, CUBE-A, BLO, FERMI-EVER, GOST, unified-design, personae, connard-design, morphohdl-anamorphic-growth, triadic-compound-eye, sonar-driven-design, ATLAS, FORGE, HERMES, MATRIX, MIMIR, TQL, CONTAINER-ORCHESTRATOR, OPENCLAW-CLI, TALEX, SABRE, TLM-LANG, BDCP-CORE, Alfred, ENV3-repo, SESSION-GATE, MAX, STRAX, RULES, SYNGREP)
- `sot/L1-INFRA.yaml` : 13 entrées (NEXUS, KIVA, GATEWAY-MANAGER, ECOS-CLI, KIVA-CLI, LLM-CORE, LLM-REPO, TOPOS, UAE, BOINC-LLM-P2P, ARGUS, DAX, NUX)
- `sot/L2-PLATFORM.yaml` : 27 entrées (GeriCode, PLIX, KEEL, BRAIN-CLI, DAG-3, RLM-MDU, PULSE, AUTO-DEV, EMIT, BIRDY, CURX, ROOTX, RLM-CONFIG, RLM-GRAPH, RLM-DEPLOY, RLM-SECURE, RLM-INCIDENT, RLM-RELEASE, RLM-METRICS, KIX, MOX, WEBX, BRAIN-DOCS, TIMX, QUANTX, KEEP-X, WISPX)
- `sot/L3-CITIZENS.yaml` : 11 entrées (VEX, LOOPX, FLUENCE, IRIS, KRONOS, STYX, LLUX, CITIZENS, FLUX, LORX, DOC-UNIV-DEV)
- `sot/L4-TOOLS.yaml` : 89 entrées (SPIDX, KORX, OBS, OBSCURA, BATVERSE, TRIX, N243, PHOTON, PIANO, DEEP-X, GEM-X, WAZAA x2, RLM-243, KG-CAUSAL, VERSES, INFX, JEVX, KG-L, CAPTA-4D, cline, CTULU, CodeDB-E5620, BatMCP, SKILLS, REPO-STANDARDS, ADMG-ML, teamlore, BUZZ-X, PRIMUS, FLEX, KALA, NODEX, Gitnote, LYCOS, opensrc, GERI-VON-DER-BITSH, HOLMES, TOOL-FACTORY-1, Mnemo-SRC, PITCH-1, vscode-lm-proxy, vsix-ai-orchestrator, VDB, DATA-MINER, Mnemo, KG-TEST [doublon], ..., DevTools x4)
- `sot/L5-ARCHIVE.yaml` : 2 entrées (geri-cms-2-07-36-90, ARX)
- `sot/L6-WORK.yaml` : 4 entrées (GERIBOOKING, CANDIDATOR, LP, WORX)
- `sot/exceptions.yaml` : 3 entrées (DevTools [L0-CANON strate, C:\DevTools], ENV3 [dormant, chemin ENV3-CLOUD], BOX [L4-TOOLS, do_not_create: false])
- `sot/external.yaml` : 4 entrées (llama.cpp, localjev-upstream, google-appscript-mcp-server [do_not_create: false], unkernel [do_not_create: false])
- `sot/forks.yaml` : 3 entrées (diff0-fork, REPOMIX-FORK [_duplicate_local_path: true], +1 autre)

### Doublons SOT déjà identifiés (à confirmer par script)
1. **WAZAA** : 2 entrées dans L4-TOOLS.yaml (lignes ~352 et ~379), même remote `gerivdb/WAZAA.git`, local_path différents (`D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA` et `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src\wazaa_bus_citizens\conversation_engine.py`)
2. **DevTools** : 4 entrées dans L4-TOOLS.yaml (lignes 2280, 2306, 2332, 2358) + 1 dans exceptions.yaml (L0-CANON strate, C:\DevTools)
3. **KG-TEST** : 1 entrée avec `_duplicate_local_path: true`
4. **REPOMIX-FORK** : 1 entrée avec `_duplicate_local_path: true`

### Inventaire `.git` local (lecture seule, glob)
- L1-INFRA : ARGUS, ECOS-CLI, KIVA-CLI + 6 autres (gw-e2-harmonisation, gw-generator-fix, gw-lot4-genrules, gw-restore-policy, gw-brgs-campagne, GATEWAY-MANAGER.wt-kilocode)
- L4-TOOLS : 6 worktrees/pilote (FLEX-wt-wazaa, VERSES-lot4-pilote, KG-L-lot4-pilote, CTULU-test-selina-sabre, KORX-wt-wazaa, TALEX-lot4-pilote) + .TRASH/... + CAPTA-4D
- L0-CANON : 17 worktrees (wt-c3-backlog, ENV3-mission-023, ENV3-repo-clawx-dombridge, SESSION-GATE.worktrees/*, BRAIN-lot4-pilote, govhub-sot-alignment, gov-notebooklm-pont, ENV3-repo/worktrees/*, ENV3-wt-*, ENV3-repo-clawx-v2, gov-friction-registry)
- L2-PLATFORM : 0
- L3-CITIZENS : 1 (lorx-memory-wt)
- L5-ARCHIVE : 0
- L6-WORK : 1 (worktrees/fire-omelet)
- C:\DevTools : spidx-workspace/.git (trouvé précédemment)

**Note** : il y a des incohérences entre les deux méthodes d'inventaire (glob direct vs tâche explore). Le script d'audit doit réconcilier.

---

## Sous-tâches P1.1 → P1.8

### P1.1 — Inventaire des `.git` locaux par strate
**Entrée** : répertoires racines `D:\DO\WEB\TOOLS\L0-CANON\` … `L6-WORK\` et `C:\DevTools\`
**Sortie** : `inventaire-clones-locaux.json`
```json
[
  {"chemin": "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\SKILLS", "nom": "SKILLS", "strate_par_chemin": "L4-TOOLS", "est_worktree": false, "est_trash": false},
  ...
]
```
**Règle** : classement par strate déduite du chemin (`L0-CANON`, `L1-INFRA`, …). Marquer `hors_strate` si le dossier parent n'est pas sous `D:\DO\WEB\TOOLS\L*`.

### P1.2 — Extraire remotes déclarés dans la SOT
**Entrée** : `known_repositories.yaml` + `sot/*.yaml`
**Sortie** : `remote-declares-sot.json`
```json
[
  {"repo": "gerivdb/WAZAA", "local_path": "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\WAZAA", "remote": "https://github.com/gerivdb/WAZAA.git", "sot_fichier": "sot/L4-TOOLS.yaml", "ligne": 352},
  {"repo": "gerivdb/TALKX", "local_path": "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\WAZAA\\src\\wazaa_bus_citizens\\conversation_engine.py", "remote": "https://github.com/gerivdb/WAZAA.git", "sot_fichier": "sot/L4-TOOLS.yaml", "ligne": 379},
  ...
]
```

### P1.3 — Comparer `git remote -v` de chaque clone avec le remote déclaré SOT
**Entrée** : `inventaire-clones-locaux.json` + `remote-declares-sot.json`
**Sortie** : `ecarts-remote.json`
```json
[
  {"clone": "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\SKILLS", "remote_actuel": "https://github.com/gerivdb/SKILLS.git", "remote_sot": "https://github.com/gerivdb/SKILLS.git", "ecart": false},
  {"clone": "D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\CTULU", "remote_actuel": "https://github.com/autre/CTULU.git", "remote_sot": "https://github.com/gerivdb/CTULU.git", "ecart": true}
]
```
**Méthode** : pour chaque clone de l'inventaire, exécuter `git remote -v` (lecture seule) et rapprocher par `local_path` avec la SOT.

### P1.4 — Détecter doublons SOT
**Entrée** : `remote-declares-sot.json`
**Sortie** : `doublons-sot.json`
Détecter :
- Même `local_path` déclaré ≥ 2 fois (ex: DevTools x5, WAZAA local_path parent x2)
- Même `repo` déclaré ≥ 2 fois (ex: WAZAA x2)
- Entrées avec `_duplicate_local_path: true` (KG-TEST, REPOMIX-FORK)

### P1.5 — Détecter clones illégitimes hors strate L*
**Entrée** : `inventaire-clones-locaux.json`
**Sortie** : `clones-illegitimes.json`
Un clone est illégitime si son chemin est sous `D:\DO\WEB\TOOLS\<NOM>` sans préfixe `L*` (ex: `D:\DO\WEB\TOOLS\CAPTA-4D`, `.TRASH/...` en dehors des strates canoniques).

### P1.6 — Détecter repos dormant avec `local_path` absent
**Entrée** : `remote-declares-sot.json` (filtrer `status: dormant`)
**Sortie** : `repos-dormant-chemins-absents.json`
Vérifier `Test-Path` sur chaque `local_path` des entrées `dormant`.

### P1.7 — Vérifier présence fichiers d'identité `.repo-identity.yaml` / `REPO.yaml`
**Entrée** : `inventaire-clones-locaux.json` + repos structurels (GOVERNANCE-HUB, unified-design, REPO-STANDARDS, TOPOS, NEXUS, ARGUS, ONTOLOGY, DAX)
**Sortie** : `identites-manquantes.json`
Vérifier l'existence de `REPO.yaml` ou `.repo-identity.yaml` à la racine de chaque clone actif.

### P1.8 — Vérifier métacohérence des repos structurels
**Entrée** : `remote-declares-sot.json` filtré sur les 8 repos structurels
**Sortie** : `metacohherence-structurelle.json`
Vérifier pour chacun :
- `strate == stratum` dans la SOT
- `.repo-identity.yaml` / `REPO.yaml` présent
- `do_not_create` respecté (false → création autorisée, true → interdite)
- Pas de doublon `repo`/`local_path`
- Interdépendances cohérentes (dépendants existent dans la SOT)

**Repos structurels** : GOVERNANCE-HUB, unified-design, REPO-STANDARDS, TOPOS, NEXUS, ARGUS, ONTOLOGY, DAX

---

## Sortie finale Phase 1

**Fichier** : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md`

Contenu :
1. Résumé exécutif (nombre d'écarts par catégorie)
2. Tableau des doublons SOT
3. Tableau des clones illégitimes hors strate
4. Tableau des écarts de remote (clone vs SOT)
5. Tableau des repos dormant avec chemin absent
6. Tableau des identités manquantes
7. Tableau de métacohérence structurelle (8 repos)
8. Recommandations de priorité pour Phase 3

**Fichiers JSON bruts** : dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports/phase1/`

---

## Contraintes à respecter

- **Lecture seule uniquement** : aucun `git add/commit/push`, aucune suppression, aucune modification de fichier SOT
- **clone-causal-prevention** : ne pas créer de clone, seulement inventorier
- **explicit-path-compliance** : utiliser les chemins fournis dans la SOT, pas de déduction
- **Mode BDCP** : aucun accès réseau direct, tout depuis les fichiers SOT locaux et `git remote -v` local
- **Slm-fragmented-approach** : une sous-tâche = un script = un fichier JSON de sortie

---

## Livrables pour l'agent d'implémentation

1. Script PowerShell `audit-phase1.ps1` (ou un script par sous-tâche P1.1..P1.8) dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\`
2. Fichiers JSON de sortie dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase1\`
3. Rapport Markdown consolidé `RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md`

---

## Questions ouvertes (à lever avant ou pendant l'implémentation)

1. Le répertoire `reports/` existe-t-il déjà sous GOVERNANCE-HUB, ou doit-il être créé ?
2. Faut-il inclure les worktrees git (dossiers contenant un `.git` fichier, pas un dossier `.git`) dans l'inventaire ?
3. Les `.TRASH/` et `wt-*` (worktrees) doivent-ils être traités comme des clones à part entière ou exclus ?

---

**Prêt pour implémentation par un agent capable de modifier des fichiers.**