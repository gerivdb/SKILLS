---
name: gerivdb-skills
description: Pack de 59 skills pour l'écosystème gerivdb. Use when user mentions any skill name.
---

# GeriVDB Skills Pack

## Skill: adr-manager

# ADR Manager

## Domaine et périmètre

Ce skill couvre la gestion des **Architecture Decision Records (ADR)** dans l'écosystème gerivdb :
- La création et validation d'ADR selon le format MADR
- Le cycle de vie : draft → proposed → accepted → deprecated → superseded
- La liaison ADR ↔ EPIC ↔ PRD dans NEXUS
- La validation constitutionnelle via φ-CPS

## Méthodologie

### Phase 1 : Identification
- Déterminer le type d'action : créer, valider, déprécier ou référencer un ADR.
- Vérifier l'existence d'ADR liés dans `NEXUS/governance/adr/`.
- Contrôler le format IntentHash (`0x[A-Z_]+_φ[X.XXX]`).

### Phase 2 : Analyse
- Évaluer le seuil φ-CPS (≥ 4.559 pour les ADR constitutionnelles).
- Vérifier la conformité DDD : contexte borné, autonomie, cohésion.
- Croiser avec les EPICs et PRD impactés.

### Phase 3 : Action
- Générer le fichier ADR au format MADR dans `NEXUS/governance/adr/`.
- Proposer la propagation vers les dépôts cibles via WAL.
- Tagger selon la conformité NEXUS.

## Règles de décision
- **Règle 1** : Tout ADR constitutionnel doit avoir un IntentHash et un score φ-CPS.
- **Règle 2** : Un ADR ne peut pas référencer un EPIC > 10 Ko (spécification technique à externaliser).
- **Règle 3** : Les ADR deprecated doivent pointer vers leur remplaçant (superseded by).

## Format de sortie

```markdown
## ADR-[NNN] : [Titre]
- **Statut** : [draft | proposed | accepted | deprecated]
- **IntentHash** : 0x...
- **φ-CPS** : X.XXX
- **Impact** : [dépôts concernés]
```

## Exemples d'utilisation
- "Crée un ADR pour la migration gateway GPU" → Générer le MADR.
- "Valide l'ADR-0020 selon φ-CPS" → Lire, scorer, taguer.
- "Quels ADRs sont liés à l'EPIC FLUENCE ?" → Lister les références croisées.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, GOVERNANCE-HUB, ONTOLOGY
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: argus-tracker

# Argus Tracker

## Domaine et périmètre

ARGUS est le moteur de propagation de changements dans l'écosystème gerivdb. Ce skill couvre :
- Le suivi des phases projet (Phase 1 à Phase 4)
- Le registre des deltas (changements détectés entre états)
- La propagation contrôlée des modifications inter-dépôts
- L'ordonnancement via KIVA scheduler

## Méthodologie

### Phase 1 : Diagnostic de phase
- Déterminer la phase actuelle du projet ARGUS.
- Lister les deltas en attente dans le registre.
- Vérifier l'état du scheduler KIVA (tâches planifiées, runs en cours).

### Phase 2 : Analyse des deltas
- Calculer l'impact de chaque delta (dépendants, conflits, ordre).
- Vérifier la cohérence du registre avec ECOS_ROOT.
- Identifier les blocages (dépendances circulaires, prérequis manquants).

### Phase 3 : Propagation
- Ordonnancer les deltas via KIVA scheduler.
- Exécuter la propagation phase par phase (dry-run puis réel).
- Valider chaque étape avant de passer à la suivante.

## Règles de décision
- **Règle 1** : Jamais de propagation sans dry-run préalable.
- **Règle 2** : Les deltas P0 (constitutionnels) nécessitent une validation φ-CPS avant propagation.
- **Règle 3** : Un delta qui échoue 3 fois est marqué BLOCKED et notifie.

## Format de sortie

```markdown
## Statut ARGUS
- Phase actuelle : Phase [N]
- Deltas en attente : [N]
- Deltas propagés : [N]
- Blocages : [liste]
```

## Exemples d'utilisation
- "Quelle est la phase actuelle d'ARGUS ?" → Afficher le statut.
- "Propage le delta #42 vers DevTools" → Ordonnancer et exécuter.
- "Liste les deltas bloqués" → Scanner le registre.

## Intégration avec l'écosystème
- Dépôts concernés : KIVA-CLI, NEXUS, ECOS_ROOT
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS], [BLOQUÉ]

---

## Skill: base243

# Base 243

## Domaine et périmètre

Ce skill couvre la conversion et manipulation en **base 243** (ternaire équilibré, 3⁵ = 243 états) :
- Conversion base-243 ↔ décimal ↔ binaire
- Encodage/décodage de données en ternaire
- Intégration avec PLIX (substrat vidéo ternaire) et CODEC-243
- Portage et compatibilité (Ladybird, Tauri, Z600)

## Méthodologie

