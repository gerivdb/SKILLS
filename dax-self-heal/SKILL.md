---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_SELF_HEAL_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-self-heal/SKILL.md
path: dax-self-heal
name: dax-self-heal
description: "Auto-reparation du systeme DAX ENV2 : detecte et corrige automatiquement YAML invalide, hooks pre-commit defectueux, citoyens manquants dans vex.yaml et skills manquants dans skills-index.json."
trigger: dax_self_heal
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-self-heal-001
timestamp: "2026-11-30T06:07:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-SELF-HEAL-001"
---

# dax-self-heal

## Objectif

Détecter et corriger automatiquement les défauts du système DAX sur ENV2 :
1. YAML invalide dans `DAX_REGISTRE.yaml` (valeurs plain scalar non protégées)
2. Hooks pre-commit défectueux (ex: comparaison `%an` nom auteur avec motif email qui ne matche jamais)
3. Étapes `plan_action` sans section `resultats_*` correspondante
4. Citizens manquants dans `L3-CITIZENS/VEX/vex.yaml`
5. Skills manquants dans `L4-TOOLS/SKILLS/skills-index.json`

Le système s'auto-répare : il détecte ses propres défauts et les corrige avec `--fix`.

## Déclencheur

`dax_self_heal` — audit et auto-réparation récurrente du système DAX ENV2.

## Prérequis

- Python 3.x avec modules `yaml`, `json`
- Accès en lecture/écriture à `DAX_REGISTRE.yaml`, `.githooks/pre-commit.ps1`, `vex.yaml`, `skills-index.json`
- Dépôts : `GATEWAY-MANAGER`, `L3-CITIZENS/VEX`, `L4-TOOLS/SKILLS`

## Usage

```
python dax-self-heal.py          # audit uniquement
python dax-self-heal.py --fix    # audit + correction automatique
```

## GESTES (séquence atomique)

### GESTE-1 — Audit DAX_REGISTRE.yaml

Vérifier que le YAML est parseable. Si `--fix`, protéger les valeurs plain scalar contenant `:` non protégées.

### GESTE-2 — Audit pre-commit.ps1

Détecter la comparaison de `%an` (nom auteur) avec un motif d'email. Si `--fix`, remplacer par un motif de nom valide.

### GESTE-3 — Audit vex.yaml

Vérifier la présence des citizens attendus (ex: `dax-capture-cdp`, `wazaa-daemon`, `env2-checklist-executor`).

### GESTE-4 — Audit skills-index.json

Vérifier la présence des skills DAX attendus.

## Règles d'or

- `--audit-only` pour ne détecter que, sans modifier
- `--fix` pour corriger automatiquement ce qui est réparable
- Retour code : 0 = sain, 1 = défauts non corrigés, 2 = corrigé(s)
- Tout défaut détecté est journalisé avec horodatage UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:07:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_SELF_HEAL_20261130
- Exemple validé : détection du bug `%an` vs email dans pre-commit.ps1, correction appliquée

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-self-heal/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-self-heal/dax-self-heal.py` |
| Copie opérationnelle | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax-self-heal.py` |
