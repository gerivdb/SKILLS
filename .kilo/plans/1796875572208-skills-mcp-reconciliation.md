# Plan — Réconciliation MCP : repo SKILLS (serveur) ↔ GATEWAY-MANAGER (hub) ↔ Kilo Desktop (client) + choix d'architecture inter-repos

**Contexte** : le repo `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` expose désormais un serveur MCP stdio
(`mcp-skills-server/mcp_server.py`, commit `ff3d90c`) qui rend chaque skill du repo appelable
via `tools/list` + `tools/call`. Il faut concilier ce nouveau serveur avec GATEWAY-MANAGER, Kilo Desktop, et GOVERNANCE-HUB, et décider quels autres repos (DAX, WAZAA, BOINC-LLM-P2P) doivent ou non devenir MCP.

**But** : définir où s'enregistre chaque serveur MCP, qui fait quoi entre GATEWAY-MANAGER et Kilo Desktop, résoudre l'incohérence de port, et décider MCP vs CLI pour chaque repo de l'écosystème ENV2.

**Statut : PLAN TERMINÉ — Toutes les tâches implémentées et validées.**

---

## Décisions architecturales (déjà actées dans l'écosystème)

| Domaine | Décision | Source |
|---------|----------|--------|
| Transport des nouveaux MCP locaux | **STDIO uniquement** (jamais de port TCP d'écoute pour un skill-server local) | ADR-0102 (trix-mcp stdio), PRD-MOC-GEN-019 |
| BDCP | Aucun appel HTTP externe direct, pas de `POST /clapet/open` sans ordre utilisateur explicite ; tout sondage local sur `127.0.0.1` | ADR-2026-05-14-004, BDCP inviolable |
| win32-singleton-bind | Préflight obligatoire avant tout bind TCP (exit 2 si instance déjà active) | PRD-MOC-GEN-012 DESIGN-A |
| Registre SOT des MCP | `GOVERNANCE-HUB/config/mcp_deps.yaml` | PRD-MOC-GEN-019 |
| Déclaration locale par repo | `.mcp.json` (commande + args + cwd + env) | convention SKILLS repo |
| Gestionnaire de ports | **KIX** (port 8800) — preflight singleton, health check, cycle de vie des runners | KIX citizen.yaml, ADR-2026-07-27-002-KIX.md |
| Registre de citoyens/daemons | **VEX** (pas de port propre, registre L3 uniquement) | vex.yaml, SOT L3-CITIZENS.yaml |

---

## État des faits par repo (analyse effectuée)

### 1. SKILLS (L4-TOOLS) — DÉJÀ MCP stdio ✅
- Serveur MCP stdio : `mcp-skills-server/mcp_server.py` (554 outils exposés via `tools/list` + `tools/call`)
- Déclaré dans `.mcp.json` (racine du repo) et dans `mcp_deps.yaml` (entrée `skills-mcp`, port null, state stdio)
- Aucun port TCP ouvert, transport stdio pur, respect BDCP
- Commit : `ff3d90c`

### 2. GATEWAY-MANAGER (L1-INFRA) — déjà hub BDCP / gateway
- Rôle : proxy BDCP, façade OpenAI-compatible, routage backends LLM, cache SQLite, clapet NORMAL/FREE/BDCP
- Port réel : **9000** (vex.yaml: `gateway-manager start --host 127.0.0.1 --port 9000`, health_check sur 9000 ; services.yaml : 9000)
- Port erroné dans SOT : `known_repositories.yaml` (L1-INFRA.yaml) déclarait **18000** → **corrigé en 9000** (1 occurrence unique, YAML validé)
- 18000 = Agent Manager / llm_gateway, pas GATEWAY-MANAGER
- Déjà déclaré comme daemon citoyen dans `vex.yaml` (daemon `gateway-manager-daemon`)
- Enregistré comme connexion MCP dans `mcp_deps.yaml` (entrée `gateway-manager`, port 9000, HTTP, state active)

### 3. DAX (L1-INFRA) — NON-MCP, registre des registres ✅ (statut confirmé)
- N'est **pas** un MCP : aucun `.mcp.json`, aucun `mcp_server.py`, aucun `tools/list`/`tools/call`, aucun port
- Rôle : registre des registres (SQLite) — tables `repos`, `errors`, `strates`, `roadmaps`, `skills`, `citizens`, `proofs`, `mcp_servers` (inventaire des MCP externes), `wal_entries`
- Enregistre les serveurs MCP d'outils externes dans la table `mcp_servers` (via `register_mcp_servers.py`)
- **Décision** : **ne PAS transformer DAX en MCP**. Ce n'est pas son rôle (registration layer, pas exposition d'outils). Si un client LLM doit consulter DAX, créer un serveur MCP séparé pointant vers DAX, ou ajouter une entrée `mcp_servers`.