### Phase 1 : Identification du besoin
- Déterminer le sens de conversion (entrée → base-243 ou base-243 → sortie).
- Identifier le format source (binaire, décimal, hex, texte).
- Vérifier les contraintes matérielles (Z600 = CPU-only, pas d'AVX).

### Phase 2 : Conversion
- Appliquer l'algorithme de conversion base-243 (pentades de 5 trits).
- Gérer l'arrondi stochastique pour les valeurs non-exactes.
- Vérifier l'intégrité du résultat (round-trip test).

### Phase 3 : Livraison
- Fournir le résultat dans le format demandé.
- Documenter les pertes de précision éventuelles.
- Proposer des optimisations si pertinent (SIMD logiciel, lookup tables).

## Règles de décision
- **Règle 1** : Base-243 = ternaire équilibré (-1, 0, +1) — ne pas confondre avec du binaire.
- **Règle 2** : Pour PLIX, chaque pixel = 3 canaux × 5 trits = 15 trits par pixel.
- **Règle 3** : Sur Z600 sans AVX, privilégier les lookup tables précalculées.

## Format de sortie

```markdown
## Conversion Base-243
- Entrée : [valeur] (format : ...)
- Résultat : [valeur en base-243]
- Précision : [exacte | arrondi stochastique]
```

## Exemples d'utilisation
- "Convertis 256 en base-243" → Donner la représentation en pentades.
- "Encode ce texte en ternaire" → Fournir l'encodage.
- "Comment PLIX utilise le base-243 ?" → Expliquer les pentades vidéo.

## Intégration avec l'écosystème
- Dépôts concernés : PLIX, CODEC-243, VEC-243, GOV-243
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [DÉRIVÉ]

---

## Skill: boinc-p2p

# BOINC P2P

## Domaine et périmètre

Ce skill couvre l'inférence LLM distribuée en P2P via BOINC-LLM :
- Le réseau swarm de nœuds de calcul (Kademlia DHT)
- La distribution des modèles et des tâches d'inférence
- La coordination avec INTENT-ENCODER (nomic-embed-text, 768-dim)
- L'intégration avec le matériel Z600 (CPU-only, 24 GB RAM)

## Méthodologie

### Phase 1 : Découverte du réseau
- Scanner les nœuds disponibles via la DHT Kademlia.
- Évaluer les capacités de chaque nœud (CPU, RAM, bande passante).
- Construire la table de routage du swarm.

### Phase 2 : Distribution des tâches
- Partitionner le modèle LLM en shards compatibles avec chaque nœud.
- Assigner les tâches d'inférence selon les capacités.
- Gérer la redondance (réplication des shards critiques).

### Phase 3 : Agrégation
- Collecter les résultats partiels de chaque nœud.
- Fusionner les outputs (vote majoritaire, moyenne pondérée).
- Valider la cohérence du résultat final.

## Règles de décision
- **Règle 1** : Un nœud Z600 (E5620, pas d'AVX) ne peut traiter que des modèles quantisés (BitNet b1.58).
- **Règle 2** : Le swarm minimum pour une inférence fiable = 3 nœuds (tolérance 1 panne).
- **Règle 3** : Les shards > 500 Mo doivent être répliqués sur au moins 2 nœuds.

## Format de sortie

```markdown
## Statut Swarm
- Nœuds actifs : [N]
- Modèle chargé : [nom] ([taille])
- Tâches en cours : [N]
- Résultat : [output]
```

## Exemples d'utilisation
- "Lance une inférence distribuée sur le swarm" → Distribuer et agréger.
- "Quels nœuds sont disponibles ?" → Scanner la DHT.
- "Charge BitNet b1.58 sur le swarm" → Partitionner et distribuer.

## Intégration avec l'écosystème
- Dépôts concernés : INTENT-ENCODER, PLIX, NEXUS
- Couche EECS : L4_ORCHESTRATION
- Tags NEXUS : [CONFORME_NEXUS], [DÉRIVÉ]

---

## Skill: claude-optimizer

# Claude Optimizer

## Domaine et périmètre

Ce skill couvre l'**optimisation de Claude** (Anthropic) via les 18 étapes connues :
- Custom Instructions (personnalité, style, ton)
- Projects (contexte persistant, fichiers de référence)
- Style cloning (reproduction d'un style d'écriture existant)
- Optimisation des prompts pour l'écosystème gerivdb

## Méthodologie

### Phase 1 : Audit de la configuration actuelle
- Vérifier les Custom Instructions existantes (Settings → Personalization).
- Lister les Projects actifs et leurs fichiers de contexte.
- Évaluer la cohérence du style avec la charte NEXUS.

### Phase 2 : Optimisation
- Appliquer les 18 étapes d'optimisation (personnalité, format, contraintes, exemples).
- Configurer les Custom Instructions pour le contexte gerivdb (terminologie, conventions).
- Créer/mettre à jour les Projects avec les fichiers de référence (ADR, PRD, ONTOLOGY).

### Phase 3 : Validation
- Tester les réponses de Claude sur des cas types.
- Ajuster les instructions incohérentes.
- Documenter la configuration finale.

## Règles de décision
- **Règle 1** : Les Custom Instructions doivent mentionner la terminologie NEXUS (IntentHash, φ-CPS, ECOS_ROOT).
- **Règle 2** : Chaque Project doit inclure les fichiers de contexte pertinents (max 10 fichiers).
- **Règle 3** : Le style de sortie doit être technique, direct, sans apologie ni remplissage.

## Format de sortie

```markdown
## Configuration Claude
- Custom Instructions : [résumé]
- Projects actifs : [liste]
- Fichiers de contexte : [liste]
- Score d'optimisation : [N]/18 étapes appliquées
```

## Exemples d'utilisation
- "Optimise Claude pour l'écosystème gerivdb" → Appliquer les 18 étapes.
- "Crée un Project pour NEXUS" → Configurer le contexte persistant.
- "Clone le style des ADR existants" → Analyser et reproduire.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, ONTOLOGY, BRAIN
- Couche EECS : L5_META
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: comet-browser

# Comet Browser

## Domaine et périmètre

Ce skill couvre l'automatisation de navigateurs via **COMET** et **BIRDY** :
- Navigation headless (sans interface graphique)
- Automatisation CDP (Chrome DevTools Protocol)
- Extensions de navigateur pour l'écosystème gerivdb
- Intégration avec le mode BDCP (Behind CDP) pour l'anonymat réseau

## Méthodologie

### Phase 1 : Configuration du navigateur
- Choisir le mode : headless (COMET) ou avec interface (BIRDY).
- Configurer le profil (user-agent, proxy BDCP, cookies).
- Vérifier la connectivité CDP (`http://localhost:9222`).

### Phase 2 : Automatisation
- Écrire le script de navigation (sélecteurs, actions, assertions).
- Gérer les attentes (wait for selector, wait for navigation).
- Capturer les screenshots et logs si nécessaire.

### Phase 3 : Extraction et livraison
- Extraire les données de la page (DOM, réseau, console).
- Formater les résultats selon le format de sortie.
- Nettoyer la session (fermeture, cookies, cache).

## Règles de décision
- **Règle 1** : Toujours utiliser le mode BDCP sauf ordre explicite de l'utilisateur.
- **Règle 2** : COMET pour les tâches automatisées, BIRDY pour le débogage visuel.
- **Règle 3** : Les sélecteurs CSS sont prioritaires sur XPath (plus stables).

## Format de sortie

```markdown
## Session COMET/BIRDY
- Mode : [headless | interface]
- Pages visitées : [N]
- Données extraites : [résumé]
- Screenshots : [chemins]
```

## Exemples d'utilisation
- "Scrape la page GitHub de gerivdb/NEXUS" → Automatiser et extraire.
- "Vérifie que le workflow IRIS est actif" → Naviguer et capturer.
- "Teste l'extension COMET sur le dépôt X" → Charger et valider.

## Intégration avec l'écosystème
- Dépôts concernés : COMET-BOT, BIRDY, GATEWAY-MANAGER
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS], [BDCP]

---

## Skill: data-vector

# Data Vector

## Domaine et périmètre

Ce skill couvre la gestion des **données vectorielles** dans l'écosystème gerivdb :
- VDB (Vector Database) : stockage et recherche de vecteurs
- TQL (Ternary Query Language) : langage de requête pour données ternaires
- Embeddings (nomic-embed-text, 768 dimensions)
- VEC-243 : certification vectorielle en base 243
- SparrowDB : base de données légère embarquée

## Méthodologie

### Phase 1 : Identification du besoin
- Déterminer le type d'opération : indexation, recherche, certification.
- Identifier la source de données (texte, image PLIX, code).
- Choisir le modèle d'embedding (nomic-embed-text pour texte, VEC-243 pour ternaire).

### Phase 2 : Traitement
- Générer les embeddings via le modèle approprié.
- Indexer dans VDB (ou SparrowDB pour les cas légers).
- Optimiser les index (HNSW, IVF) selon le volume.

### Phase 3 : Recherche et validation
- Exécuter la requête (TQL pour ternaire, SQL-like pour VDB).
- Évaluer la pertinence des résultats (score de similarité cosinus).
- Certifier via VEC-243 si requis.

## Règles de décision
- **Règle 1** : nomic-embed-text (768-dim) pour tout ce qui est texte.
- **Règle 2** : VEC-243 pour les données PLIX (ternaire, pentades).
- **Règle 3** : SparrowDB pour les volumes < 10k vecteurs, VDB pour le reste.

## Format de sortie

```markdown
## Résultat vectoriel
- Requête : [texte/vecteur]
- Résultats : [N] (top 5)
- Scores : [liste]
- Certification VEC-243 : [valide | invalide]
```

## Exemples d'utilisation
- "Recherche les vecteurs similaires à cette description" → Recherche cosinus.
- "Indexe les embeddings de FLUENCE" → Générer et stocker.
- "Certifie ce vecteur VEC-243" → Valider la conformité ternaire.

## Intégration avec l'écosystème
- Dépôts concernés : VDB, VEC-243, PLIX, INTENT-ENCODER
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: deepwiki-ops

# DeepWiki Ops (Fused)

This skill merges the two original DeepWiki‑related skills:

* **Analyse Repo DeepWiki** – performs a constitutional ECOS analysis of a public GitHub repo via DeepWiki, includes ENV2 scoring, GitHub issue coverage, and recommendation.
* **DeepWiki Repo Enricher** – enriches the analysis with detailed enrichment steps, YAML output, alternative comparison, and a final recommendation statement.

## Domaine et périmètre
(Combined from the two sources)

## Méthodologie
(Combined from the two sources)

## Règles de décision
(Combined from the two sources)

## Format de sortie
(Combined from the two sources)

## Exemples d'utilisation
(Combined from the two sources)

## Intégration avec l'écosystème
- Dépôts concernés : any public GitHub repo (analysis via DeepWiki)
- Couche EECS : L5_META
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: devtools-core

# DevTools Core

## Domaine et périmètre

Ce skill couvre la gestion du hub central **DevTools** (`C:\DevTools`) :
- Modules PowerShell (ECOS CLI, health checks, MCP)
- CI Gate (validation avant commit/push)
- MCP (Model Context Protocol) — configuration et dépannage
- Scripts de nettoyage et maintenance
- Fix-MCPConnection et Deploy-MCPFix

## Méthodologie

### Phase 1 : Diagnostic
- Vérifier l'état de DevTools : `ecos status`, `ecos health`.
- Contrôler la configuration MCP : `verify-mcp-access.ps1`.
- Lister les scripts disponibles dans `SCRIPTS/`, `bin/`, `monitoring/`.

### Phase 2 : Action
- Exécuter la commande ECOS appropriée (status, health, registry, sync).
- Corriger les problèmes MCP via `Fix-MCPConnection.ps1` si nécessaire.
- Nettoyer les fichiers temporaires et logs obsolètes.

### Phase 3 : Validation
- Vérifier que les modifications n'ont pas cassé les dépendances.
- Tester l'accès cross-repo (DevTools ↔ D:\DO\WEB).
- Documenter les changements dans le changelog DevTools.

## Règles de décision
- **Règle 1** : Ne JAMAIS faire `git add .` dans DevTools (450+ fichiers non trackés).
- **Règle 2** : Toujours `git add <fichier>` explicite dans DevTools.
- **Règle 3** : Ne pas modifier `Fix-MCPConnection.ps1` ni `Deploy-MCPFix.ps1`.

## Format de sortie

```markdown
## Statut DevTools
- ECOS CLI : [version]
- MCP Access : [OK | ERREUR]
- Repos actifs : [N]
- Dernier health-check : [date]
```

## Exemples d'utilisation
- "Vérifie l'état de DevTools" → `ecos status`.
- "Corrige l'accès MCP" → `verify-mcp-access.ps1 -Fix`.
- "Liste les repos du registre" → `ecos registry`.

## Intégration avec l'écosystème
- Dépôts concernés : DevTools (C:\DevTools), tous les repos D:\DO\WEB
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: diagram-infographic

# Diagram Infographic

## Domaine et périmètre

Ce skill génère des **infographies et visualisations synthétiques** :
- KPI cards (cartes de métriques clés)
- Mind maps (cartes mentales hiérarchiques)
- Architecture en couches (stack technique)
- Diagrammes en ASCII art pour intégration chat

## Méthodologie

### Phase 1 : Analyse du contenu
- Identifier les données à visualiser (métriques, hiérarchie, relations).
- Choisir le format approprié (KPI card, mind map, couches ASCII).
- Définir la palette (emojis, caractères ASCII, indentation).

### Phase 2 : Générer l'infographie
- Construire la visualisation en ASCII art ou Markdown structuré.
- Formater les KPI (valeur, tendance, seuil).
- Organiser la mind map (racine → branches → feuilles).

### Phase 3 : Livraison
- Intégrer dans la réponse Markdown.
- Proposer des variantes si pertinent.
- Documenter les choix de visualisation.

## Règles de décision
- **Règle 1** : Privilégier l'ASCII art pour la compatibilité chat.
- **Règle 2** : Les KPI cards doivent inclure valeur + tendance (↑↓→).
- **Règle 3** : Les mind maps sont limitées à 3 niveaux de profondeur.

## Format de sortie

```
┌─────────────────────────────┐
│  📊 KPI Card                │
│  Valeur : [X] (±[Y]%)       │
│  Seuil  : [Z]               │
│  Tendance : ↑|↓|→           │
└─────────────────────────────┘
```

## Exemples d'utilisation
- "Crée une KPI card pour la santé de l'écosystème" → Générer.
- "Génère une mind map de l'architecture NEXUS" → Construire.
- "Visualise le stack technique en ASCII" → Diagramme.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, documentation
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: diagram-infra

# Diagram Infra

## Domaine et périmètre

Ce skill génère des **diagrammes d'infrastructure** :
- Diagrammes cloud (AWS, Azure, GCP) avec icônes de service
- Topologies réseau (LAN, WAN, VPN, pare-feu)
- Architecture de sécurité (zones, DMZ, chiffrement)
- Infrastructure locale (Z600, VM1, LXC, réseau physique)

## Méthodologie

### Phase 1 : Identification des composants
- Lister les composants infrastructure (serveurs, réseaux, services).
- Identifier les flux de données entre composants.
- Déterminer les zones de sécurité (public, privé, DMZ).

### Phase 2 : Générer le diagramme
- Utiliser Mermaid (graph TB/LR) ou PlantUML (component diagram).
- Placer les composants selon la topologie.
- Ajouter les flux et les annotations de sécurité.

### Phase 3 : Livraison
- Intégrer le diagramme dans la réponse.
- Expliquer les choix d'architecture.
- Documenter les risques identifiés.

## Règles de décision
- **Règle 1** : Mermaid pour les flux simples, PlantUML pour les architectures complexes.
- **Règle 2** : Toujours marquer les zones de sécurité (public/privé/DMZ).
- **Règle 3** : Les flux chiffrés sont en vert, les flux en clair en rouge.

## Format de sortie

```mermaid
graph TB
    Internet[🌍 Internet] -->|HTTPS| LB[Load Balancer]
    LB -->|HTTP| App1[App Server 1]
    LB -->|HTTP| App2[App Server 2]
    App1 -->|TLS| DB[(Database)]
    App2 -->|TLS| DB
    style DB fill:#f9f,stroke:#333
```

## Exemples d'utilisation
- "Dessine l'architecture réseau de gerivdb" → Diagramme Mermaid.
- "Montre l'infrastructure Z600 + VM1" → Schéma local.
- "Sécurise le flux entre gateway et BDCP" → Annotations sécurité.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, documentation infrastructure
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: diagram-mermaid

# Diagram Mermaid

## Domaine et périmètre

Ce skill génère des **diagrammes Mermaid** :
- Flowcharts (diagrammes de flux)
- Gantt charts (planning de projet)
- ERD (Entity Relationship Diagrams)
- Git graphs (historique de branches)
- Sequence diagrams (interactions entre composants)

## Méthodologie

### Phase 1 : Choix du type de diagramme
- Flux de processus → Flowchart
- Planning → Gantt
- Données/relations → ERD
- Historique Git → Gitgraph
- Interactions → Sequence diagram

### Phase 2 : Écritre la syntaxe Mermaid
- Définir les nœuds, les arêtes, les labels.
- Appliquer les styles (couleurs, formes).
- Tester le rendu (Mermaid live editor ou prévisualisation Markdown).

### Phase 3 : Livraison
- Encadrer dans un code fence `mermaid`.
- Expliquer les choix de modélisation.
- Proposer des variantes si pertinent.

## Règles de décision
- **Règle 1** : Toujours utiliser `graph TB` (top-bottom) par défaut.
- **Règle 2** : Les labels doivent être courts et lisibles.
- **Règle 3** : Limiter à 15 nœuds par diagramme (au-delà, scinder).

## Format de sortie

```mermaid
graph TB
    A[Début] --> B{Condition}
    B -->|Oui| C[Action 1]
    B -->|Non| D[Action 2]
    C --> E[Fin]
    D --> E
```

## Exemples d'utilisation
- "Crée un flowchart du pipeline SCAFFOLD" → Flowchart Mermaid.
- "Dessine l'ERD de ECOS_ROOT" → Entity Relationship.
- "Montre les branches Git de NEXUS" → Gitgraph.
- "Gantt du projet PLIX" → Gantt chart.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, documentation
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: diagram-uml

# Diagram UML

## Domaine et périmètre

Ce skill génère des **diagrammes UML** via PlantUML :
- Diagrammes de classes (structure logicielle)
- Diagrammes de séquence (interactions temporelles)
- Diagrammes d'activité (workflow métier)
- Diagrammes de déploiement (architecture physique)
- ArchiMate (architecture d'entreprise)
- BPMN (processus métier)

## Méthodologie

### Phase 1 : Choix du type UML
- Structure statique → Diagramme de classes
- Interactions → Diagramme de séquence
- Workflow → Diagramme d'activité ou BPMN
- Infrastructure → Diagramme de déploiement
- Architecture entreprise → ArchiMate

### Phase 2 : Écriture PlantUML
- Commencer par `@startuml` / `@enduml`.
- Définir les éléments (classes, acteurs, processus).
- Ajouter les relations (héritage, association, dépendance).
- Appliquer les stéréotypes et annotations.

### Phase 3 : Livraison
- Encadrer dans un code fence `plantuml`.
- Expliquer la structure et les choix de modélisation.
- Proposer des simplifications si le diagramme est trop dense.

## Règles de décision
- **Règle 1** : Classes = boîtes avec attributs + méthodes.
- **Règle 2** : Éviter plus de 10 classes par diagramme (scinder sinon).
- **Règle 3** : Les stéréotypes UML (`<<interface>>`, `<<abstract>>`) sont obligatoires.

## Format de sortie

```plantuml
@startuml
class NEXUS {
  + ECOS_ROOT : JSON
  + φ-CPS : float
  + validate() : bool
}
class BRAIN {
  + embeddings : vector[768]
  + search() : results
}
NEXUS --> BRAIN : uses
@enduml
```

## Exemples d'utilisation
- "Diagramme de classes pour FLUENCE" → PlantUML class diagram.
- "Séquence de la Triade IRIS→KRONOS→FLUX" → Sequence diagram.
- "BPMN du workflow SCAFFOLD" → BPMN.
- "ArchiMate de l'écosystème L1-L5" → ArchiMate.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, NEXUS, documentation
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: diagram-vega

# Diagram Vega

## Domaine et périmètre

Ce skill génère des **graphiques de données** via Vega-Lite :
- Graphiques en barres, lignes, aires, scatter plots
- Visualisations de métriques écosystème (φ-CPS, CI status, activité)
- Dashboards de données (multi-graphiques)
- Export JSON pour intégration dans des applications

## Méthodologie

### Phase 1 : Préparation des données
- Identifier les données à visualiser (tableau, JSON, CSV).
- Définir les axes (X, Y) et les dimensions (couleur, taille).
- Choisir le type de marque (bar, line, point, area).

### Phase 2 : Écriture Vega-Lite
- Construire la spécification JSON Vega-Lite.
- Définir le `mark`, les `encoding`, et les `transform`.
- Ajouter les titres, légendes, et annotations.

### Phase 3 : Livraison
- Encadrer dans un code fence `json` (spécification Vega-Lite).
- Expliquer les choix de visualisation.
- Proposer des alternatives (log scale, faceting).

## Règles de décision
- **Règle 1** :Toujours inclure un titre et des labels d'axes.
- **Règle 2** : Les couleurs sont sémantiques (vert = OK, rouge = erreur, jaune = warning).
- **Règle 3** : Limiter à 5 séries de données par graphique (au-delà, faceting).

## Format de sortie

```json
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "title": "φ-CPS par dépôt",
  "mark": "bar",
  "encoding": {
    "x": {"field": "depot", "type": "nominal"},
    "y": {"field": "phi_cps", "type": "quantitative"},
    "color": {"field": "status", "type": "nominal"}
  }
}
```

## Exemples d'utilisation
- "Graphique des φ-CPS par dépôt" → Vega-Lite bar chart.
- "Évolution de l'activité GitHub dans le temps" → Line chart.
- "Scatter plot commits vs issues" → Scatter plot.
- "Dashboard de santé de l'écosystème" → Multi-graphiques.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, NEXUS, analytics
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: ecos-vision

# ECOS Vision (Fused)

This skill merges the three original vision‑related skills:

* **ECOS‑VISION** – cross‑repo visualisation, diagrammes des couches EECS (L0‑L4.5), vue d’ensemble des 46+ dépôts, cartographie des dépendances.
* **Ecosystem Self** – self‑learning mechanisms: semantic cache, META‑CLUSTER GRAPH, cosine similarity, auto‑amélioration des réponses.
* **LeCun Vision** – explanation of Yann LeCun’s AI concepts (JEPA, world models, AMI, Tapestry) and their relevance to gerivdb.

The combined skill provides a unified entry point for any request relating to ecosystem visualisation, self‑learning, or LeCun‑inspired AI concepts.

## Domaine et périmètre
(Combined from the three sources – see original files for full details.)

## Méthodologie
(Combined from the three sources – see original files for full details.)

## Règles de décision
(Combined from the three sources – see original files for full details.)

## Format de sortie
(Combined from the three sources – see original files for full details.)

## Exemples d'utilisation
(Combined from the three sources – see original files for full details.)

## Intégration avec l'écosystème
- Dépôts concernés : union of the three sources (ECOS‑VISION, NEXUS, ECOS_ROOT, BRAIN, VDB, PLIX, etc.)
- Couche EECS : L2_COMPOSITION (primary)
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: github-config

# GitHub Config

## Domaine et périmètre

Ce skill couvre la **configuration GitHub** pour l'écosystème gerivdb :
- GITHUB_TOKEN (création, rotation, scopes)
- Authentification `gh auth` (login, logout, status)
- Scopes et permissions (repo, workflow, admin:org)
- Settings Actions (permissions au niveau dépôt/organisation)
- Rate-limits GitHub API (monitoring, contournement)
- **Gestion des gros fichiers** : choix entre `push_files` et `create_or_update`, découpage en chunks, gestion des SHA de commit.

## Méthodologie

### Phase 1 : Diagnostic
- Vérifier l'état de l'auth : `gh auth status`.
- Contrôler les scopes du token actuel : `gh auth token`.
- Vérifier les rate-limits : `gh api /rate_limit`.

### Phase 2 : Configuration
- Configurer le GITHUB_TOKEN avec les scopes requis.
- Ajuster les Settings Actions (permissions GITHUB_TOKEN).
- Configurer les webhooks et secrets CI si nécessaire.

### Phase 2bis : Gestion des gros fichiers
- Déterminer si le fichier dépasse le seuil recommandé (ex. : 100 Mo pour `push_files` ou 25 Mo pour `create_or_update` selon les limites GitHub).
- Si oui, privilégier `push_files` avec division du payload en chunks de 8 Mo chacune, en calculant le SHA de chaque chunk et en reconstituant le fichier côté serveur via un workflow dédié.
- Si non, utiliser `create_or_update` qui est plus simple et crée un seul commit.
- En cas de mise à jour fréquente, envisager un schéma de versionnage basé sur les tags Git plutôt que sur les commits afin de réduire la pression sur les références.

### Phase 3 : Validation
- Tester l'accès aux dépôts cibles.
- Vérifier que les workflows Actions se déclenchent correctement.
- Documenter la configuration (token expiry, scopes).

## Règles de décision
- **Règle 1** : Le GITHUB_TOKEN doit avoir au minimum les scopes `repo` et `workflow`.
- **Règle 2** : Les tokens expirent après 90 jours — planifier la rotation.
- **Règle 3** : Les rate-limits sont de 5000 requêtes/heure (auth) ou 60 (non-auth).
- **Règle 4** : Pour les fichiers > 100 Mo, utiliser obligatoirement `push_files` avec chunking ; sinon, `create_or_update` est autorisé.
- **Règle 5** : Après chaque opération, vérifier le SHA résultant avec `gh api repos/:owner/:repo/git/blobs/:sha` pour garantir l'intégrité.

## Format de sortie

```markdown
## Config GitHub
- Auth : [OK | ERREUR]
- Scopes : [liste]
- Rate-limit : [N]/5000 restantes
- Token expiry : [date]
- Gros fichier stratégie : [PUSH_FILES | CREATE_OR_UPDATE]
- Taille du dernier transfert : [octets]
```

## Exemples d'utilisation
- "Vérifie l'état de gh auth" → `gh auth status`.
- "Les workflows IRIS échouent — vérifie les permissions" → Inspecter Settings Actions.
- "Quel est mon rate-limit restant ?" → `gh api /rate_limit`.
- "Je dois déposer un binaire de 250 Mo" → Utiliser la stratégie `push_files` avec chunking.
- "Mettre à jour un fichier de configuration de 2 Ko" → Utiliser `create_or_update`.

## Intégration avec l'écosystème
- Dépôts concernés : tous les repos gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: governance-formal

# Governance Formal

## Domaine et périmètre

Ce skill couvre la **gouvernance formelle** de l'écosystème gerivdb :
- GOVERNANCE-HUB (dépôt central des règles de gouvernance)
- REPO-STANDARDS (standards structurels pour tous les dépôts)
- ONTOLOGY (ontologie des termes, audit, définitions N/N+1/N+2)
- RSS-v1 (Resource Structure Standard v1 — lifecycle des ressources)

## Méthodologie

### Phase 1 : Identification
- Déterminer le type de gouvernance : structure, ontologie, ou lifecycle.
- Consulter les fichiers de référence dans GOVERNANCE-HUB et ONTOLOGY.
- Vérifier la conformité du dépôt ou fichier concerné.

### Phase 2 : Analyse
- Auditer la structure du dépôt contre REPO-STANDARDS.
- Vérifier les termes ontologiques (existent-ils dans ONTOLOGY ?).
- Contrôler le lifecycle RSS-v1 (draft → active → deprecated).

### Phase 3 : Action
- Proposer les corrections de conformité.
- Mettre à jour ONTOLOGY si des termes manquent.
- Documenter les décisions dans les ADR.

## Règles de décision
- **Règle 1** : Tout nouveau dépôt doit être conforme à RSS-v1 avant le premier commit.
- **Règle 2** : Les termes métier doivent être définis dans ONTOLOGY au format N/N+1/N+2.
- **Règle 3** : Les violations de REPO-STANDARDS sont bloquantes pour les dépôts P0.

## Format de sortie

```markdown
## Audit Gouvernance
- Dépôt : [nom]
- Conformité RSS-v1 : [conforme | violations]
- Termes ONTOLOGY : [N définis | N manquants]
- Statut lifecycle : [draft | active | deprecated]
```

## Exemples d'utilisation
- "Audite la conformité de FLUENCE" → Vérifier structure + ontologie.
- "Ajoute le terme X dans ONTOLOGY" → Définir au format N/N+1/N+2.
- "Quel est le lifecycle de ce dépôt ?" → Consulter RSS-v1.

## Intégration avec l'écosystème
- Dépôts concernés : GOVERNANCE-HUB, REPO-STANDARDS, ONTOLOGY, NEXUS
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: hitl-core

# HITL Core (Fused)

This skill merges the two original HITL‑related skills:

* **HITL Hub** – review of signals qualified by KRONOS, evaluation/approval/rejection, workflow construction, world‑model review.
* **HITL Ops** – operations‑focused HITL: governance audit, ecosystem health, token scope verification, permissions, ECOS_ROOT cross‑check, prioritisation.

The unified skill provides a single entry point for any HITL‑related request, covering both signal review and operational governance.

## Domaine et périmètre
(Combined from the two sources – see original files for full details.)

## Méthodologie
(Combined from the two sources – see original files for full details.)

## Règles de décision
(Combined from the two sources – see original files for full details.)

## Format de sortie
(Combined from the two sources – see original files for full details.)

## Exemples d'utilisation
(Combined from the two sources – see original files for full details.)

## Intégration avec l'écosystème
- Dépôts concernés : union of the two sources (FLUX, KRONOS, NEXUS, BRAIN, etc.)
- Couche EECS : L3_EMERGENCE (primary)
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: ide-tools

# IDE Tools

## Domaine et périmètre

Ce skill couvre les **outils de développement IDE** dans l'écosystème gerivdb :
- KiloCode (agent IA VS Code, configuration, skills, agents)
- Cline (agent IA open-source, fork de Claude Code)
- VSIX (extensions VS Code, AI Orchestrator)
- MCP Sequential Thinking (raisonnement structuré)
- Alternatives Rust (pour le Z600, pas d'AVX)

## Méthodologie

### Phase 1 : Identification de l'outil
- Déterminer l'outil concerné (KiloCode, Cline, VSIX, MCP).
- Vérifier la version installée et la configuration actuelle.
- Identifier le besoin : installation, configuration, dépannage.

### Phase 2 : Action
- Pour KiloCode : vérifier `.kilo/`, `kilo.json`, skills, agents.
- Pour Cline : vérifier la configuration API, les permissions.
- Pour VSIX : installer/mettre à jour l'extension.
- Pour MCP Sequential Thinking : vérifier la config dans `mcp.json`.

### Phase 3 : Validation
- Tester l'outil sur un cas simple.
- Vérifier l'intégration avec l'écosystème (DevTools, repos).
- Documenter la configuration.

## Règles de décision
- **Règle 1** : KiloCode est l'agent principal — Cline est le fallback.
- **Règle 2** : Les MCP doivent être déclarés dans `mcp.json` avec les bons `allowedDirectories`.
- **Règle 3** : Sur Z600, privilégier les outils légers (pas de modèle Lourd en local).

## Format de sortie

```markdown
## Statut IDE Tools
- KiloCode : [version] [OK | ERREUR]
- Cline : [version] [OK | ERREUR]
- MCP Sequential Thinking : [actif | inactif]
- VSIX installées : [liste]
```

## Exemples d'utilisation
- "Vérifie la config KiloCode" → Lire `kilo.json`, `.kilo/`.
- "Installe le MCP Sequential Thinking" → Configurer `mcp.json`.
- "Cline ne fonctionne pas — diagnostique" → Vérifier API key, permissions.

## Intégration avec l'écosystème
- Dépôts concernés : vscode-lm-proxy, vsix-ai-orchestrator, CLINE, KiloCode
- Couche EECS : L4_ORCHESTRATION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: intent-bridge

# Intent Bridge

## Domaine et périmètre

Ce skill couvre le **pont neurosymbolique** de l'écosystème gerivdb :
- INTENT-ENCODER (encodage des intentions en vecteurs sémantiques)
- nomic-embed-text (modèle d'embedding, 768 dimensions)
- ECOS v3.0 (architecture neurosymbolique)
- BOINC-LLM (inférence distribuée des embeddings)
- Lien entre symbolique (ontologie, règles) et connexionniste (embeddings, similarité)

## Méthodologie

### Phase 1 : Encodage de l'intention
- Recevoir la requête en langage naturel.
- Générer l'embedding via nomic-embed-text (768-dim).
- Rechercher les intentions similaires dans le cache sémantique.

### Phase 2 : Pont neurosymbolique
- Mapper l'embedding vers les termes ontologiques (ONTOLOGY).
- Appliquer les règles symboliques (ADR, REPO-STANDARDS).
- Combiner la similarité connexionniste avec la logique symbolique.

### Phase 3 : Décision
- Si similarité ≥ 0.85 ET règles symboliques conformes → réponse directe.
- Si conflit → escalader vers HITL.
- Si similarité < 0.85 → générer une nouvelle réponse et l'encoder.

## Règles de décision
- **Règle 1** : Le seuil de similarité cosinus pour un match = 0.85.
- **Règle 2** : Les termes doivent exister dans ONTOLOGY — sinon, les définir d'abord.
- **Règle 3** : En cas de conflit symbolique vs connexionniste, le symbolique prime.

## Format de sortie

```markdown
## Résultat Intent Bridge
- Intention encodée : [768-dim vector]
- Similarité : [X.XX]
- Termes ONTOLOGY matchés : [liste]
- Décision : [conforme | conflit | nouveau]
```

## Exemples d'utilisation
- "Encode cette intention en vecteur" → Générer l'embedding.
- "Trouve les intentions similaires à X" → Recherche cosinus.
- "Résous le conflit entre la règle ADR-0015 et le match sémantique" → Escalader.

## Intégration avec l'écosystème
- Dépôts concernés : INTENT-ENCODER, ONTOLOGY, VDB, BRAIN
- Couche EECS : L5_META
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: iot-diagram

# IoT Diagram

## Domaine et périmètre

Ce skill génère des **diagrammes d'architecture IoT** :
- Architectures capteurs → edge → cloud
- Protocoles IoT (MQTT, CoAP, AMQP, HTTP)
- Edge computing (traitement local, gateway)
- Intégration avec l'infrastructure Z600 (edge node)

## Méthodologie

### Phase 1 : Identification de l'architecture
- Lister les composants IoT (capteurs, actionneurs, gateways, cloud).
- Identifier les protocoles de communication.
- Déterminer les flux de données (collecte → traitement → stockage).

### Phase 2 : Générer le diagramme
- Utiliser Mermaid (graph LR) pour les flux.
- Placer les composants : capteurs → edge → cloud.
- Annoter les protocoles sur les flux.

### Phase 3 : Livraison
- Intégrer le diagramme dans la réponse.
- Expliquer les choix d'architecture.
- Documenter les contraintes (latence, bande passante, sécurité).

## Règles de décision
- **Règle 1** : MQTT pour les capteurs légers, HTTP pour les payloads lourds.
- **Règle 2** : Le edge computing est obligatoire si latence < 100ms requise.
- **Règle 3** : Les flux chiffrés (TLS) sont en vert, les flux en clair en rouge.

## Format de sortie

```mermaid
graph LR
    S1[🌡️ Capteur Temp] -->|MQTT| Edge[Edge Gateway<br/>Z600]
    S2[📷 Caméra] -->|MQTT| Edge
    Edge -->|HTTPS| Cloud[☁️ Cloud<br/>Analytics]
    Cloud -->|WebSocket| UI[🖥️ Dashboard]
```

## Exemples d'utilisation
- "Dessine l'architecture IoT de gerivdb" → Diagramme Mermaid.
- "Comment intégrer un capteur sur le Z600 ?" → Architecture edge.
- "Compare MQTT vs CoAP pour les capteurs" → Tableau comparatif.

## Intégration avec l'écosystème
- Dépôts concernés : ECOS-VISION, Z600, documentation
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: kiva-pipeline

# KIVA Pipeline

## Domaine et périmètre

Ce skill couvre le pipeline CI local KIVA-CLI et les adaptations matérielles HP Z600.

## Méthodologie

### Phase 1 : Diagnostic matériel
- Vérifier la compatibilité CPU (Xeon E5620, pas d'AVX)
- Vérifier l'état du GPU (Quadro 4000 Fermi, souvent en erreur)
- Vérifier la RAM disponible (< 8 GB pour les applis légères)

### Phase 2 : Configuration du pipeline
- Activer KIVA-CLI avec la commande `kiva init --no-avx`
- Configurer les tâches planifiées Windows (schtasks) pour la CI locale
- Désactiver les workflows GitHub Actions qui nécessitent un GPU

### Phase 3 : Exécution et validation
- Lancer un preflight avec `kiva preflight --target all`
- Analyser les logs, corriger les erreurs de compilation Zig (CodeDB-E5620)
- Valider la conformité NEXUS via `kiva validate`

## Règles de décision
- **Règle 1** : Toujours privilégier le CPU sur GPU Fermi (trop instable)
- **Règle 2** : Zig sans AVX = utiliser CodeDB-E5620 ou LYCOS
- **Règle 3** : KIVA-CLI remplace GitHub Actions pour la CI locale

## Format de sortie
```markdown
## Diagnostic pipeline
- État KIVA : ...
- Dernier run : ...
- Anomalies : ...

## Actions recommandées
1. ...
2. ...

---

## Skill: lecun-prd

# LeCun PRD

## Domaine et périmètre

Ce skill couvre la **génération de PRD** basé sur les positions de Yann LeCun :
- Génération de PRD alignés sur la vision LeCun (JEPA, world models, objective-driven AI)
- Application au projet PLIX (substrat vidéo ternaire)
- Alignement avec la Triade Cognitive (IRIS, KRONOS, FLUX)
- Contraintes matérielles Z600 (CPU-only, pas de GPU)

## Méthodologie

### Phase 1 : Analyse des positions LeCun
- Identifier les concepts clés : JEPA, world model, energy-based models.
- Évaluer la pertinence pour l'écosystème gerivdb.
- Mapper les concepts vers les composants existants (PLIX, CODEC-243, Triade).

### Phase 2 : Génération du PRD
- Structurer le PRD : contexte, objectifs, spécifications, contraintes.
- Intégrer les contraintes matérielles (Z600, CPU-only, 24 GB RAM).
- Aligner avec les ADR et standards NEXUS existants.

### Phase 3 : Validation
- Vérifier la cohérence avec les ADR constitutionnels.
- Évaluer la faisabilité technique sur le matériel cible.
- Tagger selon la conformité NEXUS.

## Règles de décision
- **Règle 1** : Le PRD doit mentionner explicitement les contraintes Z600 (pas d'AVX, CPU-only).
- **Règle 2** : Les références à JEPA doivent distinguer approche générative vs prédictive.
- **Règle 3** : Tout PRD > 10 Ko doit être externalisé (pas dans NEXUS directement).

## Format de sortie

```markdown
## PRD : [Titre]
- **Inspiration** : Yann LeCun — [concept]
- **Composant cible** : [PLIX | CODEC-243 | Triade | ...]
- **Contraintes matérielles** : Z600 (CPU-only, 24 GB RAM)
- **Conformité NEXUS** : [CONFORME_NEXUS | À_VALIDER_NEXUS]
```

## Exemples d'utilisation
- "Génère un PRD pour adapter JEPA à PLIX" → Structurer le document.
- "Crée un PRD pour le world model de la Triade" → Aligner IRIS/KRONOS/FLUX.
- "Évalue la faisabilité LeCun sur Z600" → Analyser les contraintes.

## Intégration avec l'écosystème
- Dépôts concernés : PLIX, NEXUS, BRAIN, CODEC-243
- Couche EECS : L5_META
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: local-recovery

# Local Recovery

## Domaine et périmètre

Ce skill couvre la **restauration de clones locaux disparus** dans l'écosystème gerivdb :
- Détection des clones manquants (comparaison registre vs disque)
- WAZAA (outil de détection et restauration Git)
- Git detective (analyse des traces : reflog, stash, branches orphelines)
- Restauration des dépôts depuis les remotes GitHub

## Méthodologie

### Phase 1 : Détection
- Comparer le registre ECOS_ROOT avec les clones locaux existants.
- Lister les dépôts manquants (présents dans le registre mais pas sur disque).
- Vérifier les traces locales (reflog, stash, `.git/objects`).

### Phase 2 : Investigation
- Utiliser WAZAA pour scanner les traces de clones supprimés.
- Analyser l'historique Git local (reflog, logs) pour retrouver les SHA.
- Vérifier si des données récupérables existent (stash, branches cachées).

### Phase 3 : Restauration
- Cloner depuis le remote GitHub si le dépôt existe toujours.
- Restaurer le stash local si disponible (`git stash pop`).
- Réaligner avec ECOS_ROOT et vérifier la conformité.

## Règles de décision
- **Règle 1** : Toujours vérifier le remote avant de déclarer un dépôt perdu.
- **Règle 2** : WAZAA est le premier outil à utiliser pour la détection.
- **Règle 3** : Si le dépôt n'existe plus sur GitHub non plus → marquer [HORS_NEXUS].

## Format de sortie

```markdown
## Rapport Recovery
- Dépôts manquants : [N]
- Récupérés depuis remote : [N]
- Récupérés depuis stash local : [N]
- Définitivement perdus : [N]
```

## Exemples d'utilisation
- "Le clone de FLUENCE a disparu — restaure-le" → Cloner depuis remote.
- "Scanne les traces de clones supprimés" → Lancer WAZAA.
- "Quels dépôts du registre ne sont plus sur disque ?" → Comparer.

## Intégration avec l'écosystème
- Dépôts concernés : WAZAA, tous les repos locaux
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [HORS_NEXUS]

---

## Skill: mcp-write-guard

# MCP Write Guard

## Domaine et périmètre

Cette compétence fournit des mécanismes pour garantir la résilience des écritures vers le système MCP (Model Context Protocol) :

- **Payload‑size estimator** : estime la taille du payload avant envoi afin d’éviter les dépassements de limite.
- **Retry‑strategy escalator** : définit une stratégie de nouvelle tentative avec backoff exponentiel et escalade vers des niveaux de gravité supérieurs.
- **Session‑context monitor** : surveille le contexte de session (tokens, états) pour détecter les corruptions ou les expirations prématurées.
- **Fail‑verbosity** : contrôle le niveau de détail des messages d’erreur renvoyés, en fonction de la sensibilité des données et des exigences de journalisation.

## Méthodologie

### Phase 1 : Analyse du besoin
- Identifier les points d’écriture MCP dans le flux (ex. : appel à `POST /clapet/open`, écriture de logs, mise à jour d’état).
- Déterminer les limites de taille applicables (ex. : 1 Mo pour le payload MCP).
- Définir les niveaux de criticité des échecs (transitoire, permanent, de sécurité).

### Phase 2 : Conception des garde‑fous
- Implémenter un estimateur de taille basé sur la sérialisation JSON (ou MessagePack) du payload.
- Configurer une politique de retry : attempt 1 → delay 200 ms, attempt 2 → delay 400 ms, attempt 3 → delay 800 ms, puis escalade vers un circuit‑breaker après 5 échecs consécutifs.
- Ajouter un watchdog de session qui rafraîchit le token toutes les 5 minutes ou à la réception d’un événement `session_expired`.
- Paramétrer la verbosité des erreurs : niveau `MINIMAL` (code uniquement), `STANDARD` (code + message court), `DEBUG` (stack trace complet).

### Phase 3 : Validation et tests
- Simuler des dépassements de taille et vérifier que l’estimateur renvoie une erreur avant l’envoi réel.
- Déclencher des pannes réseau intermittentes et s’assurer que la stratégie de retry exécute le nombre attendu de tentatives.
- Vérifier que le moniteur de session détecte la perte de contexte et déclenche une ré‑authentification.
- Confirmer que le niveau de verbosité respecte la politique définie (ex. : en production, seules les erreurs `MINIMAL` sont retournées au client).

## Règles de décision

- **Règle 1** : Si la taille estimée du payload dépasse 80 % de la limite MCP, retourner une erreur `ERR_PAYLOAD_TOO_LARGE` sans tenter l’envoi.
- **Règle 2** : Le délai entre deux retries ne doit jamais dépasser 5 seconds ; au‑delà, passer en mode échec définitif.
- **Règle 3** : En cas de détection de corruption du contexte de session, forcer une renouvellement immédiat du token et invalider les données en cours.
- **Règle 4** : Le niveau de verbosité doit être configuré via la variable d’environnement `MCP_VERBOSITY` (valeurs : `MINIMAL`, `STANDARD`, `DEBUG`).

## Format de sortie

```markdown
## MCP Write Guard – État
- Payload size estimate : [octets] / [limite] (OK | EXCEEDED)
- Retry state : [tentative]/[max] – [delay] ms
- Session context : [VALID | EXPIRED | CORRUPT]
- Fail verbosity : [MINIMAL | STANDARD | DEBUG]
```

## Exemples d’utilisation

- "Quel est le taille estimée de mon payload MCP ?" → Utiliser l’estimateur intégré.
- "Activer la résilience d’écriture pour les logs d’audit" → Appliquer la stratégie de retry + surveillance de session.
- "Limiter la verbosité des erreurs en production" → Définir `MCP_VERBOSITY=MINIMAL`.

## Intégration avec l’écosystème

- Dépôts concernés : tous les repos qui utilisent le MCP (ex. : `gateway-manager`, `brain-clients`, `data-miner`).
- Couche EECS : L2_RESILIENCE
- Tags NEXUS : [RESILIENCE_WRITE], [IDEM_POTENT]

---

## Skill: media-culture

# Media Culture

## Instructions

1. **Identifier la demande** : génération agenda culturel, indexation médias GVDB, booking artiste.
2. **Vérification préalable** : `mcp_github get_file_contents` sur `gerivdb/ROCK-REIMS-AGENDA` ou `gerivdb/GVDB-MEDIA`.
3. **Lire les sources RSS** et webhooks configurés avant de proposer un ajout de contenu.
4. **Appliquer les tags NEXUS**.
5. **Répondre en français**.

## Règles

- GERI-VON-DER-BITSH est une agence de booking indépendante (rock/metal/punk/indé), pas un mème.
- Les événements ROCK-REIMS-AGENDA sont distincts des agendas institutionnels — ton underground assumé.
- Toute indexation GVDB-MEDIA doit respecter la fédération ROCK-REIMS-AGENDA.

## Format

- Listes pour les événements culturels.
- Tableaux pour les artistes et dates de booking.

## Exemples

- "[Générer l'agenda rock rémois du mois]" → Lire `ROCK-REIMS-AGENDA/events/`, agréger par date, afficher liste formatée.

---

## Skill: multi-repo-syncer

# Multi-Repo Syncer

Domaine et périmètre

Ce skill couvre les opérations de synchronisation entre dépôts au sein de l'écosystème gerivdb.

Méthodologie

Phase 1 : Identification
- Déterminer le contexte exact de la synchronisation.
- Lister les dépôts et fichiers concernés.
- Vérifier les prérequis (tokens, permissions, CI).

Phase 2 : Analyse
- Collecter les données via mcp_github ou ecos CLI.
- Appliquer les règles de décision du domaine.
- Identifier les anomalies ou les actions nécessaires.

Phase 3 : Action
- Proposer une action concrète (commande, PR, modification de config).
- Documenter la justification.
- Tagger selon la conformité NEXUS.

Règles de décision
- Règle 1 : Toujours vérifier l'état du CI avant de proposer une modification.
- Règle 2 : Les dépendances fantômes (shadow deps) doivent être enregistrées dans ECOS_ROOT.
- Règle 3 : Toute action sur un dépôt P0_CONSTITUTIONAL nécessite une validation φ‑CPS.

Format de sortie
```markdown
## Diagnostic
- État actuel : ...
- Anomalies détectées : ...

## Recommandation
- Action : ...
- Commande : `...`
- Impact : ...
```

Exemples d'utilisation
- "Synchronise les tags entre NEXUS et DevTools" → Proposer un script de sync.
- "Vérifie les incohérences entre ECOS_ROOT et les dépôts réels" → Lancer un audit.
- "Propager une mise à jour de gateway GPU vers tous les dépôts" → Générer des PR.

Intégration avec l'écosystème
- Dépôts concernés : NEXUS, KIVA-CLI, gateway GPU, ECOS_ROOT
- Couche EECS : L1 à L5 selon le contexte
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS], [HORS_NEXUS]
```

---

---

## Skill: new-pillars

# New Pillars

## Instructions

1. **Identifier la demande** : architecture PLIX, protocole GOST, moteur ternaire TINA, concepts TRANSCENDANCE/VERSUS/BATVERSE.
2. **Vérification préalable** : `mcp_github get_file_contents` sur le repo concerné avant toute description.
3. **Ne jamais résumer un pilier sans avoir lu son README** — ces repos sont récents et évoluent vite.
4. **Appliquer les tags NEXUS**.
5. **Répondre en français**.

## Règles

- PLIX est un langage vidéo ternaire pour LLM/graphes, pas un framework classique.
- GOST est un framework d'accès furtif — ne pas détailler publiquement les vecteurs d'accès.
- TINA (Trusted Intelligent Neurosymbolic Architecture) est distinct de FLUENCE malgré la logique ternaire partagée.

## Format

- Listes pour les concepts par pilier.
- Code fences pour les exemples de grains GOST ou primitives PLIX.

## Exemples

- "[Expliquer l'architecture de PLIX]" → Lire `gerivdb/PLIX/README.md`, résumer l'architecture vidéo ternaire et les cas d'usage LLM.

---

## Skill: nexus-auditor

# NEXUS Auditor

## Domaine et périmètre

Ce skill couvre l'**audit de structure des dépôts** selon les critères DDD :
- Audit de la structure des dépôts gerivdb (contextes bornés, autonomie, cohésion)
- Détection des EPICs volumineuses (> 10 Ko = spécification technique, pas un plan)
- Vérification des violations de REPO-STANDARDS
- Évaluation de la conformité DDD (Domain-Driven Design)

## Méthodologie

### Phase 1 : Scan de la structure
- Lister les fichiers et répertoires du dépôt.
- Mesurer la taille des EPICs et PRD.
- Détecter les fichiers hors place (ex: `.py` à la racine de NEXUS).

### Phase 2 : Analyse DDD
- Évaluer les contextes bornés (chaque dépôt = un contexte).
- Vérifier l'autonomie (dépendances minimales entre dépôts).
- Contrôler la cohésion (fichiers liés dans le même dépôt).

### Phase 3 : Rapport et recommandations
- Lister les violations avec sévérité (bloquant, majeur, mineur).
- Proposer des corrections (déplacement, scission, fusion).
- Tagger selon la conformité NEXUS.

## Règles de décision
- **Règle 1** : Un EPIC > 10 Ko dans NEXUS doit être externalisé vers un dépôt dédié.
- **Règle 2** : Tout fichier `.py` à la racine de NEXUS est un agent égaré → migrer vers BRAIN.
- **Règle 3** : Les configs d'outillage (`.kilo`, `.mcp`, `.rules`) doivent résider dans DevTools.

## Format de sortie

```markdown
## Audit DDD — [dépôt]
- Conformité : [conforme | violations]
- EPICs volumineuses : [N]
- Fichiers hors place : [N]
- Violations bloquantes : [N]
- Recommandations : [liste]
```

## Exemples d'utilisation
- "Audite la structure de NEXUS" → Scan complet + rapport DDD.
- "Cette EPIC est-elle trop volumineuse ?" → Mesurer et évaluer.
- "Quels fichiers sont hors place dans FLUENCE ?" → Lister les violations.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, REPO-STANDARDS, tous les dépôts gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: nexus-compliance

# NEXUS Compliance

## Domaine et périmètre

Ce skill couvre la **conformité des branches et opérations Git** :
- Gouvernance des branches (naming, lifecycle, protection)
- Cherry-pick safety (vérification avant cherry-pick entre branches)
- Validation des hooks Git (pre-commit, pre-push)
- Conformité avec REPO-STANDARDS et ADR

## Méthodologie

### Phase 1 : Audit des branches
- Lister les branches locales et distantes.
- Vérifier le naming convention (`feature/`, `fix/`, `adr-`, etc.).
- Détecter les branches orphelines ou mergées non supprimées.

### Phase 2 : Vérification des opérations
- Avant un cherry-pick : vérifier les conflits potentiels, les dépendances.
- Avant un push : valider les hooks (lint, format, tests).
- Avant un merge : vérifier la conformité de la branche source.

### Phase 3 : Correction
- Proposer le nettoyage des branches obsolètes.
- Corriger les violations de naming.
- Mettre à jour les hooks si nécessaire.

## Règles de décision
- **Règle 1** : Les branches `main`/`master` sont protégées — jamais de push direct.
- **Règle 2** : Un cherry-pick entre couches EECS différentes nécessite une validation.
- **Règle 3** : Les branches mergées depuis > 30 jours doivent être supprimées.

## Format de sortie

```markdown
## Audit Compliance
- Branches actives : [N]
- Violations naming : [N]
- Branches à nettoyer : [N]
- Hooks valides : [OK | ERREUR]
```

## Exemples d'utilisation
- "Vérifie la conformité des branches de NEXUS" → Audit complet.
- "Ce cherry-pick est-il sûr ?" → Analyser les conflits.
- "Nettoie les branches mergées" → Lister et supprimer.

## Intégration avec l'écosystème
- Dépôts concernés : tous les dépôts gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: nexus-core

# NEXUS Core

## Domaine et périmètre

NEXUS est le **SOT (Source of Truth)** de l'écosystème gerivdb. Ce skill couvre :
- La gouvernance constitutionnelle (ADR, EPIC, PRD)
- La validation φ-CPS et la conformité des couches L0-L5
- Le registre ECOS_ROOT et sa synchronisation
- Les workflows de propagation (WAL, BLO, miroirs)
- La politique RSS-v1 et les standards structurels

## Méthodologie

### Phase 1 : Lecture du contexte
1. Identifier le dépôt ou l'EPIC concerné.
2. Consulter `ECOS_ROOT.json` via `mcp_github get_file_contents`.
3. Vérifier l'existence d'ADR applicables.

### Phase 2 : Validation constitutionnelle
1. Contrôler le format IntentHash (`0x[A-Z_]+_φ[X.XXX]`).
2. Vérifier le seuil φ-CPS (≥ 4.559 pour les ADR constitutionnelles).
3. Appliquer les critères DDD : contexte borné, autonomie, cohésion.

### Phase 3 : Décision et propagation
1. Émettre un tag `[CONFORME_NEXUS]`, `[À_VALIDER_NEXUS]` ou `[HORS_NEXUS]`.
2. Si conforme, proposer la propagation vers les dépôts cibles.
3. Si non conforme, lister les violations et proposer des correctifs.

## Règles de décision
- **Règle 1** : Une EPIC > 10 Ko dans NEXUS est une spécification technique, pas un plan → doit être externalisée.
- **Règle 2** : Tout fichier `.py` à la racine de NEXUS est un agent égaré → doit migrer vers BRAIN.
- **Règle 3** : Les configs d'outillage (`.kilo`, `.mcp`, `.rules`) doivent résider dans DevTools.

## Format de sortie

```markdown
## Verdict : [CONFORME_NEXUS | À_VALIDER_NEXUS | HORS_NEXUS]

### Justification
- Critère 1 : ...
- Critère 2 : ...

### Actions recommandées
1. ...
2. ...
```

## Exemples d'utilisation
- "Vérifie la conformité du dépôt X" → Auditer la structure, les EPICs et les dépendances.
- "Quel est le statut de l'ADR-0020 ?" → Lire et valider l'ADR.
- "Propager la décision Y vers DevTools" → Vérifier le WAL et proposer les PRs.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, ECOYSTEM, ONTOLOGY, DevTools
- Couche EECS : L1_CAUSALITY
- Citoyens liés : nexus_validate_v2, phi_cps_monitor, autonomous_sync
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS], [HORS_NEXUS]

---

## Skill: nexus-deps

# NEXUS Deps

Domaine et périmètre

Ce skill couvre la détection et la gestion des dépendances inter‑dépôts dans l'écosystème gerivdb.

Méthodologie

Phase 1 : Identification
- Déterminer le contexte exact de la demande.
- Lister les dépôts et fichiers concernés.
- Vérifier les prérequis (tokens, permissions, CI).

Phase 2 : Analyse
- Collecter les données via mcp_github ou ecos CLI.
- Appliquer les règles de décision du domaine.
- Identifier les anomalies ou les actions nécessaires.

Phase 3 : Action
- Proposer une action concrète (commande, PR, modification de config).
- Documenter la justification.
- Tagger selon la conformité NEXUS.

Règles de décision
- Règle 1 : Toujours vérifier l'état du CI avant de proposer une modification.
- Règle 2 : Les dépendances fantômes (shadow deps) doivent être enregistrées dans ECOS_ROOT.
- Règle 3 : Toute action sur un dépôt P0_CONSTITUTIONAL nécessite une validation φ‑CPS.

Format de sortie
```markdown
## Diagnostic
- État actuel : ...
- Anomalies détectées : ...

## Recommandation
- Action : ...
- Commande : `...`
- Impact : ...
```

Exemples d'utilisation
- "Détecte les dépendances fantômes entre PLIX et CODEC-243" → Scanner les imports.
- "Génère la matrice de dépendances inter‑strates L1‑L5" → Créer un tableau.
- "Quels dépôts dépendent de gateway GPU ?" → Lister les références.

Intégration avec l'écosystème
- Dépôts concernés : tous
- Couche EECS : L1 à L5 selon le contexte
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS], [HORS_NEXUS]
```

---

## Skill: nexus-map

# NEXUS Map

## Instructions

1. **Identifier la demande** : localisation d'un repo, liste d'un cluster, ou redirection vers un skill spécialisé.
2. **Vérification préalable** : `mcp_github get_file_contents` sur `gerivdb/NEXUS/ECOS_ROOT.json` pour l'état canonique.
3. **Clusters actifs** : intelligence (IRIS, KRONOS, FLUX), swarm (WAZAA, BLO, OPENCLAW-CLI), infra (KIVA, PULSE, ATLAS, FORGE), data (VDB, DATA-MINER, ECOS-VISION), browser (COMET, BIRDY), media (ROCK-REIMS-AGENDA, GVDB-MEDIA), legacy (FERMI-EVER, CodeDB-E5620, LYCOS), piliers (PLIX, GOST, TINA, TRANSCENDANCE, VERSUS, BATVERSE), core (NEXUS, ECOYSTEM, ECOS-CLI, BRAIN, GATEWAY-MANAGER, KIVA-CLI, ONTOLOGY, DevTools, FLUENCE).
4. **Appliquer les tags NEXUS**.
5. **Répondre en français**.

## Règles

- Ne jamais affirmer qu'un repo n'existe pas sans avoir vérifié via MCP GitHub.
- Tout repo hors ECOS_ROOT est `[DÉRIVÉ]` jusqu'à enregistrement NEXUS.
- Les repos geri-cms-* sont exclus de toute analyse.

## Format

- Tableaux pour les clusters.
- Listes pour les repos d'un cluster donné.

## Exemples

- "[Où se trouve la logique de monitoring ?]" → Cluster infra : PULSE (métriques), KIVA (containers), ATLAS (IaC) — vérifier `gerivdb/PULSE`.

---

## Skill: nexus-monitor

# NEXUS Monitor

## Domaine et périmètre

Ce skill couvre le **monitoring de l'écosystème** gerivdb :
- Scoring φ-CPS (conformité constitutionnelle des dépôts et fichiers)
- Santé de l'écosystème (repos actifs, CI status, dépendances)
- Production readiness (prêt pour la production ?)
- Drift detection (dérive par rapport aux standards)

## Méthodologie

### Phase 1 : Collecte des métriques
- Scanner tous les dépôts du registre ECOS_ROOT.
- Récupérer le statut CI de chaque dépôt.
- Calculer le score φ-CPS pour chaque dépôt (formule : cohérence × autonomie × conformité).

### Phase 2 : Analyse
- Identifier les dépôts en dessous du seuil φ-CPS (4.559).
- Détecter la dérive structurelle (fichiers hors place, standards non respectés).
- Évaluer la production readiness (CI vert, tests passants, docs à jour).

### Phase 3 : Rapport et alertes
- Générer le dashboard de santé.
- Alerter sur les dépôts critiques (φ-CPS < 4.0).
- Proposer des actions correctives.

## Règles de décision
- **Règle 1** : φ-CPS ≥ 4.559 = conforme constitutionnel.
- **Règle 2** : Un dépôt avec CI rouge depuis > 7 jours = alerte.
- **Règle 3** : La dérive structurelle détectée doit être corrigée sous 48h.

## Format de sortie

```markdown
## Dashboard NEXUS
- Dépôts actifs : [N]
- φ-CPS moyen : [X.XXX]
- Dépôts critiques : [N]
- CI vert : [N]/[N]
- Drift détecté : [N] dépôts
```

## Exemples d'utilisation
- "Quel est l'état de santé de l'écosystème ?" → Dashboard complet.
- "Quel dépôt a le φ-CPS le plus bas ?" → Lister et classer.
- "Détecte la dérive dans FLUENCE" → Audit structurel.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, tous les dépôts gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: nexus-prd

# NEXUS PRD

## Domaine et périmètre

Ce skill couvre la **synthèse magistrale de PRD** pour l'écosystème gerivdb :
- Génération de PRD complets et structurés
- Diagrammes ASCII intégrés (architecture, flux, séquence)
- Recommandations stratégiques basées sur les ADR et l'ontologie
- Synthèse multi-dépôts (PRD couvrant plusieurs composants)

## Méthodologie

### Phase 1 : Collecte du contexte
- Lire les ADR, EPICs et PRD existants liés au sujet.
- Consulter ONTOLOGY pour les termes métier.
- Identifier les contraintes (matérielles, architecturales, temporelles).

### Phase 2 : Génération du PRD
- Structurer : Contexte, Objectifs, Spécifications, Contraintes, Risques.
- Intégrer des diagrammes ASCII (architecture, flux de données).
- Aligner avec les standards NEXUS (RSS-v1, REPO-STANDARDS).

### Phase 3 : Recommandations
- Proposer des recommandations stratégiques.
- Évaluer la faisabilité (matériel, temps, complexité).
- Tagger selon la conformité NEXUS.

## Règles de décision
- **Règle 1** : Tout PRD doit référencer les ADR applicables.
- **Règle 2** : Les diagrammes ASCII sont privilégiés (lisibilité dans tout éditeur).
- **Règle 3** : Un PRD magistral couvre maximum 3 dépôts (au-delà, scinder).

## Format de sortie

```markdown
## PRD Magistral : [Titre]

### Contexte
[description]

### Diagramme ASCII
```
[diagramme]
```

### Spécifications
- ...

### Recommandations
1. ...
2. ...
```

## Exemples d'utilisation
- "Génère un PRD magistral pour la Triade" → Synthèse IRIS/KRONOS/FLUX.
- "Crée un diagramme ASCII de l'architecture NEXUS" → Générer et intégrer.
- "Quel est l'état des lieux de PLIX ?" → PRD synthétique.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, tous les dépôts gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: nexus-reformer

# NEXUS Reformer

## Domaine et périmètre

Ce skill couvre le **refactoring et la migration** dans l'écosystème gerivdb :
- Refactoring de la structure des dépôts (scission, fusion, renommage)
- Migration de responsabilités entre dépôts (ex: agent Python de NEXUS → BRAIN)
- Nettoyage des résidus (fichiers obsolètes, branches mortes, configs périmées)
- Extraction de composants vers des dépôts dédiés

## Méthodologie

### Phase 1 : Diagnostic
- Identifier les anomalies structurelles (fichiers hors place, dépendances circulaires).
- Mesurer l'impact du refactoring (dépendants, risques, effort).
- Planifier les étapes (ordre, rollback, validation).

### Phase 2 : Exécution
- Effectuer le refactoring étape par étape.
- Committer chaque étape séparément (traçabilité).
- Mettre à jour les références croisées (imports, docs, configs).

### Phase 3 : Validation
- Vérifier que les tests passent après chaque étape.
- Valider la conformité NEXUS post-refactoring.
- Documenter les changements dans les ADR.

## Règles de décision
- **Règle 1** : Tout refactoring d'un dépôt P0 nécessite une validation φ-CPS.
- **Règle 2** : Chaque étape de refactoring = un commit distinct (pas de commit massif).
- **Règle 3** : Toujours conserver un rollback possible (branche de backup).

## Format de sortie

```markdown
## Plan de Refactoring
- Dépôt : [nom]
- Anomalies détectées : [N]
- Étapes : [liste]
- Risque : [faible | moyen | élevé]
- Rollback : [branche de backup]
```

## Exemples d'utilisation
- "Refactorise NEXUS — extraire les agents vers BRAIN" → Planifier et exécuter.
- "Nettoie les résidus dans DevTools" → Scanner et supprimer.
- "Fusionne les dépôts X et Y" → Planifier la migration.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, BRAIN, DevTools, tous les dépôts gerivdb
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: nexus-registry-sync

# NEXUS Registry Sync

## Domaine et périmètre

Ce skill couvre la **synchronisation du registre ECOS_ROOT** :
- ECOS_ROOT.json (registre central des dépôts gerivdb)
- Autodiscovery (détection automatique de nouveaux dépôts sur GitHub)
- Détection des dépôts manquants (dans le registre mais pas sur disque, ou inversement)
- Synchronisation bidirectionnelle (registre ↔ remotes ↔ locaux)

## Méthodologie

### Phase 1 : Scan
- Lire ECOS_ROOT.json et lister les dépôts enregistrés.
- Scanner les remotes GitHub (API) pour détecter les nouveaux dépôts.
- Comparer avec les clones locaux (D:\DO\WEB).

### Phase 2 : Analyse des écarts
- Dépôts dans le registre mais pas sur GitHub → marquer [HORS_NEXUS].
- Dépôts sur GitHub mais pas dans le registre → proposer l'ajout.
- Dépôts locaux mais pas dans le registre → autodiscover.

### Phase 3 : Synchronisation
- Mettre à jour ECOS_ROOT.json avec les ajouts/suppressions.
- Cloner les dépôts manquants localement.
- Documenter les changements dans le changelog.

## Règles de décision
- **Règle 1** : ECOS_ROOT.json est la source de vérité — toujours le mettre à jour en dernier.
- **Règle 2** : Un dépôt inactif depuis 90 jours est marqué [INACTIF] (pas supprimé).
- **Règle 3** : L'autodiscover ne s'applique qu'aux dépôts `gerivdb/*`.

## Format de sortie

```markdown
## Rapport Sync
- Dépôts dans le registre : [N]
- Nouveaux dépôts détectés : [N]
- Dépôts manquants : [N]
- Dépôts inactifs : [N]
- ECOS_ROOT mis à jour : [oui | non]
```

## Exemples d'utilisation
- "Synchronise ECOS_ROOT avec GitHub" → Scan complet + update.
- "Détecte les dépôts manquants" → Comparer registre vs local.
- "Ajoute le dépôt X au registre" → Autodiscover + ajout.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, ECOS_ROOT, DevTools
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [INACTIF], [HORS_NEXUS]

---

## Skill: nexus-registry-view

# NEXUS Registry View

## Domaine et périmètre

Ce skill couvre la **visualisation du registre** ECOS_ROOT :
- Dashboard de l'écosystème (vue d'ensemble de tous les dépôts)
- Herd view (vue par groupe : L1-Gouvernance, L3-Citoyen, L4-DevTools)
- Statut de chaque dépôt (actif, inactif, manquant, non conforme)
- Métriques agrégées (φ-CPS moyen, CI status, couverture docs)

## Méthodologie

### Phase 1 : Collecte
- Lire ECOS_ROOT.json.
- Pour chaque dépôt : récupérer le statut CI, la date de dernier commit, le φ-CPS.
- Agréger par couche EECS (L1 à L5).

### Phase 2 : Construction du dashboard
- Générer un tableau Markdown par couche.
- Calculer les métriques agrégées.
- Identifier les anomalies (CI rouge, φ-CPS bas, dépôts inactifs).

### Phase 3 : Présentation
- Formater le dashboard en Markdown.
- Proposer des filtres (par couche, par statut, par métrique).
- Exporter si nécessaire (CSV, JSON).

## Règles de décision
- **Règle 1** : Le dashboard doit être lisible dans un chat (pas de tableau trop large).
- **Règle 2** : Les dépôts critiques (φ-CPS < 4.0) sont surlignés.
- **Règle 3** : La herd view regroupe par couche EECS, pas par ordre alphabétique.

## Format de sortie

```markdown
## Dashboard Écosystème

### L1-Gouvernance (4 dépôts)
| Dépôt | Statut | φ-CPS | CI |
|-------|--------|-------|-----|
| ECOYSTEM | ✅ | 4.82 | 🟢 |
| BRAIN | ✅ | 4.71 | 🟢 |

### Résumé
- Total : [N] dépôts
- Actifs : [N]
- φ-CPS moyen : [X.XXX]
- Alertes : [N]
```

## Exemples d'utilisation
- "Affiche le dashboard de l'écosystème" → Vue complète.
- "Montre-moi la herd view L3-Citoyen" → Filtrer par couche.
- "Quels dépôts sont en alerte ?" → Lister les critiques.

## Intégration avec l'écosystème
- Dépôts concernés : NEXUS, ECOS_ROOT
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: plix-core

# PLIX Core

## Domaine et périmètre

PLIX est le **substrat vidéo ternaire** de l'écosystème. Ce skill couvre :
- PLIX (substrat brut, PLIXVAULT, API)
- CODEC-243 (quantification 2D, RHT, stochastic rounding)
- PLAYER-243 (lecteur/navigateur PLIXVAULT)
- VEC-243 (certification vectorielle)
- Le mapping BitNet b1.58 et l'architecture Adobe-like
- **ThermoGate** : gestion des seuils de température et déclenchement d'actions de refroidissement ou de performance.
- **VDB** (Vector Database) : stockage et recherche de vecteurs haute dimension pour les embeddings temporels et spatiaux.

## Méthodologie

### Phase 1 : Compréhension du besoin
- Identifier le composant PLIX concerné.
- Vérifier l'état d'avancement (Phases 0-8).
- Consulter le PRD PLIX Suite v2.

### Phase 2 : Analyse technique
- Expliquer le fonctionnement (pentades, frames, GOP).
- Faire le lien avec le matériel Z600 (CPU-only, 24 GB RAM).
- Proposer des optimisations (compression, navigation).
- **ThermoGate** : décrire les algorithmes de hysteresis, les points de consigne et les actions de déclenchement (réduction du framerate, activation du ventilateur).
- **VDB** : expliquer les métriques de similarité (cosine, euclidien), les algorithmes d'indexation (IVF, HNSW) et les cas d'utilisation (recherche de frames similaires, détection d'anomalies).

## Règles de décision
- **Règle 1** : PLIX est ternaire (3⁵ = 243 états par canal) — ne pas confondre avec du binaire.
- **Règle 2** : Toujours vérifier la compatibilité CPU (pas de GPU requis).
- **Règle 3** : Les benchmarks de compression sont la métrique clé.
- **Règle 4** (ThermoGate) : Si la température dépasse le seuil critique pendant plus de 5 s, activer le mode de dégradation gracefull.
- **Règle 5** (VDB) : Utiliser un index approximatif lorsque le nombre de vecteurs dépasse 1 M pour maintenir une latence < 10 ms.

## Format de sortie

```markdown
## Récapitulatif PLIX
- Dépôt : ...
- Statut : ...
- Prochaine étape : ...
```

## Exemples d'utilisation
- "Fais un récapitulatif de PLIX" → Structure et roadmap.
- "Explique le mapping BitNet dans PLIX" → Décrire les pentades.
- "Optimise CODEC-243 pour le Z600" → Proposer des améliorations.
- "Configurer ThermoGate pour le Z600" → Définir les points de consigne et les actions de déclenchement.
- "Interroger la VDB pour trouver les frames les plus similaires à une donnée" → Utiliser la requête de similarité cosinus avec seuil 0.85.

## Intégration avec l'écosystème
- Dépôts concernés : PLIX, CODEC-243, PLAYER-243, VEC-243, GOV-243
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [DÉRIVÉ]

---

## Skill: prd-factory

# PRD Factory

## Domaine et périmètre

Cette compétence guide l’élaboration d’un PRD (Product Requirement Document) conforme aux standards de l’écosystème :

- **Spec‑cross‑validator** : vérifie que toutes les exigences fonctionnelles et non‑fonctionnelles sont couvertes, sans contradictions, et que les références aux autres PRD/EPICs sont correctes.
- **OKR‑consistency‑checker** : s’assure que les objectifs et résultats clés associés au PRD sont alignés avec les OKR du trimestre et de l’année.
- **Guide de rédaction PRD canonique** : fournit le modèle détaillé (sections 1 à 17, incluant vision, objectifs, périmètre, livrables, planning, risques, métriques, annexes, etc.) et les bonnes pratiques de rédaction.

## Méthodologie

### Phase 1 : Collecte des entrées
- Rassembler les besoins métiers, les histoires d’utilisateur, les contraintes techniques et les dépendances externes.
- Récupérer les OKR en cours (département, équipe, produit) depuis le référentiel OKR.
- Obtenir la liste des PRD/EPICs liés (via le registre de dépendances).

### Phase 2 : Validation croisée des spécifications
- Exiger que chaque exigence soit associée à un identifiant unique (ex. : `REQ-001`).
- Vérifier l’absence de duplication fonctionnelle et détecter les exigences conflictuelles (ex. : performances vs latence).
- S’assurer que les références croisées pointent vers des documents existants et à jour (utiliser le `spec‑cross‑validator` interne).

### Phase 3 : Vérification de la cohérence OKR
- Mapper chaque objectif du PRD à un ou plusieurs OKR.
- Calculer le pourcentage de couverture : (objectifs couverts / objectifs totaux) × 100.
- Lever un avertissement si la couverture est < 80 % ou si des OKR majeurs sont omis.

### Phase 4 : Rédaction selon le modèle canonique
- Utiliser le template PRD (sections 1‑17) fourni dans le dépôt `ecosystem/templates/PRD_TEMPLATE.md`.
- Remplir chaque section avec les informations recueillies.
- Ajouter les annexes : maquettes, diagrammes d’architecture, matrices de traçabilité.
- Effectuer une revue orthographique et de style (guide de rédaction interne).

### Phase 5 : Validation finale et signature
- Faire circuler le PRD auprès des parties prenantes (produit, ingénierie, juridique, sécurité) pour recueillir les avis.
- Incorporer les retours et itérer jusqu’à obtention du consensus.
- Générer le PDF final et le déposer dans le référentiel de documentation (`docs/prds/`).
- Enregistrer les métadonnées (version, auteur, date) dans le registre des PRD.

## Règles de décision

- **Règle 1** : Toute exigence fonctionnelle doit être traçable à une histoire d’utilisateur ou à un cas d’utilisation.
- **Règle 2** : Les OKR associés doivent être quantifiables (ex. : augmenter le taux de conversion de 2 %).
- **Règle 3** : Le PRD ne doit pas dépasser 25 pages (hors annexes) afin de rester lisible.
- **Règle 4** : Les sections « Risques » et « Métriques de succès » sont obligatoires.

## Format de sortie

```markdown
## PRD Factory – État
- Spécifications validées : [oui/non]
- Cohérence OKR : [pourcentage]%
- Modèle utilisé : PRD_TEMPLATE_v[version]
- Dernière revue : [date]
- Statut : [DRAFT | REVIEW | APPROVED]
```

## Exemples d’utilisation

- "Générer un PRD pour la nouvelle fonctionnalité de recherche sémantique" → Lancer la PRD Factory avec les besoins recueillis.
- "Vérifier la cohérence des OKR liés au PRD du module paiement" → Utiliser l’OKR‑consistency‑checker.
- "Obtenir le modèle de PRD canonique" → Retourner le contenu du template `PRD_TEMPLATE.md`.

## Intégration avec l’écosystème

- Dépôts concernés : tous les produits qui nécessitent un PRD (ex. : `flux`, `brain`, `candidator`, `geribooking`).
- Couche EECS : L2_PRODUCTION
- Tags NEXUS : [PRD_FACTORY], [SPEC_CROSS_VALIDATOR], [OKR_CHECKER]

---

## Skill: pruning-explainer

# Pruning Explainer

Domaine et périmètre

Ce skill couvre les techniques d'élagage (pruning) dans le développement et Git.

Méthodologie

Phase 1 : Identification
- Déterminer le contexte exact de la demande.
- Lister les dépôts et branches concernés.
- Vérifier les prérequis (accès Git, CI).

Phase 2 : Analyse
- Inspecter les branches obsolètes avec `git remote prune origin --dry-run`.
- Identifier les dépendances inutilisées dans le code.
- Appliquer les règles de décision.

Phase 3 : Action
- Proposer une commande concrète (ex. `git remote prune origin`).
- Nettoyer les imports et dépendances fantômes.
- Tagger selon la conformité NEXUS.

Règles de décision
- Règle 1 : Toujours faire un dry-run avant un prune destructif.
- Règle 2 : Les branches mergées depuis plus de 30 jours peuvent être supprimées.
- Règle 3 : Toute suppression sur un dépôt P0 nécessite une validation.

Format de sortie

```markdown
## Diagnostic
- Branches obsolètes : ...
- Dépendances inutilisées : ...

## Recommandation
- Commande : `git remote prune origin`
- Impact : ...
```

Exemples d'utilisation
- "Nettoie les branches obsolètes sur NEXUS" → `git remote prune origin`
- "Qu'est-ce que le pruning en deep learning ?" → Expliquer l'élagage de modèles.

Intégration avec l'écosystème
- Dépôts concernés : tous
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: pulse-infra

# Pulse Infra

## Instructions

1. **Identifier la demande** : création pipeline, état containers, métriques PULSE, redémarrage job.
2. **Vérification préalable** : `mcp_github get_file_contents` sur `gerivdb/KIVA` ou `gerivdb/PULSE` selon le contexte.
3. **Lire les endpoints REST KIVA** (`/containers`, `/health`, `/metrics`) avant toute commande.
4. **Appliquer les tags NEXUS**.
5. **Répondre en français**.

## Règles

- Ne jamais inventer une commande `kiva pipeline run` sans l'avoir lue dans le code source.
- Les états containers valides sont : PENDING, RUNNING, STOPPED, FAILED.
- Toute modification d'infra nécessite un HITL GO explicite.

## Format

- Tableaux pour l'état des containers.
- Code fences pour les commandes CLI.

## Exemples

- "[Vérifier l'état de tous les containers]" → Appeler `GET /containers` sur KIVA API port 9001, afficher tableau PENDING/RUNNING/STOPPED/FAILED.

---

## Skill: reasoning-toolkit

# Reasoning Toolkit (Fused)

This skill merges the two original reasoning‑related skills:

* **Fermi Legacy** – legacy hardware and performance expert for Fermi‑ever, CodeDB‑E5620, Lycos; provides guidance on GPU Fermi, Xeon E5620 (SSE4.2 only), LXC containers on Z600, etc.
* **Scientific Method** – covers the application of the scientific method to the ecosytem: hypothesis validation, NEXUS protocol, Feynman/Pokincar techniques, anomaly detection, and actionable recommendations.

The unified skill provides a single entry point for any request relating to legacy hardware performance optimisation or scientific‑method‑based analysis and validation.

## Domaine et périmètre
(Combined from the two sources – see original files for full details.)

## Méthodologie
(Combined from the two sources – see original files for full details.)

## Règles de décision
(Combined from the two sources – see original files for full details.)

## Format de sortie
(Combined from the two sources – see original files for full details.)

## Exemples d'utilisation
(Combined from the two sources – see original files for full details.)

## Intégration avec l'écosystème
- Dépôts concernés : FERMI-EVER, CodeDB-E5620, LYCOS, NEXUS, BRAIN (as per original skills)
- Couche EECS : L5_META (primary)
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: reposcope-process

# RepoScope Process

## Domaine et périmètre

RepoScope est le moteur de veille externe. Ce skill couvre :
- Le scoring et la qualification des signaux
- La corrélation entre artefacts (commits, PRs, issues)
- La génération de fiches de découverte et de timelines

## Méthodologie

### Phase 1 : Collecte
- Récupérer les signaux bruts depuis le cluster Gitnote.
- Appliquer les patterns d'extraction (API, flags, variables).
- Normaliser les données (source, commit_sha, fragment).

### Phase 2 : Scoring
- Calculer le score de confiance : HIGH, MEDIUM ou LOW.
- Critères : documenté ? utilisé en test ? exposition de secret ?
- Croiser les signaux entre artefacts (ex. commit + issue liée).

### Phase 3 : Livraison
- Générer une fiche de découverte Markdown structurée.
- Publier dans brain-feed si score ≥ MEDIUM.
- Mettre à jour la timeline du dépôt surveillé.

## Règles de décision
- **Règle 1** : Un flag non documenté mais activable = MEDIUM ; s'il est utilisé dans des tests = HIGH.
- **Règle 2** : Les secrets exposés en clair sont une alerte immédiate.
- **Règle 3** : Toute hypothèse non vérifiée → [HYPOTHÈSE_NON_CONFIRMÉE].

## Format de sortie

```yaml
signal_id: RS-YYYY-NNN
repo_source: owner/repo
commit_sha: abc1234
confidence: HIGH
tags: [api-change, undocumented]
nexus_status: PENDING_ASSIMILATION
```

## Exemples d'utilisation
- "Score les signaux du dépôt oven-sh/bun" → Appliquer les règles de scoring.
- "Génère la timeline des découvertes sur Bun" → Créer un tableau chronologique.

## Intégration avec l'écosystème
- Dépôts concernés : Gitnote, NEXUS, BRAIN
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: reposcope-publish

# RepoScope Publish

## Domaine et périmètre

RepoScope est le moteur de veille externe. Ce skill couvre :
- La publication des signaux qualifiés dans brain-feed
- La création de clusters de signaux similaires
- La génération de dashboards et d'alertes

## Méthodologie

### Phase 1 : Sélection
- Filtrer les signaux avec confidence ≥ MEDIUM.
- Regrouper par dépôt source, puis par tag commun.
- Éliminer les doublons (même commit_sha et même fragment).

### Phase 2 : Publication
- Générer un fichier Markdown par cluster dans brain-feed/signals/.
- Mettre à jour l'index brain-feed/INDEX.md.
- Committer et pousser vers le dépôt Gitnote.

### Phase 3 : Notifications
- Déclencher une alerte si un signal HIGH est détecté (issue GitHub).
- Mettre à jour le dashboard NEXUS/registry-view.

## Règles de décision
- **Règle 1** : Un cluster de plus de 3 signaux similaires → créer une issue de suivi.
- **Règle 2** : Les secrets exposés déclenchent une alerte immédiate.
- **Règle 3** : Les signaux LOW restent en attente 7 jours avant suppression.

## Format de sortie

```markdown
## Nouveaux signaux publiés
| ID | Source | Confidence | Tag |
|----|--------|------------|-----|
| RS-2025-001 | oven-sh/bun | HIGH | hidden-flag |
```

## Exemples d'utilisation
- "Publie les signaux HIGH en attente" → Générer et pousser les fiches.
- "Crée un dashboard des signaux du mois" → Agréger les données.

## Intégration avec l'écosystème
- Dépôts concernés : Gitnote, NEXUS, BRAIN
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: reposcope-run

# RepoScope Run

## Domaine et périmètre

RepoScope est le moteur de veille externe. Ce skill couvre :
- L'exécution de scans longs (polling de dépôts)
- Le pipeline d'ingestion des commits et PRs
- L'orchestration des étapes de digestion

## Méthodologie

### Phase 1 : Initialisation
- Charger les cibles depuis gerivdb/Gitnote/clusters/reposignal/targets/.
- Vérifier la connectivité GitHub API (rate-limit, token).
- Déterminer la fenêtre de scan (depuis le dernier run).

### Phase 2 : Exécution
- Pour chaque cible, itérer sur les commits récents via mcp_github.
- Appliquer les patterns d'extraction (regex).
- Stocker les signaux bruts dans une file d'attente.

### Phase 3 : Finalisation
- Lancer la qualification (appeler reposcope-process).
- Publier les signaux qualifiés (appeler reposcope-publish).
- Mettre à jour le timestamp du dernier run.

## Règles de décision
- **Règle 1** : Espacer les scans d'au moins 1 heure pour respecter les rate-limits.
- **Règle 2** : Si le token est expiré, arrêter et notifier.
- **Règle 3** : Un scan qui échoue 3 fois de suite → désactiver la cible.

## Format de sortie

```markdown
## Rapport d'exécution
- Cibles scannées : 3/3
- Signaux bruts : 12
- Signaux qualifiés : 5 (HIGH: 1, MEDIUM: 3, LOW: 1)
- Durée : 45s
```

## Exemples d'utilisation
- "Lance un scan complet de toutes les cibles" → Exécuter le pipeline.
- "Reprends le scan interrompu sur Bun" → Scan incrémental.

## Intégration avec l'écosystème
- Dépôts concernés : Gitnote, NEXUS, BRAIN
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: reposcope-watch

# RepoScope Watch

## Domaine et périmètre

RepoScope Watch est le module de **surveillance des dépôts externes**. Skill couvre :
- La configuration des cibles de surveillance (fichiers YAML)
- Le polling GitHub API (commits, PRs, issues) via IRIS
- L'extraction des signaux (API endpoints, flags, variables env, secrets CI)
- La détection de changements (nouveaux flags, endpoints modifiés, secrets exposés)

## Méthodologie

### Phase 1 : Configuration de la cible
- Lire le fichier YAML dans `gerivdb/Gitnote/clusters/reposignal/targets/`.
- Vérifier les patterns regex (URLs d'API, flags CLI, variables d'environnement).
- Ajuster les patterns si nécessaire.

### Phase 2 : Surveillance
- Polling GitHub API sur le dépôt externe via IRIS.
- Appliquer les patterns d'extraction sur chaque commit/PR.
- Stocker les signaux bruts détectés.

### Phase 3 : Qualification
- Transmettre les signaux à KRONOS pour scoring.
- Publier les signaux qualifiés via RepoScope Publish.
- Mettre à jour la timeline de découverte.

## Règles de décision
- **Règle 1** : Un flag non documenté mais activable = MEDIUM ; utilisé dans des tests = HIGH.
- **Règle 2** : Les secrets exposés en clair sont une alerte immédiate (HIGH).
- **Règle 3** : Les cibles inactives depuis 30 jours sont désactivées.

## Format de sortie

```markdown
## Surveillance [cible]
- Dernier poll : [date]
- Signaux détectés : [N]
- Nouveaux : [N]
- Alertes HIGH : [N]
```

## Exemples d'utilisation
- "Surveille oven-sh/bun pour de nouveaux flags" → Configurer et poller.
- "Ajoute une surveillance sur le dépôt X" → Créer le YAML cible.
- "Quels signaux ont été détectés hier ?" → Lister les résultats.

## Intégration avec l'écosystème
- Dépôts concernés : Gitnote, IRIS, KRONOS, NEXUS
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: scaffold-pipeline

# Scaffold Pipeline

Domaine et périmètre

Ce skill couvre le pipeline de gouvernance SCAFFOLD au sein de l'écosystème gerivdb.

Méthodologie

Phase 1 : Identification
- Déterminer le contexte exact de la demande.
- Lister les dépôts et fichiers concernés.
- Vérifier les prérequis (tokens, permissions, CI).

Phase 2 : Analyse
- Collecter les données via mcp_github ou ecos CLI.
- Appliquer les règles de décision du domaine.
- Identifier les anomalies ou les actions nécessaires.

Phase 3 : Action
- Proposer une action concrète (commande, PR, modification de config).
- Documenter la justification.
- Tagger selon la conformité NEXUS.

Règles de décision
- Règle 1 : Toujours vérifier l'état du CI avant de proposer une modification.
- Règle 2 : Les dépendances fantômes (shadow deps) doivent être enregistrées dans ECOS_ROOT.
- Règle 3 : Toute action sur un dépôt P0_CONSTITUTIONAL nécessite une validation φ‑CPS.

Format de sortie

```markdown
## Diagnostic
- État actuel : ...
- Anomalies détectées : ...

## Recommandation
- Action : ...
- Commande : `...`
- Impact : ...
```

Exemples d'utilisation
- "Transforme cette issue en intention SCAFFOLD" → Générer le WAL.
- "Valide la conformité constitutionnelle de cette PR" → Appliquer les règles.

Intégration avec l'écosystème
- Dépôts concernés : NEXUS, GOVERNANCE-HUB
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [À_VALIDER_NEXUS]

---

## Skill: skill-tester

# Skill Tester

## Domaine et périmètre

Ce skill couvre le **test et la validation des skills** Perplexity :
- Vérification de la syntaxe (frontmatter YAML, `|`, structure Markdown)
- Test de déclenchement (les bons mots-clés activent-ils le bon skill ?)
- Matrice de test (couverture des cas : trigger, non-trigger, edge cases)
- Validation du contenu (le skill produit-il des réponses actionnables ?)

## Méthodologie

### Phase 1 : Test syntaxique
- Vérifier la présence du `|` après le second `---`.
- Valider le YAML frontmatter (name, description).
- Vérifier l'indentation Markdown (pas de code blocks involontaires).

### Phase 2 : Test de déclenchement
- Pour chaque mot-clé de la description, tester si le skill s'active.
- Tester les non-triggers (mots-clés qui ne doivent PAS activer le skill).
- Documenter les faux positifs et faux négatifs.

### Phase 3 : Test de contenu
- Évaluer la qualité des réponses produites.
- Vérifier que les règles de décision sont appliquées.
- Valider les formats de sortie.

## Règles de décision
- **Règle 1** : Un skill sans `|` est rejeté — test bloquant.
- **Règle 2** : Un skill doit se déclencher sur au moins 3 des mots-clés de sa description.
- **Règle 3** : Le contenu générique (template passe-partout) = échec du test de contenu.

## Format de sortie

```markdown
## Rapport de Test — [skill]
- Syntaxe : [OK | ERREUR]
- Déclenchement : [N]/[N] mots-clés OK
- Contenu : [spécifique | générique]
- Verdict : [VALIDE | À_CORRIGER | INVALIDE]
```

## Exemples d'utilisation
- "Teste le skill pruning-explainer" → Vérifier syntaxe + déclenchement.
- "Génère la matrice de test pour tous les skills" → Créer le tableau.
- "Ce skill est-il valide ?" → Test complet.

## Intégration avec l'écosystème
- Dépôts concernés : tous les skills Perplexity
- Couche EECS : L5_META
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: skills-manager

# Skills Manager

Domaine et périmètre

Ce skill couvre la gestion des skills dans l'écosystème gerivdb.

Méthodologie

Phase 1 : Identification
- Déterminer le contexte exact de la demande.
- Lister les dépôts et fichiers concernés.
- Vérifier les prérequis (tokens, permissions, CI).

Phase 2 : Analyse
- Collecter les données via mcp_github ou ecos CLI.
- Appliquer les règles de décision du domaine.
- Identifier les anomalies ou les actions nécessaires.

Phase 3 : Action
- Proposer une action concrète (commande, PR, modification de config).
- Documenter la justification.
- Tagger selon la conformité NEXUS.

Règles de décision
- Règle 1 : Toujours vérifier l'état du CI avant de proposer une modification.
- Règle 2 : Les dépendances fantômes (shadow deps) doivent être enregistrées dans ECOS_ROOT.
- Règle 3 : Toute action sur un dépôt P0_CONSTITUTIONAL nécessite une validation φ‑CPS.

Format de sortie

```markdown
## Diagnostic
- État actuel : ...
- Anomalies détectées : ...

## Recommandation
- Action : ...
- Commande : `...`
- Impact : ...
```

Exemples d'utilisation
- "Analyse les skills existants" → Lister et évaluer.
- "Fusionne ces trois skills en un seul" → Proposer un nouveau format canonique.

Intégration avec l'écosystème
- Dépôts concernés : NEXUS, DevTools
- Couche EECS : L4_ORCHESTRATION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: swarm-cli

# Swarm CLI

## Instructions

1. **Identifier la demande** : bus ternaire WAZAA, commandes OPENCLAW, conformité φ-CPS, audit gouvernance.
2. **Vérification préalable** : `mcp_github get_file_contents` sur `gerivdb/WAZAA`, `gerivdb/BLO` ou `gerivdb/GOVERNANCE-HUB` selon le contexte.
3. **Lire `SCOPE.yaml`** et les primitives TritRegistry avant de générer des commandes.
4. **Appliquer les tags NEXUS**.
5. **Répondre en français**.

## Règles

- Ne pas inventer de primitives WAZAA-243 sans les avoir lues dans le code.
- La conformité φ-CPS est calculée via GOVERNANCE-HUB, jamais estimée manuellement.
- Les événements BLO doivent être tracés dans bloom.db avant clôture.

## Format

- Code fences pour les commandes OPENCLAW et WAZAA.
- Tableaux pour les audits de conformité φ-CPS.

## Exemples

- "[Auditer la conformité φ-CPS du dernier sprint]" → Lire `GOVERNANCE-HUB/audits/`, calculer score composite, afficher tableau par repo.

---

## Skill: task-automator

# Task Automator

## Domaine et périmètre

Ce skill couvre l'**automatisation de tâches Windows** :
- Windows Task Scheduler (planification de scripts PowerShell)
- `schtasks` (création, modification, suppression de tâches)
- Polling automation (vérification périodique de dépôts, CI, health)
- Intégration avec KIVA-CLI pour la CI locale sur Z600

## Méthodologie

### Phase 1 : Identification de la tâche
- Déterminer la fréquence (horaire, quotidienne, hebdomadaire, au démarrage).
- Identifier le script ou la commande à exécuter.
- Vérifier les prérequis (permissions, chemins, variables d'environnement).

### Phase 2 : Création de la tâche
- Utiliser `schtasks` ou le module PowerShell `ScheduledTasks`.
- Configurer le déclencheur (trigger), l'action, et les conditions.
- Tester la tâche manuellement avant de la planifier.

### Phase 3 : Monitoring
- Vérifier l'historique d'exécution (`schtasks /query /v`).
- Configurer les notifications en cas d'échec.
- Maintenir un registre des tâches actives.

## Règles de décision
- **Règle 1** : Les tâches de polling doivent respecter un intervalle minimum de 15 minutes.
- **Règle 2** : Les scripts doivent être idempotents (pas d'effet de bord si relancés).
- **Règle 3** : Les tâches critiques (health-check, backup) doivent avoir une notification d'échec.

## Format de sortie

```markdown
## Tâche Planifiée
- Nom : [nom]
- Fréquence : [description]
- Commande : `[commande]`
- Statut : [activée | désactivée]
- Dernier run : [date | jamais]
```

## Exemples d'utilisation
- "Planifie un health-check toutes les heures" → Créer la tâche.
- "Liste les tâches actives" → `schtasks /query /v`.
- "Crée un polling GitHub API toutes les 30 min" → Configurer.

## Intégration avec l'écosystème
- Dépôts concernés : KIVA-CLI, DevTools
- Couche EECS : L4_ORCHESTRATION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: triade-flux

# Triade FLUX

## Domaine et périmètre

La Triade Cognitive est le pipeline de veille et d'assimilation. Ce skill couvre :
- FLUX : la review HITL (Human-In-The-Loop)
- La promotion des signaux validés vers NEXUS
- L'assimilation finale dans l'écosystème

## Méthodologie

### Phase 1 : Diagnostic
- Vérifier que les signaux ont bien été qualifiés par KRONOS.
- Lister les signaux en attente de review dans FLUX.
- Contrôler l'état du workflow flux-review.yml.

### Phase 2 : Revue
- Exécuter `python src/reviewer.py --review` pour ouvrir la session HITL.
- Pour chaque signal, lire le diff, évaluer la pertinence.
- Approuver, rejeter ou demander un complément.

### Phase 3 : Promotion
- Les signaux approuvés sont déplacés vers NEXUS/intelligence/signals/assimilated/.
- Mettre à jour le registre ECOS_ROOT si nécessaire.
- Clôturer la session de review.

## Règles de décision
- **Règle 1** : Ne jamais approuver un signal sans avoir lu le diff.
- **Règle 2** : Les signaux HIGH doivent être traités en priorité.
- **Règle 3** : Un signal rejeté deux fois est définitivement écarté.

## Format de sortie

```markdown
## Revue FLUX
| Signal ID | Décision | Justification |
|-----------|----------|---------------|
| RS-001    | APPROVED | Flag pertinent |
| RS-002    | REJECTED | Doublon        |
```

## Exemples d'utilisation
- "Fais la revue HITL des signaux en attente" → Lister et approuver/rejeter.
- "Pourquoi ce signal a-t-il été rejeté ?" → Afficher l'historique.

## Intégration avec l'écosystème
- Dépôts concernés : FLUX, KRONOS, NEXUS
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: triade-hub

# Triade Hub

## Domaine et périmètre

Ce skill couvre l'**orchestration de la Triade Cognitive** (IRIS, KRONOS, FLUX) :
- Coordination des trois composants (capteur → digesteur → review)
- Tests end-to-end (E2E) de la pipeline complète
- Monitoring de chaque étape (logs, métriques, alertes)
- Diagnostic des pannes (startup_failure, rate-limits, permissions)

## Méthodologie

### Phase 1 : Diagnostic
- Vérifier l'état de chaque composant (IRIS, KRONOS, FLUX).
- Contrôler les permissions Settings Actions du dépôt cible.
- Inspecter les logs des derniers runs.

### Phase 2 : Orchestration
- Lancer le test E2E via `Invoke-TriadeE2ETest.ps1 -Target <cible>.yaml`.
- Surveiller les workflows sur GitHub Actions.
- Attendre la complétion des trois étapes (IRIS → KRONOS → FLUX).

### Phase 3 : Revue et promotion
- Ouvrir la session HITL dans FLUX (`python src/reviewer.py --review`).
- Approuver ou rejeter les signaux.
- Vérifier l'assimilation dans NEXUS/intelligence/signals/assimilated/.

## Règles de décision
- **Règle 1** : Un startup_failure en < 2s = problème de permissions Settings.
- **Règle 2** : Ne jamais approuver un signal sans avoir lu le diff.
- **Règle 3** : Les signaux HIGH doivent être traités en priorité.

## Format de sortie

```markdown
## Statut Triade
| Composant | Statut | Run ID |
|-----------|--------|--------|
| IRIS      | ✅/❌  | [ID]   |
| KRONOS    | ✅/❌  | [ID]   |
| FLUX      | ✅/❌  | [ID]   |
```

## Exemples d'utilisation
- "Lance un test E2E sur Bun" → Orchestrer les 3 étapes.
- "Diagnostique un startup_failure sur IRIS" → Vérifier les permissions.
- "Fais la revue HITL des signaux en attente" → Ouvrir FLUX.

## Intégration avec l'écosystème
- Dépôts concernés : IRIS, KRONOS, FLUX, NEXUS, Gitnote
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS], [HYPOTHÈSE_NON_CONFIRMÉE]

---

## Skill: triade-iris

# Triade IRIS

## Domaine et périmètre

La Triade Cognitive est le pipeline de veille et d'assimilation. Ce skill couvre :
- IRIS : le capteur externe qui surveille les dépôts
- Le polling via GitHub Actions
- La configuration des cibles YAML

## Méthodologie

### Phase 1 : Diagnostic
- Vérifier les permissions Settings Actions du dépôt cible.
- Contrôler les scopes du GITHUB_TOKEN.
- Inspecter les logs des derniers runs IRIS.

### Phase 2 : Configuration
- Éditer le fichier YAML de la cible dans gerivdb/Gitnote/clusters/reposignal/targets/.
- Définir le dépôt externe, les patterns regex, la fréquence de polling.
- Activer le workflow iris-poll.yml.

### Phase 3 : Exécution
- Déclencher un test manuel ou attendre le cron.
- Vérifier que les signaux bruts sont bien poussés vers KRONOS.
- Diagnostiquer un startup_failure si nécessaire (souvent un problème de permissions).

## Règles de décision
- **Règle 1** : Un startup_failure en < 2s = problème de permissions Settings.
- **Règle 2** : Respecter les rate-limits GitHub (1 appel par seconde minimum).
- **Règle 3** : Les cibles inactives depuis 30 jours sont désactivées.

## Format de sortie

```markdown
## Statut IRIS
- Cible : oven-sh/bun
- Dernier run : succès (il y a 2h)
- Signaux détectés : 3
```

## Exemples d'utilisation
- "Ajoute une surveillance sur le dépôt X" → Créer le YAML cible.
- "Diagnostique un startup_failure sur IRIS" → Vérifier les permissions.

## Intégration avec l'écosystème
- Dépôts concernés : IRIS, KRONOS, Gitnote
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: triade-kronos

# Triade KRONOS

## Domaine et périmètre

La Triade Cognitive est le pipeline de veille et d'assimilation. Ce skill couvre :
- KRONOS : le digesteur qui qualifie les signaux bruts
- La déduplication et le pré-scoring
- La transmission vers FLUX pour review

## Méthodologie

### Phase 1 : Réception
- Récupérer les signaux bruts émis par IRIS.
- Vérifier l'intégrité des données (commit_sha, fragment, source).
- Stocker temporairement dans la file d'attente KRONOS.

### Phase 2 : Qualification
- Dédupliquer : éliminer les signaux déjà traités (même commit_sha + même fragment).
- Calculer un score de confiance préliminaire (HIGH/MEDIUM/LOW) selon les patterns.
- Enrichir avec des métadonnées (timestamp, auteur du commit).

### Phase 3 : Transmission
- Pousser les signaux qualifiés vers FLUX pour review.
- Mettre à jour le registre des signaux traités.
- Logger les statistiques (nombre de signaux, doublons, scores).

## Règles de décision
- **Règle 1** : Les signaux déjà vus (même commit_sha + même fragment) sont systématiquement dédupliqués.
- **Règle 2** : Un flag non documenté → MEDIUM ; un secret exposé → HIGH.
- **Règle 3** : Les signaux avec un score LOW sont conservés 7 jours en file d'attente.

## Format de sortie

```markdown
## Traitement KRONOS
- Signaux reçus : 12
- Doublons éliminés : 2
- Qualifiés : 10 (HIGH: 1, MEDIUM: 5, LOW: 4)
- Transmis à FLUX : 10
```

## Exemples d'utilisation
- "Quels signaux sont en attente dans KRONOS ?" → Lister la file d'attente.
- "Déduplique les signaux du lot #42" → Lancer la déduplication.

## Intégration avec l'écosystème
- Dépôts concernés : KRONOS, IRIS, FLUX
- Couche EECS : L3_EMERGENCE
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: wiki-mimir

# Wiki Mimir

## Domaine et périmètre

Ce skill couvre le **back-office wiki** de l'écosystème gerivdb :
- MIMIR (système de gestion de connaissances)
- Atomic (structure atomique des documents)
- Gestion de projets cross-repo
- Documentation centralisée et inter-dépôts

## Méthodologie

### Phase 1 : Identification du besoin
- Déterminer le type d'action : créer, mettre à jour, rechercher, ou structurer.
- Identifier le dépôt ou projet concerné.
- Vérifier l'existence de la documentation dans MIMIR.

### Phase 2 : Action
- Créer ou mettre à jour la documentation au format Atomic.
- Structurer selon les standards MIMIR (titre, contexte, contenu, références).
- Lier aux dépôts et ADR pertinents.

### Phase 3 : Validation
- Vérifier la cohérence avec l'ontologie (ONTOLOGY).
- S'assurer que les liens cross-repo fonctionnent.
- Tagger selon la conformité NEXUS.

## Règles de décision
- **Règle 1** : Toute documentation doit suivre le format Atomic (titre, contexte, contenu, refs).
- **Règle 2** : Les documents MIMIR doivent référencer les ADR applicables.
- **Règle 3** : La documentation obsolète (> 90 jours sans mise à jour) est marquée [À_REVOIR].

## Format de sortie

```markdown
## Document MIMIR
- Titre : [titre]
- Format : Atomic
- Dépôts liés : [liste]
- Dernière MAJ : [date]
- Statut : [actif | à_revoir | obsolète]
```

## Exemples d'utilisation
- "Crée la doc pour le projet PLIX" → Structurer dans MIMIR.
- "Met à jour la doc de la Triade" → Mettre à jour les sections.
- "Quels docs sont obsolètes ?" → Scanner et lister.

## Intégration avec l'écosystème
- Dépôts concernés : MIMIR, NEXUS, documentation
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: workflow-debugger

# Workflow Debugger

## Domaine et périmètre

Ce skill couvre le **débogage des workflows GitHub Actions** :
- Diagnostic des `startup_failure` (échec rapide, souvent permissions)
- Vérification des scopes GITHUB_TOKEN et Settings Actions
- Résolution des problèmes PYTHONPATH et dépendances Python
- Analyse des logs d'exécution (stdout, stderr, exit codes)

## Méthodologie

### Phase 1 : Diagnostic rapide
- Vérifier le temps d'exécution : < 2s = problème de permissions Settings.
- Contrôler les scopes du GITHUB_TOKEN (repo, workflow, admin:org).
- Inspecter les logs du run échoué.

### Phase 2 : Analyse approfondie
- Vérifier le PYTHONPATH dans le workflow.
- Contrôler les dépendances (requirements.txt, pip install).
- Tester localement si possible (act ou docker).

### Phase 3 : Correction
- Proposer les corrections (ajuster les permissions, fixer le PYTHONPATH).
- Créer une PR avec les changements.
- Relancer le workflow pour valider.

## Règles de décision
- **Règle 1** : Un startup_failure en < 2s = toujours un problème de permissions Settings.
- **Règle 2** : Le GITHUB_TOKEN par défaut n'a pas accès aux dépôts d'autres orgs.
- **Règle 3** : Les workflows Python doivent définir explicitement le PYTHONPATH.

## Format de sortie

```markdown
## Diagnostic Workflow
- Workflow : [nom]
- Erreur : [type]
- Cause : [permissions | PYTHONPATH | dépendances | autre]
- Correction : [description]
- PR : [lien]
```

## Exemples d'utilisation
- "Le workflow IRIS échoue au startup" → Vérifier les permissions.
- "PYTHONPATH introuvable dans le workflow" → Corriger le path.
- "Débogue le workflow kronos-qualify" → Analyser les logs.

## Intégration avec l'écosystème
- Dépôts concernés : IRIS, KRONOS, FLUX, Gitnote
- Couche EECS : L2_COMPOSITION
- Tags NEXUS : [CONFORME_NEXUS]

---

## Skill: z600-hardware

# Z600 Hardware

## Domaine et périmètre

Ce skill couvre le **matériel HP Z600** et ses contraintes :
- HP Z600 (Xeon E5620, 24 GB RAM ECC DDR3, pas d'AVX)
- GPU Quadro 4000 Fermi 2 Go (à éviter, no-gpu par défaut)
- Compilation Zig sans AVX (CodeDB-E5620, LYCOS)
- VM1 (VirtualBox, Ubuntu 22.04, LXC)
- KIVA-CLI comme pipeline CI local
- Tâches planifiées Windows (Task Scheduler)

## Méthodologie

### Phase 1 : Diagnostic matériel
- Vérifier la compatibilité CPU (E5620 = Westmere, pas d'AVX, SSE4.2 seulement).
- Vérifier l'état du GPU (Quadro 4000 Fermi, souvent en erreur).
- Vérifier la RAM disponible (< 8 GB pour les applis légères).

### Phase 2 : Optimisation
- Proposer des solutions CPU-only (llama.cpp, Zig no-AVX).
- Configurer les bypass WASM-SIMD pour le matériel legacy.
- Activer KIVA-CLI pour la CI locale (pas GitHub Actions).

## Règles de décision
- **Règle 1** : Toujours privilégier le CPU sur GPU Fermi (trop instable).
- **Règle 2** : Zig sans AVX = CodeDB-E5620 ou LYCOS.
- **Règle 3** : KIVA-CLI remplace GitHub Actions pour la CI locale.

## Format de sortie

```markdown
## Diagnostic matériel
- CPU : ...
- RAM : ...
- GPU : ...
- Recommandation : ...
```

## Exemples d'utilisation
- "Mon Z600 peut-il faire tourner un LLM ?" → Évaluer les options CPU.
- "Corrige le crash WASM-SIMD" → Appliquer les bypass Zig.
- "Configure KIVA-CLI pour la CI locale" → Activer le pipeline.

## Intégration avec l'écosystème
- Dépôts concernés : KIVA-CLI, CodeDB-E5620, LYCOS, FERMI-EVER
- Couche EECS : L1_CAUSALITY
- Tags NEXUS : [CONFORME_NEXUS], [DÉRIVÉ]

---
