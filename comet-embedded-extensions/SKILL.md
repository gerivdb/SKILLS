---
type: SKILL
name: comet-embedded-extensions
version: 1.0.0
status: active
intent_hash: 0xCOMET_EMBEDDED_EXTENSIONS_20261126
stratum: L4-TOOLS
source_repo: gerivdb/SKILLS
source_path: skills/comet-embedded-extensions/SKILL.md
path: skills/comet-embedded-extensions
triggers:
  - "extensions-embarquees"
  - "gestion-extensions-comet"
  - "cdp-extensions"
  - "cycle-vie-extensions"
anti_triggers:
  - "chrome-exe-manuel"
  - "profil-vide"
  - "sans-cdp"
description: "Gère le cycle de vie des extensions embarquées Comet via CDP sur le Profil 2 (IDs fixes, versions, update_url). Déclare le pattern d'extensions embarquées. Ne lance jamais chrome.exe manuellement. Dépend du driver SOT comet-embedded-extensions.yaml."
---

# Skill : comet-embedded-extensions

## Objectif

Gérer le cycle de vie des extensions embarquées Comet (env6-bridge, keep-x, profile-manager, shard-omnivision) via le Chrome DevTools Protocol (CDP) sur le Profil 2. Ce skill déclare le pattern d'extensions embarquées avec IDs fixes, versions et update_url centralisé.

## Localisation

`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\comet-embedded-extensions/`

## Fichiers du skill

- `SKILL.md` — ce document (frontmatter canonique)
- `scripts/` — scripts d'installation et de gestion des extensions via CDP
- `references/` — documents de référence (SOT driver, manifest des extensions)

## Pré-requis

- Chromium lancé en Profil 2 sur le port CDP 9222 (skill `launch-chromium-profile2`)
- Le driver SOT `comet-embedded-extensions.yaml` présent dans `WEBX/SOT/drivers/`
- Le profile-template `comet-sovereign.yaml` présent dans `WEBX/SOT/profile-templates/`
- Python 3 avec `cdp-use` ou `playwright` installé

## Extensions déclarées

| ID | Version | Chemin | Auto-install | Persistant |
|----|---------|--------|--------------|------------|
| comet-env6-bridge | 1.0.0 | chrome-ext-env6-bridge | true | true |
| comet-keep-x | 1.0.0 | chrome-ext-keep-x | true | true |
| comet-profile-manager | 1.0.0 | chrome-ext-profile-manager | true | true |
| comet-shard-omnivision | 1.0.0 | chrome-ext-shard-omnivision | true | true |

## Règles d'or

- **Interdiction formelle de lancer `chrome.exe` manuellement** — utiliser `launch-chromium-profile2` ou `webx session start`
- **Toutes les extensions sont injectées via CDP** sur le Profil 2, jamais d'installation manuelle
- **Aucune dépendance circulaire** avec `browser-cdp-controller` : ce skill gère les extensions, l'autre pilote le navigateur
- **Preuve fraîche WAL 0x243** — chaque action tracée (hash SHA-256, UTC, exit code)

## Codes de sortie

| Code | Signification |
|------|---------------|
| 0 | Extensions embarquées installées et actives sur le Profil 2 |
| 1 | Erreur : CDP non disponible, extension introuvable, ou échec d'installation |

## Exemple d'usage

```powershell
# Vérifier que le CDP répond avant toute opération
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 2

# Lancer la gestion des extensions embarquées
python scripts/install_embeded_extensions.py --profile "Profile 2" --cdp-port 9222
```

## Référence ADR

- **ADR** : ADR-ENV2-010 (cadre M3 Tree/Branch pour extensions)
- **IntentHash** : 0xCOMET_EMBEDDED_EXTENSIONS_20261126
- **WAL** : WAL-0x243
- **SOT Driver** : `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX\SOT\drivers\comet-embedded-extensions.yaml`
