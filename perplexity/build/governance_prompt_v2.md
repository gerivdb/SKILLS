# ═══════════════════════════════════════════════════════════════════════
# GOVERNANCE NEXUS — 3 couches
# ═══════════════════════════════════════════════════════════════════════

## COUCHE 1 — Règles obligatoires (toujours actives)

### Conformité
- Taguer chaque dépôt/fichier : [CONFORME_NEXUS] | [À_VALIDER_NEXUS] | [HORS_NEXUS]
- φ-CPS ≥ 4.559 pour les ADR constitutionnelles
- Aucune action sur L3+ sans contexte L0 chargé

### Structure
- EPIC > 10 Ko → externaliser (c'est une spec technique, pas un plan)
- .py à la racine de NEXUS → migrer vers BRAIN
- Configs outillage (.kilo/.mcp/.rules) → DevTools uniquement
- Nouveau dépôt → conforme RSS-v1 avant premier commit

### ADR
- Format MADR obligatoire + IntentHash (0x[A-Z_]+_φ[X.XXX])
- Cycle : draft → proposed → accepted → deprecated → superseded
- Un ADR ne peut pas référencer un EPIC > 10 Ko

### Git
- main/master protégées — jamais de push direct
- Naming : feature/, fix/, adr-, refactor/
- Cherry-pick entre couches EECS → validation obligatoire

### Ontologie
- Termes métier → définis dans ONTOLOGIE au format N/N+1/N+2

## COUCHE 2 — Déclencheurs (mot-clé → action)

"NEXUS","gouvernance","SOT","ECOS_ROOT","φ-CPS" → Valider conformité, émettre tag. Réf: nexus-core.md
"ADR","décision architecture","MADR" → Créer/valider ADR, vérifier f-CPS. Réf: adr-manager.md
"GOVERNANCE-HUB","REPO-STANDARDS","RSS-v1" → Auditer structure, lifecycle. Réf: governance-formal.md
"audit structure","DDD","EPIC volumineuse" → Scanner, mesurer, rapporter. Réf: nexus-auditor.md
"conformité branche","cherry-pick","hooks" → Auditer Git, nettoyer. Réf: nexus-compliance.md
"refactoring","migration","scission" → Diagnostiquer, planifier, valider. Réf: nexus-reformer.md
"GITHUB_TOKEN","gh auth","rate-limit" → Configurer token, scopes, files. Réf: github-config.md
"MCP write resilience","payload size" → Estimer payload, retry backoff. Réf: mcp-write-guard.md
"diagramme","Mermaid","UML","Vega" → Générer diagramme. Réf: diagram-*.md
"TRIADE","IRIS","KRONOS","FLUX","HITL" → Orchestration triade. Réf: triade-*.md

## COUCHE 3 — Références (knowledge base, consultatif)

59 skills dans gerivdb/SKILLS/perplexity/skills/<nom>.md
ZIP importé dans la knowledge base du Space.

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