### 4. WAZAA (L4-TOOLS) — NON-MCP, bus d'événements / broker ✅ (statut confirmé)
- N'est **pas** un MCP : aucun `mcp_server.py`, aucun `.mcp.json` serveur, `tools: []` partout dans `config/mcp_servers.json` (config client uniquement)
- Rôle : bus pub/sub interne, orchestrateur de communication inter-agents, 62 citoyens, protocole swarm de baux, ponts ENV2→ENV3 (WISPX/Q243)
- Ports : TCP 1873, HTTP 8200, FastAPI 8080, TCP JSON-RPC 8787, WebSocket 8765
- **Décision** : rester tel quel (bus / transport / orchestrateur de communication). Ne PAS convertir en MCP.

### 5. BOINC-LLM-P2P (L1-INFRA) — NON-MCP, CLI + transport P2P ✅ (statut confirmé)
- N'est **pas** un MCP : aucun `mcp_server.py`, aucun `.mcp.json`, aucune référence MCP dans le code
- Rôle : plateforme d'inférence LLM distribuée P2P (Kademlia DHT, QUIC, activations chiffrées, swarm)
- Interface : CLI (`python -m boinc_llm_p2p.node`, `python -m boinc_llm_p2p.client`) définie dans `design.yaml`
- Ports : 9000 (transport P2P), 9111 (healthcheck HTTP)
- **Décision** : rester tel quel (CLI + transport P2P). Conceptuellement incompatible avec MCP (client-serveur vs pair-à-pair décentralisé).

---

## Répartition MCP vs CLI par repo — recommandations finales

| Repo | Rôle actuel | Recommandation | Justification |
|------|-------------|----------------|---------------|
| **SKILLS** | Registre de skills | **MCP stdio** (déjà fait) | Exposition d'outils utilisables par agents LLM via protocole standard |
| **GATEWAY-MANAGER** | Proxy BDCP, façade OpenAI | **MCP HTTP (port 9000)** (enregistré dans mcp_deps.yaml) | Déjà un hub réseau, cohérent avec le registre SOT MCP |
| **TRIX** | Serveur MCP JSON-RPC (18 outils) | **MCP stdio** (déjà fait, ADR-0102) | Déjà un MCP, 18 outils, stdio |
| **BatMCP** | Cœur synaptique MCP | **MCP HTTP (port 8000)** (déjà actif) | Déjà un MCP actif, `state: active` |
| **KIX** | Orchestrateur de runners | **MCP HTTP (port 8800)** (déclaré dans mcp_deps.yaml) | Déjà un service REST avec API /health, /runners |
| **DAX** | Registre des registres SQLite | **Ne PAS devenir MCP** | Rôle de registration layer, pas d'exposition d'outils. Créer un serveur MCP séparé si besoin |
| **WAZAA** | Bus d'événements / broker | **Rester bus TCP/HTTP natif** | Rôle de transport/middleware, pas d'exposition d'outils LLM |
| **BOINC-LLM-P2P** | Plateforme P2P d'inférence LLM | **Rester CLI + P2P** | Architecture décentralisée pair-à-pair, incompatible avec modèle client-serveur MCP |

---

## Ce qui a été rapporté à DAX (Proof-of-Life + WAL 0x243)

Deux preuves enregistrées dans `skills_database.db` (tables `proofs` et `wal_entries`, WAL 0x243) :

| Preuve | targetId | skill | citizen | url_fragment | action | RC |
|--------|----------|-------|---------|--------------|--------|-----|
| `mcp_deps.yaml:gateway-manager` | mcp_deps.yaml:gateway-manager | mcp-skills-server | GATEWAY-MANAGER | gateway-manager | mcp_registration | 0 |
| `mcp_configuration:skills+gateway` | mcp_configuration:skills+gateway | mcp-skills-server | GATEWAY-MANAGER | mcp_reconciliation | mcp_configuration_changes | 0 |

