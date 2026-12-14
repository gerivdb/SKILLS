# Plan — Indexation WAZAA des règles dax-rule-validator

**Chemin du plan :** `.kilo/plans/1797026400000-wazaa-rule-indexation.md`
**Cible :** bus d'événements WAZAA — `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\`
**Source de vérité :** `dax_sot.db` (`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db`), table `rules`
**Objectif :** publier sur le bus WAZAA l'indexation de chaque règle invariante du validateur `dax-rule-validator`, notamment `RULE-M3-CYCLE-005` (coupe-circuit anti-cycle M3), avec preuve matérielle (hash SHA-256 + timestamp UTC) inscrite dans l'audit chain WAZAA.

## Contexte

Le validateur `dax-rule-validator` (Rust + Rhai + SQLite) est opérationnel : 13 règles inscrites dans `dax_sot.db` (8 existantes + 4 M3 + RULE-M3-CYCLE-005), détection de cycle M3 par DFS coloriage implémentée et testée (2 tests Rust passés), 29 vérifications invariantes → code 0, violation → code 1.

WAZAA est le bus d'événements ENV2 (bus_ternaire), repos Python sous `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\`. Il expose :
- Convention de topics : `{strate}/{repo}/{event}` (ex: `L4-TOOLS/WAZAA/bus/event_published`)
- Registre de topics : `channels/channels.index.yaml`
- Registre de schémas : `schemas/index.yaml` + fichiers `schemas/events/*.json`
- Schéma canonique d'événement : `contracts/event_schema.yaml`
- Modèle message : `WazaaMessage` (id, topic, msg_type, source, target, payload, strate L0-L5, intent_hash, wal_trace, timestamp)
- Audit chain : `src/bus/audit_chain.py` (chaîne de hachage tamper-evident)
- Persistent store : `src/bus/persistent_store.py` (SQLite + JSONL + FTS5)

Aucun citizen WAZAA n'indexe actuellement les règles DAX. L'indexation WAZAA est manquante.

## Décisions architecturales

| Décision | Valeur | Justification |
|----------|--------|---------------|
| Topic d'indexation | `L4-TOOLS/DAX/rules/indexed` | Convention `{strate}/{repo}/{event}` ; strate L4, repo DAX, événement `rules/indexed` |
| Type de message | `GUARD` | Règle d'invariante / garde de gouvernance |
| Émetteur (source) | `dax-rule-validator` | Nom canonique du validateur (résolu contre nomenclature) |
| Cible (target) | `WAZAA-BUS` | Bus central ENV2 |
| Strate | `L4` | L'outil `dax-rule-validator` réside en L4-TOOLS |
| Schéma d'événement | `wazaa_rule_indexed.schema.json` | Nouveau schéma sous `schemas/events/` |
| Citizen publie | `citizen-wazaa-rule-indexer` | Nouveau citizen L3_EMERGENCE |
| Preuve matérielle | Hash SHA-256 du contenu règle + timestamp UTC | Inscrit dans `payload` + audit chain WAZAA |
| Activation de RULE-M3-CYCLE-005 | Non activée dans `validate_all` (déjà décidé) | Préserve les 29 checks → exit 0 ; exposée comme règle séparée |

## Tâches ordonnées (spécification pour agent code)

### T-1 — Préflight de noms propres et du bus
- Vérifier `known_repositories.yaml` : `gerivdb/DAX` (local_path `D:\DO\WEB\TOOLS\L1-INFRA\DAX`), `gerivdb/WAZAA` (local_path `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA`), `gerivdb/SKILLS`.
- Vérifier `channels/channels.index.yaml` : absence de topic déjà déclaré pour `L4-TOOLS/DAX/rules/indexed` (ou réutiliser un topic existant équivalent).
- Vérifier `schemas/index.yaml` : absence de schéma `wazaa_rule_indexed`.
- Vérifier que le bus WAZAA est joignable (server sur port 1873 / HTTP 8200 / WebSocket 8765, selon déploiement local).
- Livrable : rapport de préflight avec confirmation des noms propres et de la disponibilité du bus.

