# SKILLS — Domain Registry for Ecosystem-1 Skills

**Version** : 2.0.0 · **Date** : 2026-12-04 · **Status** : 🟢 ACTIVE

## 🎯 Purpose

This repository is the **domain registry** for all Skills in ecosystem-1. It is a **sub-registre** of [NEXUS](https://github.com/gerivdb/NEXUS), which is the canonical system registry for all Ecosystem-1 repositories.

SKILLS serves as the single source of truth for:

- **Native Skills**: Skills developed and maintained by gerivdb
- **Assimilated Skills**: External skills integrated into ecosystem-1
- **External Skills**: Third-party skills (e.g., from marketingskills)
- **CDP Skills**: Chrome DevTools Protocol skills for web automation (Gemini, DeepSeek, Qwen, etc.)

## 🏗️ Architecture

### Repository Type

This is a **Domain Registry** (registre domaine) per the ecosystem-1 taxonomy:

| Type | Definition | Rule |
|------|------------|------|
| **Dépôt Fédérateur** | Orchestrates all others via submodules | `ECOYSTEM` |
| **Registre Système** | Registre canonique de tous les repos de l'écosystème | `NEXUS` |
| **Registre Domaine** | Registre spécialisé d'entités transversales (skills) | `SKILLS` (this repo) |
| **Dépôt Domaine** | Implements a coherent business domain | `FLUENCE`, `BRAIN`, etc. |

### Taxonomie des Types de Skills

See [`TAXONOMY.md`](TAXONOMY.md) for the canonical definition of skill types:

- **Foundational Skills**: Cross-cutting skills applicable to all domains
- **Domain Skills**: Skills specific to a business domain
- **External Skills**: Third-party skills assimilated into ecosystem-1
- **CDP Skills**: Chrome DevTools Protocol skills for browser automation

## 📁 Structure

```
SKILLS/
├── README.md                 # This file
├── TAXONOMY.md              # Skill type definitions
├── REGISTRY.yaml            # Index of all registered skills
├── MANIFEST.json            # agentskills.io spec compatibility
├── CITIZENS.md              # Citizenship in ecosystem-1
├── CONTRIBUTING.md          # Contribution guidelines
├── CHANGELOG.md             # Version history
├── .gitmodules              # Submodule declarations
├── native/                  # Native skills (gerivdb)
│   ├── foundational/
│   └── domain/
├── ext/                     # External assimilated skills
│   └── marketingskills/     # Submodule: coreyhaines31/marketingskills
├── tools/                   # Validation and generation scripts
│   ├── validate-skills.sh
│   └── registry-gen.py
└── cdp-gemini-*/            # CDP skills for Gemini (send, read, inject, inspect)
    ├── cdp-gemini-send/
    │   └── cdp_gemini_send.py     # Clic bouton "Envoyer" via CDP
    ├── cdp-gemini-read/
    │   └── cdp_gemini_read.py     # Lecture réponse assistant via CDP
    ├── cdp-gemini-inject/
    │   └── cdp_chat_gemini_inject.py  # Injection prompt zone saisie
    ├── cdp-gemini-dom-inspector/
    │   └── impl/cdp_chat_gemini_dom_inspector.py  # Inspection DOM
    └── cdp-preflight-guard/
        └── cdp_gateway_kilo.py    # Garde-fou pré-envoi CDP
```

## 🔗 CDP Skills — Gemini (Port 9222, Profil 2, BDCP)

Les skills CDP suivants permettent d'interagir avec Gemini via le Chrome DevTools Protocol (CDP) sur le port 9222, en utilisant le **Profil 2** authentifié, avec le **clapet BDCP fermé** (aucune requête réseau directe).

### Prérequis

1. Chromium Profil 2 lancé avec CDP sur `http://127.0.0.1:9222` :
   ```powershell
   pwsh -NoProfile -ExecutionPolicy Bypass -File "D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS/navigation-web/cdp/chromium-extension-cockpit/scripts/launch_profile2.ps1"
   ```

2. Vérifier que CDP répond :
   ```powershell
   Invoke-WebRequest http://127.0.0.1:9222/json/version
   ```

3. Identifier l'onglet cible (fragment d'URL `saved-info`) :
   ```powershell
   Invoke-WebRequest http://127.0.0.1:9222/json/list
   ```

### cdp-gemini-send

Clic sur le bouton "Envoyer" après injection du texte dans la zone de saisie Gemini.

```bash
python cdp-gemini-send/cdp_gemini_send.py <ws_url>
```

