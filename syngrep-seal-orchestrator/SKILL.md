---
type: SKILL
version: "1.0.0"
status: active
date: "20261203"
intent_hash: 0xSKILL_SYNGREP_SEAL_ORCHESTRATOR_20261203
citizen: L0-CANON
layer: L4
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\syngrep-seal-orchestrator\SKILL.md
---

# Skill — syngrep-seal-orchestrator

Wrappe sc_seal_engine.py pour sceller les artefacts Syngrep (.sx/.sg/.sc) dans un dépôt Git local,
produisant un manifeste opposable (source_hash, sx_hash, sg_hash, sc_hash) lié par hash SHA-256.

## Objectifs

- Sceller localement les fichiers .sc produits par l'injecteur Syngrep
- Générer un manifeste opposable liant source et artefacts
- Garantir l'idempotence par sc_hash (skip si déjà scellé)
- Produire un statut SEAL_PASS / SEAL_SKIP / SEAL_FAIL / BLOCKER

## Déclencheurs

- "syngrep seal", "scellement .sc", "sc_seal_engine", "manifeste opposable syngrep"
- "syngrep-seal-orchestrator", "seal syngrep artifacts"

## Entrées

| Paramètre | Type | Description | Défaut |
|-----------|------|-------------|--------|
| source | string | Chemin vers le fichier JSON source | requis |
| vault_dir | string | Dossier vault contenant output.sx/.sg/.sc | requis |
| seal_repo | string | Chemin vers le seal repo Git | requis |
| dry_run | boolean | Mode lecture seule, aucun commit | false |

## Sorties

| Champ | Type | Description |
|-------|------|-------------|
| status | string | SEAL_PASS / SEAL_SKIP / SEAL_FAIL / BLOCKER |
| source_hash | string | SHA-256 du fichier source |
| sc_hash | string | SHA-256 du fichier .sc |
| seal_dir | string | Répertoire de scellement dans le repo Git |
| commit | string | SHA du commit Git (si dry_run=false) |

## GESTES (séquence atomique)

### GESTE-1 — Sceller un artefact .sc

```
python scripts/seal_syngrep.py --source <source.json> --vault-dir <vault> --seal-repo <seal-repo>
```

## Preuve d'exécution

- Horodatage UTC du scellement
- Hash SHA-256 de source, sx, sg, sc
- Commit SHA dans le seal repo (si pas dry-run)
- Statut SEAL_PASS / SEAL_SKIP / SEAL_FAIL / BLOCKER

## Règles d'or

- Commit local uniquement (jamais de push vers remote)
- Idempotent par sc_hash : skip si déjà scellé avec le même hash
- Vérifier que sx_hash et sg_hash dans output.sc correspondent aux fichiers réels
- Identité Git requise (user.name/user.email)

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\syngrep-seal-orchestrator\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\syngrep-seal-orchestrator\impl\seal_syngrep.py` |
| sc_seal_engine | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\scripts\engines\sc_seal_engine.py` |

## Hash de ce skill

Horodatage: 2026-12-03T06:00:00Z | WAL: 0x243 | IntentHash: 0xSKILL_SYNGREP_SEAL_ORCHESTRATOR_20261203
