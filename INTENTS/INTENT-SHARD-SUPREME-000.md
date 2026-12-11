---
type: INTENT
status: proposed
date: "2026-12-01"
intent_hash: 0xSHARD_SUPREME_000_20261201
id: INTENT-SHARD-SUPREME-000
title: "Shard Manager Supérieur du métacluster ENV2 (WAZAA)"
repo: gerivdb/SKILLS
author: gerivdb
created: "2026-12-01"
parent_intent: null
pipeline_pass: SHARD-SUPREME
---

# INTENT-SHARD-SUPREME-000

## Identite

- **ID** : INTENT-SHARD-SUPREME-000
- **Nom** : Shard Manager Supérieur du métacluster ENV2 (WAZAA)
- **Famille** : INFRA-SHARD-MANAGEMENT
- **Strate** : N+3 (orchestration)
- **Statut** : proposed
- **Cree** : 2026-12-01
- **Auteur** : gerivdb
- **Depend de** : ADR-2026-12-01-004-shard-supreme-manager-wazaa
- **Produit** : 4 adaptateurs shard, passerelle WAZAA, tables DAX, citizen vex.yaml
- **Meta-outil** : skill-router, vex-citizen-enroller

## Intent Hash

```yaml
intent_hash: "0xSHARD_SUPREME_000_20261201"
```

## Intention

Créer un Shard Manager Supérieur unique qui gère le cycle de vie des shards (création, fermeture, contexte de transfert, santé) sur tous les playgrounds de conversation (Gemini, DeepSeek, QWEN) et IDE (Cline/VS Code), avec WAZAA comme bus attitré et DAX comme registre unifié.

## Probleme resolu

Les 4 playgrounds (Gemini, DeepSeek, QWEN, Cline/VS Code) disposent chacun de leur propre schéma de données, de leur propre cycle de vie et de leur propre mécanisme de transfert de contexte. Il n'existe aucun registre unifié ni aucun bus commun permettant de déplacer un shard d'un playground vers un autre, ni de visualiser l'état de santé de chaque playground depuis un point unique.

## Modele / Architecture

```yaml
couche: N+3 (orchestration)
bus: WAZAA (topics {strate}/{repo}/{event}, port 8200)
registre: DAX (tables shard_supreme_registry, cross_playground_sync, playground_heartbeat)
adaptateurs:
  - cdp-gemini-shard-adapter (L4-TOOLS/SKILLS)
  - cdp-deepseek-shard-adapter (L4-TOOLS/SKILLS)
  - cdp-qwen-shard-adapter (L4-TOOLS/SKILLS)
  - cdp-cline-shard-adapter (L4-TOOLS/SKILLS)
passerelle: waaza-shard-bus-gateway (L4-TOOLS/SKILLS)
citizen: shard-manager-supreme (L3-CITIZENS/VEX/vex.yaml)
```

## Pipeline d'execution

```
[Adaptateur shard] --(topic shard.{playground})--> [waaza-shard-bus-gateway]
                                                  --> kilo.session.open/close
                                                  --> kilo.context.transfer
                                                  --> [Registre DAX]
```

## Conditions HITL

```yaml
hitl_conditions:
  auto: ["adaptateur_symbole_valide", "topic_wazaa_conforme"]
  suggest: ["validation_selecteurs_DOM_qwen", "validation_selecteurs_DOM_cline"]
  block: ["commit_message_contient_repo_etranger_majuscules"]
```

## KEEL Conformance

```yaml
keel_gates:
  R1: "intent_hash declare : OUI"
  R2: "adr_backing : OUI (ADR-2026-12-01-004)"
  R3: "frontmatter_yaml valide : OUI"
  R4: "aucun nom de repo etranger en majuscules dans message commit : OUI"
```

## Module cible

- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-gemini-shard-adapter\`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-deepseek-shard-adapter\`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-qwen-shard-adapter\`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-cline-shard-adapter\`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\`
- `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` (citizen declare)
- `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\schemas\dax_shard_supreme_tables.sql`
- `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\scripts\init_dax_shard_tables.py`

## Contraintes NEXUS

- Tag [CONFORME_NEXUS]
- Règles KiloCode applicables : explicit-path-compliance, explicit-path-preflight, no-default-path-substitution, dom-empiricism, verbatim-fidelity, git-atomic-commit, hotl-execution-guardrails

## References

- ADR-2026-12-01-004-shard-supreme-manager-wazaa
- ADR-2026-06-07-001-ADR-GOVERNANCE-GATE
- ADR-2026-11-22-003-HOTL-GUARDRAILS-AUTONOMY
- Plan Shard Manager Supérieur (session 2026-12-01)
