---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_VEX_CITIZEN_REGISTRAR_20261201
status: active
name: vex-citizen-registrar
description: "Registre automatisé des citizens VEX. Déclare, valide, met à jour, supprime les citizens dans vex.yaml. Intègre env2_core.verify_intent_hash() et health checks CDP/HTTP. Génère daemons standardisés (nssm/schtasks)."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\vex-citizen-registrar\scripts\citizen_registrar.py"
vex_yaml: "D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml"
untracked: false
---

# SKILL — VEX Citizen Registrar

## Objectif

Industrialise la déclaration et la gestion des **citizens VEX** dans `vex.yaml` (L3-CITIZENS/VEX). Automatise : création, validation IntentHash, health checks, génération daemons (nssm/schtasks), intégrité DAX.

## Citizen Types

| Type | Description | Exemples |
|------|-------------|----------|
| `daemon_python` | Daemon Python long-running | `keep-x-core`, `cdp-gateway-kilo` |
| `extension` | Extension Chromium MV3 | `sidekeep-x`, `clawer-x-keep` |
| `bridge` | Bridge inter-extension | `clawer-x-sidekeep-bridge` |
| `orchestrator` | Orchestrateur multi-repo | `ctulu-orchestrator` |
| `scanner` | Scanner/auditeur | `stub-eradicator`, `phantom-hunter` |

## Déclaration citizen standardisée

```yaml
- name: keep-x-core
  repo: gerivdb/KEEP-X
  path: D:/DO/WEB/TOOLS/L2-PLATFORM/KEEP-X/src
  enabled: true
  daemons:
    - id: keep-x-core-daemon
      command: python keep-x-core.py
      working_dir: D:/DO/WEB/TOOLS/L2-PLATFORM/KEEP-X/src
      auto_restart: true
      restart_delay: 10
      health_check: python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8822/health', timeout=3); print('OK')"
      lock_file: .kilo/locks/keep_x_core.lock
      log_file: logs/keep_x_core.log
      window:
        visible: false
        hitl_required: false
      deployment:
        windows:
          method: nssm
          service_name: keep-x-core
          auto_start: true
  semantic_clusters:
    - causal-notes
    - storage
    - intent_hash: 0xKEEP_X_CORE_20261128
```

## CLI

```bash
# Déclarer nouveau citizen
python scripts/citizen_registrar.py declare \
  --name sidekeep-x \
  --type extension \
  --repo gerivdb/KEEP-X \
  --path "D:/DO/WEB/TOOLS/L0-CANON/ENV3-repo/sidekeep-x" \
  --intent-hash 0xSIDEKEEP_X_EXTENSION_20261128 \
  --clusters extension,frontend,collector,keep,env3

# Déclarer daemon Python
python scripts/citizen_registrar.py declare \
  --name keep-x-core \
  --type daemon_python \
  --repo gerivdb/KEEP-X \
  --path "D:/DO/WEB/TOOLS/L2-PLATFORM/KEEP-X/src" \
  --command "python keep-x-core.py" \
  --port 8822 \
  --health-check "http://127.0.0.1:8822/health" \
  --intent-hash 0xKEEP_X_CORE_20261128 \
  --clusters causal-notes,storage

# Valider tous les citizens (IntentHash + health)
python scripts/citizen_registrar.py validate --all

# Lister citizens
python scripts/citizen_registrar.py list

# Supprimer citizen
python scripts/citizen_registrar.py remove --name old-citizen

# Générer daemon config (nssm/schtasks)
python scripts/citizen_registrar.py gen-daemon --name keep-x-core
```

## Validation automatique

### 1. IntentHash DAX
```python
# Via env2_core (si disponible)
if env2_core.verify_intent_hash(intent_hash):
    print("✅ IntentHash registered in DAX")
else:
    print("❌ IntentHash missing from DAX")
```

### 2. Health Check
- **HTTP** : `GET /health` (port custom)
- **CDP** : `GET http://127.0.0.1:9222/json/version`
- **Process** : `python -c "import ..."` (import test)

### 3. Lock File
Vérification `.kilo/locks/<citizen>.lock` cohérent avec processus vivant.

### 4. Semantic Clusters
Validation que clusters existent dans registre connu.

## Génération Daemon Windows

### NSSM (services)
```cmd
nssm install keep-x-core "python.exe" "keep-x-core.py"
nssm set keep-x-core AppDirectory "D:\DO\WEB\TOOLS\L2-PLATFORM\KEEP-X\src"
nssm set keep-x-core AppStdout "logs\keep_x_core.log"
nssm set keep-x-core AppStderr "logs\keep_x_core.err"
nssm set keep-x-core AppExit Default Restart
nssm start keep-x-core
```

### Schtasks (tâches planifiées)
```cmd
schtasks /create /tn "sidekeep-x-extension" /tr "chrome-extension://.../background.js" /sc onstart /ru SYSTEM
```

## IntentHash

**0xSKILL_VEX_CITIZEN_REGISTRAR_20261201**

## ADR de référence

- **ADR-2026-12-01-002-SIDEKEEP-X-CITIZEN** (pattern citizen extension)
- **ADR-2026-12-01-001-KEEP-CLAWX-HARMONIZATION** (architecture globale)
- **VEX Citizens Registry** (L3-CITIZENS/VEX/vex.yaml)