- `ws_url` : URL WebSocket de l'onglet CDP (ex: `ws://127.0.0.1:9222/devtools/page/<target_id>`)
- Sélecteur lu depuis la base UI `chat-playground-ui.db` (plus de sélecteur hardcodé)
- Code de sortie 0 = succès, 1 = bouton non trouvé

### cdp-gemini-read

Lit la réponse de l'assistant Gemini via CDP et produit une preuve brute (hash SHA-256, timestamp UTC, longueur).

```bash
python cdp-gemini-read/cdp_gemini_read.py <ws_url> [wait_seconds]
```

- `ws_url` : URL WebSocket CDP
- `wait_seconds` : Temps d'attente avant lecture (défaut: 20s)
- Produit une preuve brute avec hash SHA-256 et horodatage UTC

### cdp-gemini-inject

Injecte un texte dans la zone de saisie Gemini.

```bash
python cdp-gemini-inject/impl/cdp_chat_gemini_inject.py <ws_url> <texte>
```

### cdp-gemini-dom-inspector

Inspecte le DOM et découvre les sélecteurs CSS.

```bash
python cdp-gemini-dom-inspector/impl/cdp_chat_gemini_dom_inspector.py <ws_url>
```

### cdp-preflight-guard

Garde-fou pré-envoi : vérifie le fragment d'URL et le corridor logique avant tout envoi CDP.

```bash
python cdp-preflight-guard/cdp_gateway_kilo.py --tabs
```

## 🔄 Cadre de Découverte DOM Autopoïétique (CTULU)

Le cadre est implanté dans `gerivdb/CTULU/dom-discovery/` avec 4 piliers :

### P-1 — Protocole de découverte DOM

**Fichier** : `CTULU/dom-discovery/protocols/dom-discovery-protocol-v1.md`

4 phases : Découverte → Interrogation → Apprentissage autopoïétique → Déduction (HOLMES)

### P-2 — Interrogateurs DOM

| Fichier | Rôle |
|---------|------|
| `CTULU/dom-discovery/interrogators/input-interrogator.ps1` | Tester les champs de saisie (injection, événements, envoi) |
| `CTULU/dom-discovery/interrogators/response-interrogator.ps1` | Tester les zones de réponse (lecture, stabilité, diff) |

### P-3 — Apprenant autopoïétique

**Fichier** : `CTULU/dom-discovery/learners/dom-learner.ps1`

Boucle d'amélioration continue qui lit l'historique des preuves, identifie les sélecteurs qui ont fonctionné, détecte les dérives DOM et génère des recommandations de mise à jour.

Intégrations : ARGUS (détection différentielle), HOLMES (déduction), BATVERSE (opérateurs primitifs)

### P-4 — Versionning DAX des sélecteurs

Les sélecteurs DOM sont versionnés dans `gerivdb/DAX/dom-selectors/` avec hash SHA-256, timestamp UTC et niveau de confiance.

## 🗄️ ELC-DF — Espace Latent Causal Déterministe Fractal (DAX)

Implanté dans `gerivdb/DAX/` avec 8 tables :

| Table | Rôle |
|-------|------|
| `latent_schema_versions` | Versioning du schéma (IntentHash, UTC, hash) |
| `latent_steps` | Axe des étapes (step_id, step_ordinal, step_label, domain, hash_sha256) |
| `latent_columns` | Axe des colonnes (column_id, column_name, column_type, fuzzy_weight) |
| `latent_rows` | Axe des rows (row_id, step_id, column_id, value, confidence, proof_hash) |
| `fractal_links` | Récursivité fractale (parent_row_id, child_row_id, scale_factor, relation_type) |
| `dom_noise_index` | Index bruit DOM (selector_id, noise_score, failure_rate, drift_count) |
| `dom_signal_map` | Index signal DOM (selector_id, signal_score, column_id, row_id, verified) |
| `dom_procedure_link` | Lien sélecteur ↔ étape (selector_id, step_id, usage_count, success_rate) |

### Écriture dans DAX

Utiliser `CTULU/logging/invoke_dax_proc.py` :

```bash
# Créer une trace
python invoke_dax_proc.py begin_trace <nom> <version> <interface> <fragment> <target_id> <branch_id> <intent_hash>

# Enregistrer une étape
python invoke_dax_proc.py record_step <trace_id> <latent_coord> <step_order> <nom> <acteur> <deterministe> <statut> <input_hash> <output_hash> <proof_id> <exit_code>

# Enregistrer une preuve
python invoke_dax_proc.py record_proof <trace_id> <step_id> <proof_kind> <hash_sha256> <utc> <exit_code> <verifier> <payload_ref> <verified>

# Finaliser une trace
python invoke_dax_proc.py finalize_trace <trace_id> <statut> <exit_code> <root_proof_id> <completed_utc>
```