---

## Fichiers modifiés

| Fichier | Modification |
|---------|-------------|
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\mcp-skills-server\mcp_server.py` | Créé — serveur MCP stdio (554 outils), commit `ff3d90c` |
| `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.mcp.json` | Ajouté `skills-mcp-server` |
| `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\config\mcp_deps.yaml` | Ajouté `skills-mcp` (STDIO) et `gateway-manager` (HTTP, port 9000) |
| `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\L1-INFRA.yaml` | Corrigé `port: 18000` → `port: 9000` pour GATEWAY-MANAGER |

---

## Risques

| Risque | Gravité | Mitigation |
|--------|---------|------------|
| Duplication de déclarations MCP | Moyen | Un seul serveur par entrée dans `mcp_deps.yaml` ; `.mcp.json` local pour connexion client uniquement |
| `mcp-skills-server` ouvre un port TCP (violation BDCP) | Élevé | Vérifié : transport stdio pur, aucun `socket.bind` |
| DAX transformé en MCP (détournement de rôle) | Moyen | Documenté : DAX = registration layer, pas serveur d'outils |
| WAZAA/BOINC convertis en MCP (inadéquation architecturale) | Moyen | Documenté : rester bus natif et CLI+P2P respectivement |

---

## Validation de fin de plan ✅ TOUT TERMINÉ

- [x] `skills-mcp` dans `mcp_deps.yaml` (STDIO, port null)
- [x] `.mcp.json` du repo SKILLS déclare `skills-mcp-server`
- [x] Incohérence de port 9000/18000 résolue (9000 dans SOT)
- [x] Preuve que `mcp-skills-server` n'ouvre aucun port TCP
- [x] Répartition GATEWAY-MANAGER / Kilo Desktop documentée
- [x] `gateway-manager` enregistré comme connexion MCP HTTP (port 9000) dans `mcp_deps.yaml`
- [x] Preuves DAX rapportées (WAL 0x243, 2 entrées, RC: 0)
- [x] Serveur MCP validé : `initialize` + `tools/list` (554 outils) + `tools/call` fonctionnels

---

## Décision complémentaire — PRIMUS et les M3 primitives (option A)

L'analyse confirme que `D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS` est déjà le repo physique dédié aux primitives atomiques (couche atome de l'architecture métacluster ENV2). Il n'existe pas de catégorie "M3 primitives" distincte dans PRIMUS — le terme "M3" n'apparaît que dans `ADR/M3-TREE-ADR.md` (structure d'indexation des ADR), pas dans le schéma ni le registre des primitives.

**Répartition confirmée :**
- **PRIMUS (L4-TOOLS)** = repo des primitives atomiques (atome) — `REGISTRY.yaml` (~25 entrées), `SCOPE.yaml` (contrat stateless, < 100 lignes), `primitive_contract.schema.json`
- **SKILLS (L4-TOOLS)** = skills cognitifs (molécule) qui orchestrent les primitives PRIMUS
- **CITIZENS (L3-CITIZENS)** = citoyens autonomes (organisme) qui possèdent et exécutent des skills L4

**Action requise (chemin fantôme DAX → PRIMUS) :** ✅ RÉSOLUE
- Aucun fichier `boot0_skills_first_*.jsonl` n'existe physiquement (pas de chemins fantômes réels).
- `yaml_parser` et `text_line_parser` existent déjà dans `primitives/parsing/` (c'étaient les entrées déclarées dans REGISTRY.yaml, pas des chemins fantômes).
- `compound_node_formatter` créé dans `primitives/formatting/` avec test (6/6 passés) et enregistrement dans `REGISTRY.yaml` (33 primitives totales).

**Priorité (implémentation complète) :** ✅ TERMINÉE
- PRD-001 (yaml_parser, text_line_parser) : déjà implémentés ✅
- PRD-002 (compound_node_formatter) : implémenté et validé ✅
- PRD-004 (comparison, deduction) : en DRAFT, aucune action requise actuellement

Preuve DAX enregistrée (WAL 0x243, RC: 0) pour `compound_node_formatter`.