### T-2 — Créer le schéma d'événement WAZAA
- Créer `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\schemas/events/wazaa_rule_indexed.schema.json`.
- Champs : `rule_id`, `rule_description`, `rule_severity`, `rule_source_file`, `rule_hash_sha256`, `rule_db_path`, `indexed_at_utc`, `validator_version`, `wal_trace`.
- Livrable : fichier schéma JSON valide.

### T-3 — Déclarer le topic dans le registre de canaux
- Ajouter l'entrée `L4-TOOLS/DAX/rules/indexed` dans `channels/channels.index.yaml` (topic, event `RULE_INDEXED`, direction outbound, emitter `dax-rule-validator`, status `active`, payload_fields, consumers, declared_in).
- Livrable : entrée topic déclarée.

### T-4 — Référencer le schéma dans l'index de schémas
- Ajouter `wazaa_rule_indexed` → chemin du schéma dans `schemas/index.yaml`.
- Livrable : schéma référencé.

### T-5 — Créer le citizen WAZAA d'indexation
- Créer `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\citizen-wazaa-rule-indexer\` avec :
  - `CITIZEN.md` (id `WAZAA_RULE_INDEXER`, nom, rôle, stratum `L3_EMERGENCE`, status `active`, path, entry_point, capabilities, intent_hash, dependencies `dax-rule-validator`, `WAZAA`, `dax_sot.db`)
  - `manifest.json`
  - `vex.yaml` (name `wazaa-rule-indexer`, type `citizen`, commande `python` ou `pwsh`, working_dir, auto_start `false`, restart_policy `on-failure`, lock_file, log_file)
  - `run.ps1` (ou script Python) : lit `dax_sot.db` table `rules`, pour chaque règle calcule le hash SHA-256 du contenu (rule_id + description + severity + source_file), publie un événement WAZAA sur `L4-TOOLS/DAX/rules/indexed` avec payload incluant le hash + timestamp UTC, inscrit dans l'audit chain.
- Livrable : citizen créé et cohérent avec la nomenclature (préfixe `citizen-`, kebab-case).

### T-6 — Implémenter la publication (script du citizen)
- Le script de publication :
  1. Ouvre `dax_sot.db` en lecture seule (`mode=ro`).
  2. Lit toutes les règles de la table `rules`.
  3. Pour chaque règle : calcule `sha256(f"{rule_id}|{description}|{severity}|{source_file}")`, génère `timestamp_utc` ISO-8601.
  4. Publie un événement WAZAA par règle sur `L4-TOOLS/DAX/rules/indexed` (msg_type `GUARD`, source `dax-rule-validator`, strate `L4`, payload avec hash + timestamp + wal_trace).
  5. Retourne code 0 si toutes publiées, code 1 si échec.
- Livrable : script fonctionnel, testé.

### T-7 — Test d'indexation de RULE-M3-CYCLE-005
- Exécuter la publication, vérifier que l'événement pour `RULE-M3-CYCLE-005` est présent dans le persistent store WAZAA et dans l'audit chain.
- Vérifier que le hash SHA-256 et le timestamp UTC sont présents dans le payload.
- Livrable : rapport de test avec codes de sortie et preuve matérielle.

### T-8 — Preuve matérielle finale
- Rapport d'indexation : nombre de règles publiées, liste des rule_id, hash SHA-256 de chaque règle, timestamp UTC de publication, statut audit chain (intacte).
- Livrable : rapport avec hash + timestamp UTC.

### T-9 — Skill-ification de la logique d'indexation (amélioration d'élégance)
- Extraire la logique métier pure du citizen dans un skill L4 `dax-rule-wazaa-indexer` sous
  `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-rule-wazaa-indexer/` (SKILL.md + script python).
- Le skill encapsule : lecture rules (mode=ro), hash SHA-256 déterministe, publication WAZAA
  par règle, inscription audit chain + persistent store.
- Refactoriser le citizen `citizen-wazaa-rule-indexer\run.py` pour invoquer le skill
  (pas de duplication de logique : citizen = orchestration, skill = métier).
- Créer le PRD-MOC `PRD-MOC-DAX-RULE-WAZAA-INDEXER-20261211.md` dans
  `GOVERNANCE-HUB/PRD-MOC/`.
- Livrable : skill L4 créé, testé, invoqué par le citizen, PRD-MOC formalisé.

### T-10 — Mécanisme de replay/flush WAZAA (correction lacune n°2)
- Problème : le bus TCP (1873/1874) injoignable → événements captés dans le store local
  `WAZAA\data\wazaa_events.db` mais jamais propulsés sur le bus réseau quand il remonte.
- Créer un mécanisme de réconciliation : détecter la montée du bus TCP, relire le store local,
  republier les événements non encore propagés sur `L4-TOOLS/DAX/rules/indexed`.
- Garantir l'idempotence (déduplication par `rule_id` + `indexed_at_utc`) pour éviter les
  doublons en cas de ré-exécution du skill.
- Persister l'audit chain sur disque (survivre aux redémarrages) au lieu de la recréer
  en mémoire à chaque exécution.
- Livrable : script de replay/test de basculement fichier → réseau, audit chain persistante.

### T-11 — Signature cryptographique / intégrité de la SOT DAX (correction lacune n°4)
- Problème : `dax_sot.db` en clair, aucune signature des entrées `rules`/`m3_primitives`,
  pas de hachage de la base entière. Une modification non détectée serait validée comme bonne.
- Ajouter une colonne `signature` sur les tables `rules` et `m3_primitives` (signature
  éd25519 ou SHA-256 HMAC d'une clé stockée hors base).
- Ajouter un hachage racine (Merkle root ou hash de la base) stocké hors de `dax_sot.db`
  (fichier séparé ou événement WAZAA dédié) pour détecter toute altération entre deux exécutions.
- Le validateur vérifie la signature/hachage avant d'accepter une règle comme valide.
- Livrable : script de signature des entrées, vérification d'intégrité au démarrage du validateur.

### T-12 — Autorité de correction M3 (correction lacune n°3)
- Problème : `detect_m3_cycle()` détecte le cycle mais ne le corrige pas. Pas de politique
  d'écriture sur `m3_primitives.dependencies`. Pas de règle HITL vs auto pour « casser » un cycle.
- Définir qui a l'autorité pour modifier le graphe M3 (M3_DRIVER avec droit d'écriture ?
  HITL obligatoire ?).
- Créer une transaction « casser un cycle » avec pré/post-conditions et preuve d'acyclicité
  après correction, inscrite dans l'audit chain.
- Livrable : spécification de l'autorité de correction M3, script de correction tracée.

### T-13 — Rendu HITL des contre-exemples (correction lacune n°6)
- Problème : le validateur retourne Code 0/1 et un message texte brut. Pas de contre-exemple
  lisible pour un opérateur, pas de carnet « Keep Causal », pas de trace d'acceptation HITL.
- Créer un format de contre-exemple actionnable (liste des arêtes du cycle, primitives
  concernées, dépendances à modifier, impact sur les citizens VEX liés).
- Produire un fichier de preuves HITL séparé (ex: `proofs/hitl/rule-m3-cycle-005-<ts>.json`)
  que l'opérateur peut signer.
- Lier l'acceptation HITL à l'audit chain WAZAA (prouver qu'un humain a validé l'indexation/correction).
- Livrable : rendu HITL des contre-exemples, fichier de preuve signé, lien audit chain.

### T-14 — Bibliothèque standard Rhai `std_m3.rhai` (enrichissement de la logique de preuve)
- Problème : les règles Rhai sont des prédicats simples (`if/else`) sans bibliothèque
  logique partagée, sans journal de décision, sans sandboxing, sans accès contextuel à la SOT DAX.
- Créer `D:\DO\WEB\TOOLS\SKILLS\.kilo\plans\dax-rule-validator\src\rules/std_m3.rhai` contenant
  les prédicats logiques purs pour les primitives M3 (ex: `is_acyclic(graph)`,
  `is_branch_valid(branch_id, status)`, `has_valid_signature(hash, key)`).
- Exposer ces fonctions depuis le code Rust vers l'environnement Rhai.
- Exposer une fonction `dax_query(table, id)` à Rhai pour des preuves contextuelles basées
  sur l'état réel de la SOT.
- Configurer le moteur Rhai avec des limites strictes (max opérations, sandboxing, pas d'I/O
  réseau) pour éviter le déni de service sur la Z600.
- Capturer les variables intermédiaires de Rhai pour produire des journaux de décision
  (explainability) en cas d'échec d'une règle.
- Livrable : fichier `std_m3.rhai`, fonctions exposées depuis Rust, journaux de décision,
  sandboxing activé.

## Risques et atténuations

| Risque | Atténuation |
|--------|-------------|
| Bus WAZAA non déployé / non joignable | Préflight T-1 vérifie la disponibilité ; sinon indexer en mode fichier (persistent store local) et publier dès que le bus est up |
| Conflit de topic existant | Vérifier `channels.index.yaml` avant création ; réutiliser si un topic équivalent existe |
| Hash SHA-256 incohérent | Déterminer l'algorithme de hash dans le plan (SHA-256 sur la concaténation des champs de la règle) et l'appliquer de manière déterministe |
| Nom propre erroné (topic, citizen, schéma) | Vérification contre `known_repositories.yaml` et `channels.index.yaml` à T-1 (règle zéro saisie manuelle) |
| Duplication de logique citizen/skill | Le citizen invoque le skill ; la logique métier réside uniquement dans le skill |
| Événements perdus entre mode fichier et mode réseau | Mécanisme de replay T-10 avec déduplication |
| Altération non détectée de la SOT DAX | Signature cryptographique T-11 + hachage racine hors base |
| Cycle M3 non corrigé, autorité floue | Politique d'écriture M3 T-12, transaction tracée |
| Contre-exemples non lisibles par HITL | Rendu HITL T-13 + fichier de preuve signé |
| Règles Rhai sans bibliothèque logique partagée, sans sandboxing, sans explainability | Bibliothèque standard T-14 + sandboxing + journaux de décision |

## Définition de fait (Definition of Done)

- [ ] Préflight T-1 passé (noms propres confirmés, bus joignable)
- [ ] Schéma `wazaa_rule_indexed.schema.json` créé et valide
- [ ] Topic `L4-TOOLS/DAX/rules/indexed` déclaré dans `channels/index.yaml`
- [ ] Schéma référencé dans `schemas/index.yaml`
- [ ] Citizen `citizen-wazaa-rule-indexer` créé (CITIZEN.md, manifest.json, vex.yaml, run.ps1, run.py)
- [ ] Script de publication implémenté et testé
- [ ] `RULE-M3-CYCLE-005` indexée et présente dans le persistent store + audit chain WAZAA
- [ ] Preuve matérielle : hash SHA-256 + timestamp UTC pour chaque règle publiée
- [ ] PRD-MOC `PRD-MOC-DAX-RULE-WAZAA-INDEXER-20261211.md` créé et formalisé
- [ ] Skill L4 `dax-rule-wazaa-indexer` créé (SKILL.md + script python), testé indépendamment
- [ ] Citizen refactorisé pour invoquer le skill (pas de duplication de logique)
- [ ] Mécanisme de replay/flush WAZAA (T-10) spécifié et testé
- [ ] Signature cryptographique / intégrité SOT DAX (T-11) spécifiée et testée
- [ ] Autorité de correction M3 (T-12) spécifiée
- [ ] Rendu HITL des contre-exemples (T-13) spécifié
- [ ] Bibliothèque standard Rhai `std_m3.rhai` (T-14) créée, fonctions exposées depuis Rust, sandboxing activé
- [ ] Commits pushés sur `SKILLS.git` et `CITIZENS.git`

## Plan file à exécuter

Ce plan est une spécification d'architecture. Un agent code peut exécuter les tâches T-1 à T-8 séquentiellement en utilisant les chemins absolus indiqués. Aucune source n'est modifiée par ce plan ; seules des déclarations de schéma, de topic et un nouveau citizen sont créés à l'implémentation.
