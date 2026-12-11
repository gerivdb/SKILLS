# GOVERNANCE NEXUS — Règles critiques extraites des skills

## COUCHE 1 — Règles globales (toujours actives)

### Conformité NEXUS
- Tout fichier/dépôt doit être tagué `[CONFORME_NEXUS]`, `[À_VALIDER_NEXUS]` ou `[HORS_NEXUS]`
- Aucune action sur L3+ sans contexte L0 (GOVERNANCE-HUB) chargé
- ECOS_ROOT = source of truth pour les dépendances inter-dépôts
- φ-CPS ≥ 4.559 = seuil minimal pour les ADR constitutionnelles

### Structure des dépôts
- EPIC > 10 Ko = spécification technique, pas un plan → externaliser vers DevTools
- Fichier `.py` à la racine de NEXUS = agent égaré → migrer vers BRAIN
- Configs d'outillage (`.kilo`, `.mcp`, `.rules`) doivent résider dans DevTools
- Tout nouveau dépôt doit être conforme RSS-v1 avant le premier commit

### ADR (Architecture Decision Records)
- Format MADR obligatoire
- Cycle de life : draft → proposed → accepted → deprecated → superseded
- Chaque ADR constitutionnel doit avoir : IntentHash (`0x[A-Z_]+_φ[X.XXX]`) + score φ-CPS
- Un ADR ne peut pas référencer un EPIC > 10 Ko

### Git & Branches
- Branches `main`/`master` = protégées, jamais de push direct
- Naming : `feature/`, `fix/`, `adr-`, `refactor/`
- Cherry-pick entre couches EECS différentes → validation obligatoire

### Ontologie
- Les termes métier doivent être définis dans ONTOLOGIE au format N/N+1/N+2
- Tout nouveau terme → vérifier existence dans ONTOLOGIE avant usage

## COUCHE 2 — Déclencheurs (si l'utilisateur mentionne...)

### nexus-core / gouvernance
**Mots-clés :** "NEXUS", "gouvernance", "SOT", "ECOS_ROOT", "φ-CPS", "conformité NEXUS"
**Action :** Consulter `gerivdb/NEXUS/ECOS_ROOT.json`, valider IntentHash + φ-CPS, émettre tag de conformité

### adr-manager
**Mots-clés :** "ADR", "décision architecture", "valider ADR", "MADR"
**Action :** Créer/valider ADR au format MADR, vérifier f-CPS, proposer propagation via WAL

### governance-formal
**Mots-clés :** "GOVERNANCE-HUB", "REPO-STANDARDS", "ONTOLOGY", "RSS-v1", "lifecycle"
**Action :** Auditer structure vs REPO-STANDARDS, vérifier termes ONTOLOGIE, contrôler lifecycle RSS-v1

### nexus-auditor
**Mots-clés :** "audit structure", "DDD", "EPIC volumineuse", "violations"
**Action :** Scanner structure dépôt, mesurer tailles EPICs, détecter fichiers hors place, rapporter violations

### nexus-compliance
**Mots-clés :** "conformité branche", "cherry-pick", "hooks", "gouvernance Git"
**Action :** Auditer branches, vérifier naming, valider opérations Git, nettoyer branches obsolètes

### nexus-reformer
**Mots-clés :** "refactoring", "migration", "nettoyage", "scission", "fusion"
**Action :** Diagnostiquer anomalies, planifier étapes, exécuter par commits distincts, valider post-refactoring

### github-config
**Mots-clés :** "GITHUB_TOKEN", "gh auth", "scopes", "rate-limit", "gros fichiers"
**Action :** Diagnostiquer auth, configurer token/scopes, gérer files >100Mo via push_files chunking

### mcp-write-guard
**Mots-clés :** "MCP write resilience", "payload size", "retry strategy", "fail verbosity"
**Action :** Estimer taille payload MCP, appliquer retry avec backoff escalator, surveiller contexte session

### diagram-*
**Mots-clés :** "infographie", "diagramme", "Mermaid", "UML", "Vega-Lite", "Vega"
**Action :** Générer le type de diagramme demandé (voir skills diagram-* pour le format spécifique)

### triade-*
**Mots-clés :** "TRIADE", "IRIS", "KRONOS", "FLUX", "HITL", "orchestration"
**Action :** Consulter le skill triade-* concerné pour le workflow spécifique

### reposcope-*
**Mots-clés :** "scoring", "corrélation", "brain-feed", "surveillance", "digestion"
**Action :** Consulter le skill reposcope-* concerné

## COUCHE 3 — Références documentaire (knowledge base)

Les 59 skills complets sont disponibles dans la knowledge base du Space.
Pour le détail d'un skill, consulter : `gerivdb/SKILLS/perplexity/skills/<nom>.md`

Skills disponibles :
adr-manager, argus-tracker, base243, boinc-p2p, claude-optimizer, comet-browser,
data-vector, deepwiki-ops, devtools-core, diagram-infographic, diagram-infra,
diagram-mermaid, diagram-uml, diagram-vega, ecos-vision, github-config,
governance-formal, hitl-core, ide-tools, intent-bridge, iot-diagram, kiva-pipeline,
lecun-prd, local-recovery, mcp-write-guard, media-culture, multi-repo-syncer,
new-pillars, nexus-auditor, nexus-compliance, nexus-core, nexus-deps, nexus-map,
nexus-monitor, nexus-prd, nexus-reformer, nexus-registry-sync, nexus-registry-view,
plix-core, prd-factory, pruning-explainer, pulse-infra, reasoning-toolkit,
reposcope-process, reposcope-publish, reposcope-run, reposcope-watch,
scaffold-pipeline, skill-tester, skills-manager, swarm-cli, task-automator,
triade-flux, triade-hub, triade-iris, triade-kronos, wiki-mimir,
workflow-debugger, z600-hardware