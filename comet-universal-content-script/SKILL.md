---
type: procedural
name: comet-universal-content-script
version: 0.1.1
status: active
intent_hash: 0xCOMET_UNIVERSAL_CONTENT_SCRIPT_20261126
stratum: L4-TOOLS
source_repo: gerivdb/SKILLS
source_path: skills/comet-universal-content-script/SKILL.md
path: skills/comet-universal-content-script
triggers:
  - "content-script-universel"
  - "injection-dom"
  - "isolated-world"
  - "all-urls"
anti_triggers:
  - "chrome-exe-manuel"
  - "sans-cdp"
  - "profil-vide"
description: "Injecte le content script universel Comet (ISOLATED world, <all_urls>) via CDP sur le Profil 2. Aucune dépendance circulaire avec browser-cdp-controller : ce driver injecte du DOM, l'autre pilote le navigateur. Dépend du driver SOT comet-universal-content-script.yaml."
---

# Skill : comet-universal-content-script

## Objectif

Injecter le content script universel Comet dans l'ISOLATED world sur toutes les URLs (`<all_urls>`), via le Chrome DevTools Protocol (CDP) sur le Profil 2. Ce content script agit comme un agent universel observé par le citizen `comet-cdp-observer`.

## Localisation

`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\comet-universal-content-script/`

## Fichiers du skill

- `SKILL.md` — ce document (frontmatter canonique)
- `scripts/` — scripts d'injection du content script via CDP

## Pré-requis

- Chromium lancé en Profil 2 sur le port CDP 9222 (skill `launch-chromium-profile2`)
- Le driver SOT `comet-universal-content-script.yaml` présent dans `WEBX/SOT/drivers/`
- Le profile-template `comet-sovereign.yaml` présent dans `WEBX/SOT/profile-templates/`

## Configuration du content script

| Paramètre | Valeur |
|-----------|--------|
| World | ISOLATED |
| Match patterns | `<all_urls>` |
| Injection point | document_start |
| Run at | document_start |
| CDP port | 9222 |
| Profil | Profile 2 |

## Règles d'or

- **Interdiction formelle de lancer `chrome.exe` manuellement** — utiliser `launch-chromium-profile2` ou `webx session start`
- **Aucune dépendance circulaire** avec `browser-cdp-controller` : ce skill injecte du DOM, l'autre pilote le navigateur
- **Content script injecté via CDP uniquement** — pas d'extension intermédiaire requise
- **Preuve fraîche WAL 0x243** — chaque action tracée (hash SHA-256, UTC, exit code)

## Codes de sortie

| Code | Signification |
|------|---------------|
| 0 | Content script universel injecté avec succès dans l'ISOLATED world |
| 1 | Erreur : CDP non disponible, injection refusée, ou onglet introuvable |

## Exemple d'usage

```powershell
# Vérifier que le CDP répond avant toute opération
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 2

# Injecter le content script universel
python scripts/inject_universal_content_script.py --cdp-port 9222 --world ISOLATED --match "<all_urls>"
```

## Référence ADR

- **ADR** : ADR-ENV2-010 (cadre M3 Tree/Branch pour content script universel)
- **IntentHash** : 0xCOMET_UNIVERSAL_CONTENT_SCRIPT_20261126
- **WAL** : WAL-0x243
- **SOT Driver** : `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX\SOT\drivers\comet-universal-content-script.yaml`
