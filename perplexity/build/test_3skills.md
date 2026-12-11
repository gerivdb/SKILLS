<agent_skills>

### Skill: nexus-core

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

### Skill: adr-manager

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

### Skill: github-config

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

</agent_skills>