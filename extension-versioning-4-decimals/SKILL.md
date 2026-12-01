---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_EXTENSION_VERSIONING_4_DECIMALS_20261201
status: active
name: extension-versioning-4-decimals
description: "Versionnement lent à 4 décimales (MAJOR.MINOR.PATCH.BUILD) pour les extensions Chromium MV3 de l'écosystème ENV2/ENV3. ADR-043."
location: "D:\DO\WEB\TOOLS\L0-CANON\REPO-STANDARDS\ADR\ADR-043-EXTENSION-VERSIONING-4-DECIMALS.md"
adr_ref: "ADR-043-EXTENSION-VERSIONING-4-DECIMALS"
intent_hash_adr: "0xADR_043_EXTENSION_VERSIONING_4_DECIMALS_20261201"
untracked: false
---

# SKILL — Versionnement à 4 décimales pour extensions Chromium

## Objectif

Formalise le **versionnement à 4 décimales** (`MAJOR.MINOR.PATCH.BUILD`) pour toutes les extensions Chromium MV3 de l'écosystème gerivdb, en complément du SemVer 3 décimales existant (ATOM-021). Le 4ème décimale (BUILD) permet des micro-incrémentations graduelles sans déclencher un changement de version majeure, respectant le principe de versionning lent et progressif.

## Format de version

```
MAJOR.MINOR.PATCH.BUILD
```

| Niveau | Description | Exemple |
|--------|-------------|---------|
| MAJOR | Changement structurel, incompatibilité, nouvelle architecture | `2.0.0.0` |
| MINOR | Nouvelle fonctionnalité, nouvelle cible, nouvelle permission | `1.1.0.0` |
| PATCH | Correction de bug, correction de sécurité, optimisation | `1.0.1.0` |
| BUILD | Micro-modification, typo, sélecteur CSS, timeout, non-régression | `1.0.1.1` |

## Règles de bump

### BUMP PATCH (3ème décimale)

Incrémenter quand :
- Correction d'un bug fonctionnel
- Correction de sécurité
- Optimisation de performance sans changement d'API
- Ajout d'un champ optionnel au `manifest.json`

### BUMP BUILD (4ème décimale)

Incrémenter quand :
- Correction d'un sélecteur CSS/DOM sur une cible spécifique
- Ajustement d'un délai de timeout
- Correction d'une typo dans le `manifest.json`
- Micro-ajustement sans impact fonctionnel
- Non-régression

## Extensions modifiées (11 fichiers)

| Extension | Chemin | Avant | Après |
|-----------|--------|-------|-------|
| CLAW-X | `chrome-ext-clawx/` | `1.0.0` | `1.0.1.1` |
| Profil Manager | `chrome-ext-profile-manager/` | `1.0.0` | `1.0.0.1` |
| Shard Omnivision | `chrome-ext-shard-omnivision/` | `0.1.0` | `0.1.0.1` |
| ENV6 Bridge | `chrome-ext-env6-bridge/` | `0.1.0` | `0.1.0.1` |
| Proxy Synaptique DOM Bridge | `chromium-dom-bridge/` | `1.0.0` | `1.0.1.1` |
| QWX (deploy) | `deploy/extensions/QWX/` | `1.0.2` | `1.0.2.1` |
| GEM-X (deploy) | `deploy/extensions/GEM-X/` | `2.0.0` | `2.0.0.1` |
| KEEP-X Bridge | `chrome-ext-keep-x/` | `0.1.0` | `0.1.0.1` |
| Proxy Synaptique DOM Bridge v2 | `chromium-proxy-v2/` | `1.0.0` | `1.0.1.1` |
| Sidekeep-X | `sidekeep-x/` | `1.0.2` | `1.0.2.1` |
| QWX (racine) | `QWX/` | `2.0.0` | `2.0.0.1` |
| DÉEP-X (racine) | `manifest.json` (racine) | `0.4.0` | `0.4.0.1` |

## Champ manifest.json

Chaque manifest modifié contient :
- `"version": "X.Y.Z.W"` (4 décimales)
- `"_adr": "ADR-043-EXTENSION-VERSIONING-4-DECIMALS"`
- `"_intent_hash": "0xADR_043_EXTENSION_VERSIONING_4_DECIMALS_20261201"`

## IntentHash

**0xSKILL_EXTENSION_VERSIONING_4_DECIMALS_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS (`D:\DO\WEB\TOOLS\L0-CANON\REPO-STANDARDS\ADR\ADR-043-EXTENSION-VERSIONING-4-DECIMALS.md`)
