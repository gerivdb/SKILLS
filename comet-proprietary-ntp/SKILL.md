---
type: SKILL
name: comet-proprietary-ntp
version: 1.0.0
status: active
intent_hash: 0xCOMET_PROPRIETARY_NTP_20261126
stratum: L4-TOOLS
source_repo: gerivdb/SKILLS
source_path: skills/comet-proprietary-ntp/SKILL.md
path: skills/comet-proprietary-ntp
triggers:
  - "ntp-proprietaire"
  - "new-tab-page"
  - "spa-ntp"
  - "page-accueil-souveraine"
anti_triggers:
  - "chrome-exe-manuel"
  - "sans-cdp"
  - "profil-vide"
description: "Gère la New Tab Page propriétaire souverain ENV3 (spa/ntp.html) servie via CDP sur le Profil 2. NTP propriétaire remplace l'onglet nouveau par défaut. Dépend du profile-template comet-sovereign.yaml."
---

# Skill : comet-proprietary-ntp

## Objectif

Gérer la New Tab Page (NTP) propriétaire souverain ENV3, servie via CDP sur le Profil 2. La NTP remplace l'onglet nouveau par défaut de Chromium par une page souveraine avec thème gerivdb, liens rapides vers les outils de l'écosystème, et intégration CDP.

## Localisation

`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\comet-proprietary-ntp/`

## Fichiers du skill

- `SKILL.md` — ce document (frontmatter canonique)
- `spa/` — application monopage de la New Tab Page (HTML, CSS, JS vanilla)
- `scripts/` — scripts d'activation de la NTP via CDP

## Structure de la NTP

| Fichier | Rôle |
|---------|------|
| `spa/ntp.html` | Page principale de la New Tab Page |
| `spa/ntp.css` | Styles du thème souverain (tokens gerivdb) |
| `spa/ntp.js` | Logique d'interaction et intégration CDP |
| `spa/manifest.json` | Métadonnées de la NTP |

## Tokens de design utilisés

| Token | Valeur | Usage |
|-------|--------|-------|
| Primary | #0F172A (Slate 900) | Fond principal, en-tête |
| Accent | #3B82F6 (Blue 500) | Boutons primaires, liens |
| Background | #F8FAFC (Slate 50) | Fond de la page |
| Text | #1E293B (Slate 800) | Texte principal |

## Règles d'or

- **Interdiction formelle de lancer `chrome.exe` manuellement** — utiliser `launch-chromium-profile2` ou `webx session start`
- **La NTP est servie via CDP** sur le Profil 2, jamais comme extension Chrome Web Store
- **Design system gerivdb respecté** — tokens de couleur, typographie système, espacement base 8px
- **Preuve fraîche WAL 0x243** — chaque action tracée (hash SHA-256, UTC, exit code)

## Codes de sortie

| Code | Signification |
|------|---------------|
| 0 | NTP propriétaire activée sur le Profil 2, onglet nouveau redirigé |
| 1 | Erreur : CDP non disponible, fichier NTP introuvable, ou activation échouée |

## Exemple d'usage

```powershell
# Vérifier que le CDP répond avant toute opération
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 2

# Activer la NTP propriétaire
python scripts/activate_ntp.py --cdp-port 9222 --ntp-path spa/ntp.html
```

## Référence ADR

- **ADR** : ADR-ENV2-010 (cadre M3 Tree/Branch pour NTP propriétaire)
- **IntentHash** : 0xCOMET_PROPRIETARY_NTP_20261126
- **WAL** : WAL-0x243
- **Profile Template** : `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX\SOT\profile-templates\comet-sovereign.yaml`
