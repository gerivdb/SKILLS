---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_ROCKET_PROBE_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/rocket-probe/SKILL.md
path: rocket-probe
name: rocket-probe
description: "Recherche le depot Rocket sur disque et dans known_repositories.yaml, documente l'absence ou integre le mapping DAX<->ROCKET dans DAX_REGISTRE.yaml."
trigger: rocket_probe
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: rocket-probe-001
timestamp: "2026-11-30T05:25:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-ROCKET-PROBE-001"
---

# rocket-probe

## Objectif

Rechercher le dépôt Rocket sur disque (chemins canoniques et hors-strate) et dans `known_repositories.yaml` (SOT), puis documenter l'absence ou intégrer le mapping DAX↔ROCKET dans `DAX_REGISTRE.yaml` (section `correspondance_rocket`).

Actuellement : Rocket non trouvé sur disque, le mapping reste une hypothèse non vérifiée.

## Déclencheur

- `rocket_probe` — recherche et documentation de Rocket
- Mise à jour de DAX_REGISTRE.yaml pour la section `correspondance_rocket`
- Vérification avant tout appel à un mapping DAX↔ROCKET

## Prérequis

- Accès en lecture à `D:\DO\WEB\TOOLS\` et `D:\DO\WEB\`
- `known_repositories.yaml` : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml`
- `DAX_REGISTRE.yaml` : `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml`

## GESTES (séquence atomique)

### GESTE-1 — Sonde topologique (known_repositories.yaml)

Rechercher `full_name = gerivdb/ROCKET` dans `known_repositories.yaml`.
- Si trouvé : lire `local_path`, vérifier l'existence physique
- Si non trouvé : signaler `depot_non_repertorie`

### GESTE-2 — Recherche sur disque

Vérifier les chemins :
- `D:\DO\WEB\TOOLS\L4-TOOLS\ROCKET`
- `D:\DO\WEB\TOOLS\ROCKET`
- Tout dossier nommé `ROCKET` sous `D:\DO\WEB\TOOLS\L*`

### GESTE-3 — Recherche hors-strate (clone illegitime)

Vérifier si un dossier `ROCKET` existe sous `D:\DO\WEB\TOOLS\` sans préfixe `L*` (clone illégitime selon Clone Causal Prevention).

### GESTE-4 — Documentation dans DAX_REGISTRE.yaml

Mettre à jour la section `correspondance_rocket` :
- `statut` : `verifie_sur_disque` ou `non_verifie_sur_disque` ou `depot_non_repertorie`
- `depot_recherche` : liste des chemins vérifiés
- `resultat` : `depot_trouve` ou `depot_non_trouve`
- `conclusion` : mapping confirmé ou hypothèse

## Règles d'or

- "Je ne trouve pas" ne signifie jamais "n'existe pas" (règle causale Clone Causal Prevention)
- Consulter `known_repositories.yaml` avant de conclure à l'absence
- Ne jamais cloner Rocket sans passer par hitl-clone-gate + clone-causal-prevention

## Preuve d'exécution

- Date/heure : 2026-11-30T05:25:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_ROCKET_PROBE_20261130
- Résultat : `depot_non_trouve` sur `D:\DO\WEB\TOOLS\L4-TOOLS\ROCKET` et `D:\DO\WEB\TOOLS\ROCKET`
- Mapping DAX↔ROCKET : hypothèse non vérifiée

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Script probe | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\rocket_probe.py` (à créer) |
| SOT | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml` |
| Registre | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\rocket-probe/SKILL.md` |
