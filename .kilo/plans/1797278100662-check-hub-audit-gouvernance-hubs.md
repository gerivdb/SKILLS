# Plan — Phase 6 : Axe HUB thématique (dont CHECK HUB) — audit, registre canonique, câblage GOVERNANCE-HUB

**IntentHash** : 0xCHECK_HUB_AUDIT_GOUVERNANCE_20261214
**Statut** : Phase 6 implémentée en mode `proposed`/`warn` (2026-12-14) ; Phase 7 (sync remote GOVERNANCE-HUB, 132 changements) planifiée en fin de document, **non exécutée** — gates G1 (ADR) et G2 (doublons) toujours ouverts
**Auteur** : Kilo (Architect)
**Date** : 2026-12-14
**Dépendances** : Phase 5 DAX terminée ; terme `meta_monitoring` déclaré dans ONTOLOGY (`ONTOLOGY.yaml:750`, `urn:gerivdb:term:META_MONITORING`, gate `--strict` exit 0)
**ADR** : ADR-0218-strate-coordination-dax (accepted) — à compléter par un ADR HUB dédié (C2)

---

## Constat audité (preuves disque, 2026-12-14)

| # | Fait | Preuve |
|---|---|---|
| 1 | Les pôles thématiques existent mais sont **figés et non maintenus** : 119 lignes, 13 pôles (`POLE-*-001`), format plat `repo\|pole`, aucun champ evidence/statut/date | `GOVERNANCE-HUB/repos_poles_final.txt` (119 lignes) ; `repos_poles_proposal.txt` quasi identique |
| 2 | **Aucun pôle CHECK / observabilité** : `PULSE\|POLE-TOOLS-001` (l.76), `OBS`/`OBSCURA`/`sonar-driven-design`/`triadic-compound-eye` en `POLE-GOVERNANCE-001`, `RLM-METRICS/INCIDENT/SECURE/MDU` en `POLE-RUNNERS-001`, `SABRE` en `POLE-TOOLS-001`, `IRIS`/`KRONOS`/`N243` en `POLE-MEMORY-001` | `repos_poles_final.txt` l.41,52,64,67-68,76,83-87,89,114,116 |
| 3 | `ARGUS` (L1-INFRA, `REPO.yaml` actif, `scanners/`, `scheduler/`, `ARGUS-DIFFERENTIAL.md`) est **absent** des deux fichiers de pôles | `L1-INFRA/ARGUS/REPO.yaml` ; absence vérifiée l.1-119 |
| 4 | La SOT n'est plus monolithique : `known_repositories.yaml` = index modulaire, 10 sous-manifestes, **189 entrées** (35+13+27+11+88+2+4+3+4+2) → l'écart pôles/SOT n'est pas 1 repo mais **~70 repos non classés** | `GOVERNANCE-HUB/known_repositories.yaml` l.4-64 ; `sot/L0-CANON.yaml` … `sot/forks.yaml` |
| 5 | Les descriptions SOT sont **parfois décalées** : ARGUS décrit « Registre des registres ENV2 — SQLite » (c'est DAX), Mnemo décrit « KG-Test repository » → classification par description SOT seule = non fiable | `sot/L1-INFRA.yaml:384`, `sot/L4-TOOLS.yaml:1267` |
| 6 | Le monitoring gouvernant est minimaliste : 2 health checks génériques (`checkpoint updated`, `tests_pass`), aucun lien PULSE/ARGUS/RLM-METRICS | `GOVERNANCE-HUB/multi-repo-governance.yaml:293-310` |
| 7 | Le pôle mémoriel est resté `proposé`, **omet Mnemo**, et liste FLUENCE en `L3-CITIZENS\FLUENCE` (chemin à revérifier) | `GOVERNANCE-HUB/MEMORY_POLE_INDEX.md:27`, l.5-10 |
| 8 | Ni `HUB` ni `POLE` n'est un terme ONTOLOGY déclaré → tout regroupement thématique reste informel | `ONTOLOGY/core/term_registry.yaml` (aucune entrée HUB/POLE) ; `meta_monitoring` vient d'être déclaré (pattern réutilisable) |
| 9 | PULSE est bien un monitoring runtime : README « Sonde visibilité repos ENV0 + monitoring endpoints », `GET /health` port 8791, `docs/ARGUS_INTEGRATION.md` — mais le repo contient aussi une doc TRIX/kernel à ne pas confondre avec son rôle CHECK | `L2-PLATFORM/PULSE/README.md:3-10`, `REPO.yaml` (L2-PLATFORM, active) |
| 10 | Doublons inter-strates signalés (HERMES, REPO-STANDARDS, unified-design) : présence disque multiple prouvée pour REPO-STANDARDS (`L0-CANON` + `L4-TOOLS`) et unified-design (`L0-CANON`) ; le reste doit être **prouvé par filesystem**, jamais déduit | `glob L*/{HERMES,REPO-STANDARDS,unified-design}/REPO.yaml` |

**Cause racine** : les pôles ont été produits comme artefacts texte one-shot, sans (a) schéma, (b) owner/steward, (c) génération depuis la SOT, (d) checker en boot/pre-commit, (e) ADR. Toute liste non régénérée automatiquement meurt — c'est exactement ce qui s'est produit, comme pour `MEMORY_POLE_INDEX.md` resté `proposé`.

## Objectif

Réinstaurer l'axe **HUB thématique** (rôle/responsabilité) comme dimension officielle **orthogonale à la strate** (`L0`–`L6` = où vit le repo), avec un registre machine unique, générateur de vues, checker intégré au boot, et preuves DAX — en commençant par le **CHECK HUB** (`POLE-CHECK-001` : monitoring, méta-monitoring, réflexivité, audit, validation), puis en ratifiant les 13 pôles existants plutôt qu'en les réinventant.

## Périmètre & invariants

- **Strate ≠ HUB** : la strate reste portée par la SOT modulaire (`sot/*.yaml`, checksums dans `known_repositories.yaml`) ; le HUB est un overlay de classification, jamais un second `local_path`.
- Tout repo a **exactement 1 `primary_hub`** + 0..n `secondary_hubs[]` (un repo peut être MEMORY primaire et CHECK secondaire : ONTOLOGY, DAX, NEXUS…). Fini la dispersion à choix unique.
- Classification **evidence-based** : chaque affectation cite des preuves disque (REPO.yaml, README, STRATUM.md, dossiers `scanners/`/`observability/`, endpoints, preuves DAX) avec niveau de confiance. Jamais le nom seul, jamais la description SOT seule (constat n°5).
- Aucune suppression de doublon sans **HITL explicite** (zone rouge HOTL : `git rm`/suppression = verrou) ; archivage/résurrection via reflog, jamais `rm` aveugle.
- `HUB_REGISTRY.yaml` est la seule source ; les `.txt` et `*_INDEX.md` deviennent des **vues générées** marquées `GENERATED — DO NOT EDIT`.
- BDCP permanent : aucun accès réseau en pre-commit/boot ; probes CHECK locales uniquement (`127.0.0.1`), parallélisées, budget p99 documenté (`probe-budget-contract`).
- Bail swarm exclusif sur `GOVERNANCE-HUB/SOT` (SL5) avant toute écriture SOT/registre.

## Décisions architecturales

| # | Décision | Justification |
|---|---|---|
| D1 | Conserver les IDs legacy `POLE-*-001` (13 existants) et ajouter `POLE-CHECK-001` ; label humain « CHECK HUB » | Compatibilité avec `repos_poles_final.txt` et les références existantes ; pas de renommage massif |
| D2 | Un seul terme ONTOLOGY générique `hub` (+ relation vers `meta_monitoring`), pas un terme par hub | Évite l'inflation ontologique ; les instances vivent dans le registre GOVERNANCE-HUB |
| D3 | `primary_hub` unique + `secondary_hubs[]` multi-appartenance | Résout la dispersion (PULSE=TOOLS→CHECK primaire ; ONTOLOGY=MEMORY primaire + CHECK/GOVERNANCE secondaires) sans casser les anciennes vues |
| D4 | Registre canonique `GOVERNANCE-HUB/HUB_REGISTRY.yaml`, régénéré/vérifié depuis `sot/*.yaml` + overlay de classification | Même pattern que l'index SOT modulaire (checksum + entry_count + timestamp) |
| D5 | CHECK HUB structuré en 3 niveaux : L1 runtime monitoring, L2 audit/méta-monitoring, L3 réflexivité/veille cognitive | Reprend la cartographie auditée ci-dessous ; niveau porté par `role_in_hub`, pas par de nouveaux pôles |
| D6 | ADR gouvernant créé en `proposed`, promotion `accepted` par HITL **avant** tout câblage bloquant (boot/pre-commit strict) | `adr-governance-gate` : pattern cross-repo = ADR obligatoire ; l'enforcement arrive après ratification |
| D7 | Périmètre Phase 6 = **repos** ; les skills (`dax-loop-*`, `cdp-*`, `skill-*` validateurs…) sont inventoriés en candidats mais classés en phase ultérieure | Évite de mélanger deux granularités dans le premier registre |

## Cartographie cible du CHECK HUB (hypothèses à valider en C4, evidence requise)

| Niveau | Membres candidats (primary CHECK sauf mention) | Repo steward probable |
|---|---|---|
| L1 — Monitoring runtime | PULSE (sonde endpoints 8791), RLM-METRICS (phi-CPS), EMIT (bus/WAL événementiel — probablement secondary ORCHESTRATION) | PULSE |
| L2 — Audit & méta-monitoring | ARGUS (absence à corriger), RLM-INCIDENT, RLM-SECURE, RLM-MDU (Friction Guard ERR-001→014), SABRE, ROOTX (validateur causal), DAX (preuves Phase 5 — secondary MEMORY), NEXUS gap_registry (secondary GOVERNANCE) | ARGUS |
| L3 — Réflexivité & veille | sonar-driven-design, triadic-compound-eye, OBS, IRIS+KRONOS (triade cognitive — vérifier primary), `meta_monitoring`/`reflexive_audit.py` GEN-062 (concept déclaré, implémentation à créer — membre `status: planned`) | OBS / ONTOLOGY |

Exclusions explicites à documenter en C4 : OBSCURA (sens réel à prouver avant inclusion), tout repo dont la seule preuve est son nom.

## Tâches ordonnées

### C0 — Inventaire gelé et réconciliation des comptes (preuve avant classification)

Script d'audit (nouveau, GOVERNANCE-HUB `scripts/hub_inventory.py`) croisant, en lecture seule :
- SOT modulaire : les 10 `sot/*.yaml` (189 entrées attendues — vérifier `entry_count` vs réel, checksums de `known_repositories.yaml`) ;
- Disque : `REPO.yaml` présents par strate (`glob L*/<repo>/REPO.yaml`), `Test-Path` des `local_path` ;
- Anciennes vues : `repos_poles_final.txt` (119), `repos_poles_proposal.txt`, `MEMORY_POLE_INDEX.md` ;
- DAX : repos avec/sans preuves (`git_proofs`, `proofs.entity_name`) — réutilise l'inventaire Phase 5 T0.

Sortie : `GOVERNANCE-HUB/reports/phase6/hub_inventory.json` + diff explicite (non classés, doublons candidats, écarts strate SOT↔disque, descriptions suspectes). Preuves : hash SHA-256 par source + timestamp UTC.

### C1 — Déclaration ontologique `hub` (+ lien `check_hub`)

Sur le pattern exact de `meta_monitoring` (M1–M4) :
- M1-type : entrée `urn:gerivdb:term:HUB` dans `ONTOLOGY/core/term_registry.yaml` — définition : ensemble thématique de repos partageant un rôle/responsabilité, orthogonal à la strate ; `defined_in: concepts/hub.md` ; used_by : GOVERNANCE-HUB.
- M2-type : concept `hub` dans `ONTOLOGY/ONTOLOGY.yaml` (layer L0-CANON), relations : `meta_monitoring` en dépend (reflexivity), `concrete_implementation: POLE-CHECK-001`.
- M3-type : `ONTOLOGY/concepts/hub.md` niveau N→N+4, distinguant strate (placement) / hub (rôle) / repo (membre) et les 3 niveaux du CHECK HUB.
- Valider : `ontology-term-gate.py --strict concepts/hub.md` → exit 0 obligatoire (si le wrapper est de nouveau cassé, corriger le fallback, ne pas contourner).

### C2 — ADR gouvernant (HITL avant enforcement)

Rechercher d'abord un ADR pôles/hubs existant (index ADR GOVERNANCE-HUB, `OrgansRegistry.yaml`) — recherche faite en audit : aucun fichier `ADR/*hub*|*pole*` trouvé. Si confirmé absent :
- Créer `GOVERNANCE-HUB/ADR/ADR-<NNNN>-hub-axis-check-hub.md` (frontmatter type/status `proposed`/date/intent_hash), branche `adr/<slug>`, PR via API GitHub directe (workflow BDCP/KIVA, jamais `gh`).
- Contenu : axe HUB vs strate, primary+secondary, registre généré, CHECK HUB 3 niveaux, gates de promotion.
- **G1 (HITL)** : passage `proposed → accepted` requis avant C7 en mode bloquant. Sans G1, C3–C5 avancent en draft, C7 reste en mode warn.

### C3 — Registre canonique `GOVERNANCE-HUB/HUB_REGISTRY.yaml`

Schéma :

```yaml
type: HUB_REGISTRY
version: "1.0.0"
intent_hash: 0xHUB_REGISTRY_20261214
status: proposed        # -> active apres G1
generated_from: sot/*.yaml + classification overlay
generated_at_utc: "<ts>"
sot_entry_count_total: 189
hubs:
  - id: POLE-CHECK-001
    label: CHECK HUB
    steward_repo: gerivdb/PULSE   # L1 ; ARGUS pour L2 — un steward par niveau si besoin
    status: proposed
members:
  - repo: gerivdb/PULSE
    stratum: L2-PLATFORM          # relu depuis sot/L2-PLATFORM.yaml, jamais tape a la main
    primary_hub: POLE-CHECK-001
    secondary_hubs: []
    level: L1
    role_in_hub: "Sonde visibilite + endpoints /health /scan port 8791"
    evidence: ["L2-PLATFORM/PULSE/README.md", "L2-PLATFORM/PULSE/REPO.yaml"]
    confidence: high
    proof_hash_sha256: "<hash de la fiche d'evidence>"
legacy_pole_map:                  # compatibilite repos_poles_final.txt
  POLE-TOOLS-001: {status: active, note: "PULSE/SABRE migres CHECK primaire"}
```

Règles : `primary_hub` obligatoire pour 100 % des entrées SOT actives ; les 13 pôles legacy sont repris tels quels (aucun renommage) ; `status` des repos (`active/dormant/archived`) hérité de la SOT.

### C4 — Classification evidence-based de tous les repos, CHECK HUB en premier

1. Génération de candidats : termes `monitor|observ|audit|scanner|validator|health|metric|reflex|meta-|sonar|watchdog|guardian|proof|gate` sur (a) noms SOT, (b) `REPO.yaml.description`, (c) README/STRATUM.md, (d) arborescence (`scanners/`, `observability/`, `validators/`), (e) `proofs.skill/action` DAX. Le nom seul ne suffit jamais (cf. PULSE/TRIX).
2. Fiche par candidat : lecture REPO.yaml + README (+ STRATUM.md si présent), endpoint/port si runtime, puis `confidence: high|medium|low`, `evidence[]` chemins réels, exclusion motivée si rejeté.
3. Valider la cartographie cible ci-dessus ligne à ligne ; ajouter les manquants prouvés par C0 (les ~70 non classés sont classés dans leur hub legacy ou CHECK selon evidence).
4. Sortie : `HUB_REGISTRY.yaml` peuplé (C3) + `reports/phase6/classification-check.json` (candidats retenus/rejetés + motifs).

### C5 — Ratification du pôle mémoriel et des corollaires gouvernance

- Réconcilier `MEMORY_POLE_INDEX.md` : ajouter Mnemo (hot memory, `L4-TOOLS/Mnemo` + Mnemo-SRC), trancher BRAIN (cognition vs mémoire) et FLUENCE (chemin réel prouvé par `Test-Path` sur les deux emplacements candidats), borner DAX (preuves) et RAGX (vault) comme systèmes adjacents, pas membres primaires MEMORY.
- Rôles corollaires explicites dans le registre : GOVERNANCE-HUB (registre + ADR), TOPOS (sync registre/repos — `registry-sync-checker`), REPO-STANDARDS (standards REPO.yaml — vérifier strate canonique en C6), unified-design (statut réel à prouver : aujourd'hui `POLE-KG-TDC-001`, pas un corollaire gouvernance avéré), NEXUS (gap registry), ONTOLOGY (termes).
- Statut `proposé → active` seulement après G1 ; sinon le fichier reste marqué proposé avec la mention du blocage.

### C6 — Doublons inter-strates : canonisation sans suppression sauvage

Pour chaque doublon prouvé en C0 (candidats : HERMES, REPO-STANDARDS, unified-design, + tout nouveau) :
1. Tableau de preuve : pour chaque copie — `REPO.yaml` (repo/remote/stratum/path), dernier commit, `git status`, divergence contenu.
2. Canonique = copie dont `stratum` == strate SOT (`sot/*.yaml`) pour ce repo ; les autres copies sont des clones illégitimes au sens `clone-causal-prevention`.
3. **G2 (HITL)** : décision humaine par doublon — archiver (branche/tag + déplacement hors strate, ou archivage L5) ; suppression définitive interdite sans ordre explicite écrit supplémentaire. Avant toute suppression de branche : reflog (`branch-resurrection-protocol`).
4. Mettre à jour la SOT + checksums uniquement sous bail swarm `GOVERNANCE-HUB/SOT` ; preuve DAX `action='hub_classification'` par repo canonisé.

### C7 — Câblage vivant (pour que ce ne soit jamais « oublié » une 2e fois)

1. `multi-repo-governance.yaml` §monitoring : remplacer/augmenter les 2 checks génériques par des probes CHECK HUB déclarées — PULSE `GET /health` (127.0.0.1:8791, preflight singleton `win32-singleton-bind`), fraîcheur du rapport différentiel ARGUS, métriques RLM-METRICS/φ-CPS si endpoint local prouvé. Contrat `probe-budget-contract` : sondes parallélisées, p99 documentée, timeout client ≥ 3×p99, aucun réseau en pre-commit (scan disque local du HOW).
2. Checker registre : étendre `registry-sync-checker` (CTULU, DESIGN-F) ou nouveau `hub_registry_check.py` — vérifie : 100 % SOT classée, 1 seul primary, evidence présente (`Test-Path`), stratum == SOT, fraîcheur (`generated_at` vs checksums SOT). Intégration BOOT-5bis existante ; mode **warn** avant G1, **strict** après.
3. TOPOS : synchroniser `registry/repos.json` sur les mêmes comptes (189) ; tout écart = ERROR registre (exit 1), pas un warning silencieux.
4. Vues générées : régénérer `repos_poles_final.txt` (conservé pour compat, en-tête `GENERATED`) + générer `CHECK_HUB_INDEX.md` et la nouvelle `MEMORY_POLE_INDEX.md` depuis le registre — plus aucun `.txt` édité à la main.

### C8 — Preuves DAX et maintenance événementielle

- Chaque affectation/reclassement écrit une preuve append-only dans DAX : `proofs.action='hub_classification'`, `hash_sha256` = hash de la fiche membre, `skill='hub-registry-checker'`, `citizen='governance-hub'`, `wal_entries.provider='hub-registry'`. Préflight hash avant insert (idempotence, pattern Phase 5 T4).
- Maintenance par événement, pas par mémoire humaine : tout nouveau repo (GATE-1) ou changement SOT déclenche la régénération ; le checker BOOT-5bis bloque en strict si un repo SOT n'a pas de `primary_hub`.
- `skill='argus-gap-detector'` Phase 5 et `gap_detected` restent distincts de `hub_classification` — pas de réutilisation de table/action existante.

### C9 — Validation et rapport Phase 6

- Comptes : SOT actives == membres classés (189 à confirmer en C0), 0 orphelin, ARGUS présent, `POLE-CHECK-001` peuplé avec evidence sur 100 % des membres `confidence: high|medium` (low = liste de revue humaine explicite).
- Gates : `ontology-term-gate.py --strict` (hub + meta_monitoring), YAML lint du registre et de `multi-repo-governance.yaml`, `registry-sync-checker` exit 0, relance C0 à diff nul hors timestamps, idempotence DAX (re-run = 0 doublon).
- Rapport : `GOVERNANCE-HUB/reports/phase6/RAPPORT-PHASE6-CHECK-HUB.md` — comptes avant/après, cartographie CHECK finale, doublons canonisés (ou restés en attente G2), reste à faire réflexivité (GEN-062 `reflexive_audit.py` toujours à créer).

## Fichiers attendus (livrables)

| Fichier | Tâche | Rôle |
|---|---|---|
| `GOVERNANCE-HUB/scripts/hub_inventory.py` + `reports/phase6/hub_inventory.json` | C0 | Inventaire gelé SOT/disque/pôles/DAX |
| `ONTOLOGY/core/term_registry.yaml`, `ONTOLOGY/ONTOLOGY.yaml`, `ONTOLOGY/concepts/hub.md` | C1 | Terme `hub` déclaré + gate strict |
| `GOVERNANCE-HUB/ADR/ADR-<NNNN>-hub-axis-check-hub.md` | C2 | ADR gouvernant (proposed → accepted via G1) |
| `GOVERNANCE-HUB/HUB_REGISTRY.yaml` | C3-C4 | Registre canonique hubs/membres/evidence |
| `GOVERNANCE-HUB/reports/phase6/classification-check.json` | C4 | Candidats CHECK retenus/rejetés motivés |
| `GOVERNANCE-HUB/CHECK_HUB_INDEX.md` (généré), `MEMORY_POLE_INDEX.md` (régénéré) | C5, C7 | Vues humaines du registre |
| `GOVERNANCE-HUB/multi-repo-governance.yaml` (§monitoring) | C7 | Probes CHECK HUB câblées |
| `CTULU/tools/.../hub_registry_check.py` (ou extension registry-sync-checker) | C7 | Checker BOOT-5bis |
| `GOVERNANCE-HUB/reports/phase6/RAPPORT-PHASE6-CHECK-HUB.md` | C9 | Rapport final + preuves SHA-256/UTC |

## Prévention erreurs cycliques

1. **Liste figée une 2e fois** : source unique = registre généré depuis la SOT ; les `.txt` deviennent des sorties, jamais des entrées.
2. **Classification sur du vent** : evidence obligatoire par membre ; un nom ou une description SOT décalée ne suffit pas (constats n°5, n°9).
3. **Doublon de preuves** : préflight hash SHA-256 avant insert DAX ; re-run idempotent prouvé en C9.
4. **Override de la SOT** : `stratum` toujours relu depuis `sot/*.yaml` ; le registre ne tape jamais un chemin à la main.
5. **Suppression prématurée** : G2 HITL + reflog avant tout retrait de doublon ; l'archivage précède la suppression.
6. **Enforcement avant légitimité** : checker en warn tant que l'ADR est `proposed` (G1) ; strict seulement après `accepted`.

## Validation attendue

- [ ] C0 : comptes réconciliés (SOT 189 ? vs disque vs 119 pôles), diff publié
- [ ] C1 : `hub` résoluble dans le term registry ; gate `--strict` exit 0
- [ ] C2/G1 : ADR créé ; statut explicite dans le registre (`proposed`/`active`)
- [ ] C4 : 100 % des repos SOT actifs ont un `primary_hub` ; ARGUS et PULSE classés CHECK avec evidence
- [ ] C5 : `MEMORY_POLE_INDEX.md` régénéré, Mnemo présent, chemins prouvés, statut honnête
- [ ] C6/G2 : chaque doublon prouvé a une décision tracée ; aucune suppression sans HITL
- [ ] C7 : health checks pointent le CHECK HUB ; checker BOOT-5bis vert (warn ou strict selon G1)
- [ ] C8 : preuves `hub_classification` DAX idempotentes
- [ ] C9 : rapport Phase 6 avec hash SHA-256 + timestamps UTC par livrable

## Risques

| Risque | Atténuation |
|---|---|
| Descriptions SOT décalées → mauvaise classification | Evidence disque obligatoire, confiance graduée, revue humaine des `low` |
| ADR jamais ratifié → registre resté draft | Registre livré en `proposed` utile dès C4 ; G1 est le seul bloqueur du strict, pas du registre |
| Doublons avec contenu unique hors canonique | Comparaison git avant G2 ; archivage avant suppression ; resurrection par reflog |
| Conflit d'écriture SOT multi-sessions | Bail swarm SL5 exclusif sur `GOVERNANCE-HUB/SOT` |
| Scope creep skills (672 entrées SKILLS) | Hors périmètre D7 : inventaire candidats seulement, classification en phase ultérieure |
| PULSE confondu avec TRIX/kernel | Rôle CHECK borné au README/endpoints prouvés ; le reste du repo est hors hub (secondary au plus) |

## Hors périmètre explicite

- Refactor du code PULSE/ARGUS/RLM-* eux-mêmes (seuls leurs rôles/endpoints sont référencés).
- Classification des skills/citizens (seconde granularité, phase ultérieure).
- Création de `reflexive_audit.py` / GEN-062 (le concept `meta_monitoring` le désigne ; l'implémentation reste un gap connu, pas livré ici).
- Ouverture BDCP, `gh`, GitHub Actions : interdits ; workflow PR = API directe + KIVA-CLI.

## Référence ADR

- **ADR** : ADR-0218-strate-coordination-dax.md — **IntentHash** : 0xADR_STRATE_COORDINATION_DAX_20261129 — **Dépôt** : gerivdb/GOVERNANCE-HUB — **Statut** : accepted
- **Règle** : adr-governance-gate — **IntentHash** : 0xADR_GOVERNANCE_GATE_20260607 — nouveau pattern cross-repo = ADR requis avant promotion
- **Règle** : ontology-term-gate (DESIGN-G) — **IntentHash** : 0xONTOLOGY_TERM_GATE_20260824 — `--strict` avant approved
- **Règle** : filesystem-proof-over-cli-negative — **IntentHash** : 0xFILESYSTEM_PROOF_OVER_CLI_NEGATIVE_20260928 — preuve disque primaire
- **Règle** : probe-budget-contract — **IntentHash** : 0xPROBE_BUDGET_CONTRACT_20260824 — sondes parallèles, timeout ≥ 3×p99
- **Règle** : clone-causal-prevention / hitl-clone-gate — **IntentHash** : 0xCLONE_CAUSAL_PREVENTION_20260622 — canonique strate avant tout clone/retrait
- **Terme lié** : `meta_monitoring` (`urn:gerivdb:term:META_MONITORING`, 0xMETA_MONITORING_ONTOLOGIE_DAX_20261214) — composante Reflexivity dont le CHECK HUB L2/L3 est l'hôte

---

## Phase 7 — Planification sync remote GOVERNANCE-HUB (132 changements non commités)

**IntentHash** : 0xPHASE7_SYNC_GOVERNANCE_HUB_20261214
**Statut** : Planifié, **non exécuté** — aucun commit/push sans validation humaine du partitionnement (P2) et respect du workflow BDCP.
**Contexte mesuré** : `git status --short` sur `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB` = 10 modifiés + ~122 entrées untracked (dossiers collapsés : le nombre réel de fichiers est supérieur, à établir en P0). Mélange de plusieurs sessions : Phase 6 (hub), modularisation SOT (sot/*.yaml untracked, known_repositories.yaml modifié), rapports phases 1-5 non commités, artefacts inconnus (BREAKTHROUGHS/, MARKET/, SCORING/, PROOF_OF_REASONING/, wal/induration.jsonl), backups (`*.bak.*`).

### P0 — Inventaire exhaustif avant tout geste

1. `git -C GOVERNANCE-HUB status --porcelain --untracked-files=all` → nombre réel de fichiers + liste complète ; `git remote -v` (vérifier `gerivdb/GOVERNANCE-HUB`), `git branch --show-current`, `git log origin/main..HEAD --oneline` (avance locale éventuelle), `git log HEAD..origin/main` après `fetch` explicite (jamais de push aveugle).
2. Pour chaque groupe (P1) : `git diff --stat` (modifiés) / taille+contenu spot-check (untracked), présence de secrets/chemins durs/IDs, `*.bak.*` et artefacts runtime à exclure.
3. Vérifier la cohérence SOT avant commit : `known_repositories.yaml` (modifié) + 10 `sot/*.yaml` (untracked) + checksums de l'index — l'inventaire Phase 6 a déjà mesuré **5 MISMATCH de checksum** (L0/L1/L2/L3/L4) : ne pas committer un index trompeur ; décider (rec01) de régénérer les checksums depuis les fichiers réels **ou** (rec02) de committer SOT modulaire + index dans le même commit atomique avec checksums alignés, sous bail swarm `GOVERNANCE-HUB/SOT`.

### P1 — Partition en commits atomiques (un livrable = un commit, jamais `git add .`)

| Lot | Contenu | Commit |
|---|---|---|
| L-A Phase 6 CHECK HUB | `ADR/ADR-0230-hub-axis-check-hub.md`, `HUB_REGISTRY.yaml`, `CHECK_HUB_INDEX.md`, `MEMORY_POLE_INDEX.md` (M), `repos_poles_final.txt` (M), `multi-repo-governance.yaml` (M, §monitoring uniquement — vérifier que le diff ne contient que ce hunks), `scripts/hub_*.py` (4), `reports/phase6/` | `feat(hub): CHECK HUB registry + ADR-0230 (proposed, warn)` |
| L-B SOT modulaire | `known_repositories.yaml` (M) + `sot/*.yaml` + `sot/*.json` utiles + `sot/strate-guard.py` + schéma identité | `feat(sot): modular submanifests + index` — seulement si P0.3 tranché ; sinon lot différé et signalé comme dette |
| L-C Rapports phases 1-5 + scripts d'audit | `reports/phase1..5/`, `reports/*.md` racine, `scripts/audit-phase*.py/ps1`, `scripts/dax_inventaire_preuves.py`, `scripts/detect-gaps-dax.py`, `scripts/route_gaps_to_nexus.py`, `scripts/write_gap_proofs_dax.py`, `scripts/generer-identites.py`, `scripts/registre_integrations_dax.py` | `docs(reports): phases 1-5 artifacts` (revue contenu/secret avant stage) |
| L-D Inconnus à qualifier | `BREAKTHROUGHS/`, `MARKET/`, `SCORING/`, `PROOF_OF_REASONING/`, `schemas/proof-of-reasoning.schema.json`, `PRD-MOC-*` untracked, `ADR/ADR-2026-12-08-001-modularisation-sot-alpha.md`, `wal/induration.jsonl` | **Ne pas committer en l'état** : qualifier chaque dossier (owner/session d'origine, valeur, secrets) ; `wal/*.jsonl` = artefact runtime → `.gitignore` ou exclusion, jamais commit aveugle |
| Exclusions | `*.bak.*` (sot/stratum-index.json.bak.*), tout fichier généré temporaire | Rester untracked, ou `.gitignore` si politique repo le prévoit |

Modifiés hors Phase 6 à qualifier séparément avant tout lot : `.repo-identity.yaml`, `BOOT-STRAP/session-boot-sequence.md`, `PRD-MOC/PRD-MOC-CLINE-DEV-AUTONOMY-20261210.md`, `SWARM.yaml`, `config/mcp_deps.yaml`, `sot/L4-TOOLS.yaml` — ne pas les embarquer dans L-A.

### P2 — Validation humaine du partitionnement (gate avant staging)

Présenter à l'humain : le tableau P1 rempli avec les tailles P0, les hunks de `multi-repo-governance.yaml` et `known_repositories.yaml`, la liste L-D non qualifiée, et la décision P0.3 (checksums). **Aucun stage avant ce GO explicite** — c'est le verrou qui remplace le `git add` global.

### P3 — Branche et commits (workflow BDCP/KIVA, jamais `gh`)

1. `git checkout -b feat/hub-check-20261214` depuis `main` à jour (`fetch` + vérification `origin/main` en tête, protocole `git-remote-safety` : remote → branche → historique distant → push sans force). Nom conforme `feat/<jurisdiction>-<slug>-<id>` ; vérifier qu'aucune branche homonyme n'existe.
2. Staging **fichier par fichier** (jamais `git add .` ni `-A`) dans l'ordre P1 : L-A, puis L-B (si tranché), puis L-C (si qualifié). `git diff --cached --stat` relu avant chaque commit (règle preuve avant statut).
3. Message : conventional commits ; preuves jointes : sortie `hub_registry_check.py` (warn), YAML lint, gate ontologique — collées dans le corps du commit L-A ou en PR description.

### P4 — Validation pré-push (bloquant)

- `python scripts/hub_registry_check.py` → exit 0 (warn accepté, ADR toujours `proposed`).
- YAML : `HUB_REGISTRY.yaml`, `multi-repo-governance.yaml`, `known_repositories.yaml` + sous-manifestes parsés sans erreur.
- Cohérence SOT : somme `entry_count` == entrées réelles == 189 (ou valeur P0 mesurée), checksums alignés si L-B inclus.
- `git log --oneline -5` + `git status --short` : reste untracked = uniquement L-D/exclusions assumées, listées dans la PR.

### P5 — Push et PR via API GitHub directe

1. Push branche **sans force** : `git push -u origin feat/hub-check-20261214` (`push.autoSetupRemote` doit rester désactivé par la config BDCP : utiliser `-u` explicite).
2. PR via `POST https://api.github.com/repos/gerivdb/GOVERNANCE-HUB/pulls` (token keyring, jamais `gh`) ; §description : partition P1, validations P4, gates ouverts G1/G2, lots différés L-D.
3. Merge via API PUT `.../pulls/<N>/merge` seulement après relecture (`git diff origin/main...HEAD` + revue) ; jamais de merge direct sur `main` en local.
4. Post-merge : `git checkout main`, `git pull` (fetch explicite), vérifier `git log -3`, supprimer branche locale+distante (`pr-lifecycle-gate`).

### P6 — Repos corollaires (même discipline, commits séparés)

- **ONTOLOGY** : `concepts/hub.md`, `concepts/meta-monitoring.md`, entrées `hub`/`meta_monitoring` dans `core/term_registry.yaml` + `ONTOLOGY.yaml`, `meta_monitoring_preuve.json` — 1 commit `feat(ontology): hub + meta_monitoring terms`, gate `--strict` vert annexé.
- **govhub-sot-alignment** : `scripts/ontology_gate_allowlist.txt` (ajouts `code---list-extensions`, `git-branch--a`, `gh-repo-list`, `hub-registry`) — commit séparé, jamais mélangé au lot GOVERNANCE-HUB.
- Chaque repo corollaire suit P3–P5 indépendamment ; l'ordre recommandé : ONTOLOGY d'abord (la sémantique avant le registre qui la cite), puis GOVERNANCE-HUB, puis l'allowlist.

### Risques Phase 7

| Risque | Mitigation |
|---|---|
| Commit fourre-tout de 132 changements mélangés | Partition P1 + gate humain P2 ; staging fichier par fichier |
| Index SOT trompeur (checksums MISMATCH mesurés) | P0.3 : régénérer ou committer index+sous-manifestes ensemble, sous bail SOT |
| Secrets/artefacts runtime dans les untracked (L-D) | Qualification P0/P1 avant stage ; `wal/*.jsonl`, `*.bak` exclus par défaut |
| Écrasement distant / mauvais remote | `git-remote-safety` P3.1 : remote+branche+`origin/main` revus, push **sans force** |
| PR « gh » tentante | Workflow BDCP obligatoire : API directe token keyring + KIVA, `gh` interdit |
| Perte des phases 1-5 non commitées si on ne prend que L-A | L-C explicite en P1/P5 ; le rapport de PR liste ce qui reste local |

### Critère de fin Phase 7

`origin/main` de GOVERNANCE-HUB contient les lots validés (au minimum L-A), la PR est mergée via API, les restes locaux (L-D, exclusions, corollaires non traités) sont **listés** dans le rapport de merge — zéro changement « oublié » silencieux, comme pour les pôles de 2025.