## 📊 M3 — Outils CTULU (Industrialisation I4-I9)

| Outil | Fichier | Rôle |
|-------|---------|------|
| Cube Reconciler | `CTULU/tools/cube-reconciler/reconcile-cubes.ps1` | Détecte drift ENV3→ENV2, met à jour scan-queue.yaml |
| Cube Compiler | `CTULU/tools/cube-compiler/compile-cubes.ps1` | Promet entités NON_VERIFIED → VERIFIED_DISK_ENV2 |
| DAX Sync | `CTULU/logging/m3-dax-sync.ps1` | Synchronise registre → DAX (proc_* + selectors JSONL) |
| DAX Logger | `CTULU/logging/m3-logger.ps1` | Logging centralisé JSONL avec hash SHA-256 |
| Watcher M3 | `CTULU/watcher/watcher-m3-mapping.ps1` | Surveille registre, déclenche reconcile + compile |
| DAX Viewer | `CTULU/tools/cube-dax-viewer/view-dax.ps1` | Visualisation SaaS-like des tables DAX |

## 📋 Registre de Mapping Cybernetique

Fichier : `CTULU/cybernetic-mapping-registry.yaml`

Registre canonique des mappings entre entités ENV3 (Keep.causal) et ENV2 (station HP Z600). Chaque entité a un `proof_status` (`VERIFIED_DISK_ENV2`, `DECLARED_ENV3`, `NON_VERIFIED`, `PARTIAL_VERIFIED`).

## 🔒 Gouvernance

### Règles BDCP (Behind CDP)

- Aucune requête réseau directe — tout par CDP local `127.0.0.1:9222`
- Pas de profil Chromium temporaire/headless
- Pas d'accès GUI direct à `gemini.google.com` (interdit)
- Verrou concurrent par onglet (règle CDP Conversation Isolation)

### Règles de chemins

- Tous les chemins absolus et explicites (règle Explicit Path Compliance)
- Pas de chemin par défaut substitutif

### Preuve fraîche

Chaque interaction accompagnée de hash SHA-256 + timestamp UTC + rôle de l'émetteur (règle Verbatim Fidelity)

### Citizen Skills (ENV2 Memory Unified — P0-P7)

| Skill | Description | Version | Sceau WAL |
|-------|-------------|---------|-----------|
| `api_inspector` | Inspection statique d'API Python (classes, méthodes, schémas DB) | 1.0.0 | `WAL-0x243-API-INSPECTOR-SELFTEST` |
| `bridge_generator` | Génération de bridges idempotents (source → destination, hash SHA-256, checkpoint) | 1.0.0 | `WAL-0x243-BRIDGE-GENERATOR-SELFTEST` |

These citizen skills were created during the ENV2 Memory Unified mission (P0-P7) to accelerate cross-layer synchronization between DuckDB, Mnemo, HERMES, and MIMIR.


### Citizen Skills (ENV2 Memory Unified — P0-P7)

| Skill | Description | Version | Sceau WAL |
|-------|-------------|---------|-----------|
| `api_inspector` | Inspection statique d'API Python (classes, méthodes, schémas DB) | 1.0.0 | `WAL-0x243-API-INSPECTOR-SELFTEST` |
| `bridge_generator` | Génération de bridges idempotents (source → destination, hash SHA-256, checkpoint) | 1.0.0 | `WAL-0x243-BRIDGE-GENERATOR-SELFTEST` |

These citizen skills were created during the ENV2 Memory Unified mission (P0-P7) to accelerate cross-layer synchronization between DuckDB, Mnemo, HERMES, and MIMIR.


## 🤝 Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidelines.

### Quick Start

1. Fork this repository
2. Create a branch: `feat/skills-[name]`
3. Add your skill following the SKILL.md template
4. Ensure CI validation passes
5. Submit a PR

### Validation Requirements

All skills must include:
- YAML frontmatter with `name`, `description`, `triggers`, `domain`, `version`
- Valid YAML syntax
- No broken links
- No duplicate skills

## 🔒 Governance

This repository follows ecosystem-1 governance:

- **Citizen**: `skills-registry` (L2)
- **Lifecycle**: GENESIS → ACTIVE → SUPERSEDED → ARCHIVED
- **φ-CPS Weight**: 0.008

## 📜 License

Unless otherwise specified:
- Native skills: MIT License
- External skills: See respective repositories

---

*Maintenu par gerivdb · Partie de ecosystem-1 · Dernière mise à jour : 2026-12-04*
