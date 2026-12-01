---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_EXTENSION_VERSION_BUMP_4_DECIMALS_20261201
status: active
name: extension-version-bump-4-decimals
description: "Automatise le bump de version 4 décimales (MAJOR.MINOR.PATCH.BUILD) pour extensions Chromium MV3 selon ADR-043. Gère manifest.json, _adr, _intent_hash, validation pré-commit, et commit atomique."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\extension-version-bump-4-decimals\scripts\bump_version.py"
adr_ref: "ADR-043-EXTENSION-VERSIONING-4-DECIMALS"
intent_hash_adr: "0xADR_043_EXTENSION_VERSIONING_4_DECIMALS_20261201"
targets: ["chrome-ext-clawx", "sidekeep-x", "chrome-ext-profile-manager", "chrome-ext-shard-omnivision", "chrome-ext-env6-bridge", "chromium-dom-bridge", "chromium-proxy-v2", "chrome-ext-keep-x", "deploy/extensions/QWX", "deploy/extensions/GEM-X", "QWX", "DEEP-X"]
untracked: false
---

# SKILL — Extension Version Bump 4 Décimales (ADR-043)

## Objectif

Industrialise le versionnement lent à 4 décimales pour toutes les extensions Chromium MV3 de l'écosystème gerivdb. Automatise : lecture version actuelle, calcul nouvelle version, mise à jour manifest.json, validation, commit atomique.

## Règles de bump (ADR-043)

| Niveau | Déclencheur | Exemple |
|--------|-------------|---------|
| **MAJOR** | Changement structurel, incompatibilité, nouvelle architecture | `2.0.0.0` |
| **MINOR** | Nouvelle fonctionnalité, nouvelle cible, nouvelle permission | `1.1.0.0` |
| **PATCH** | Correction bug, sécurité, optimisation, champ optionnel manifest | `1.0.1.0` |
| **BUILD** | Sélecteur CSS/DOM, timeout, typo, micro-ajustement, non-régression | `1.0.1.1` |

## Utilisation

```bash
# Bump BUILD (défaut - micro-modification)
python scripts/bump_version.py --extension chrome-ext-clawx --level build

# Bump PATCH (correction bug)
python scripts/bump_version.py --extension sidekeep-x --level patch

# Bump MINOR (nouvelle cible/permission)
python scripts/bump_version.py --extension chrome-ext-clawx --level minor --reason "Add Keep support"

# Bump MAJOR (breaking change)
python scripts/bump_version.py --extension chromium-dom-bridge --level major --reason "MV3 rewrite"

# Dry-run (simulation)
python scripts/bump_version.py --extension chrome-ext-clawx --level build --dry-run
```

## Workflow automatisé

1. **Lecture** : `manifest.json` → version actuelle + `_adr` + `_intent_hash`
2. **Calcul** : Nouvelle version selon niveau + règles ADR-043
3. **Validation** : 
   - Version valide (4 décimales)
   - `_adr` = "ADR-043-EXTENSION-VERSIONING-4-DECIMALS"
   - `_intent_hash` = "0xADR_043_EXTENSION_VERSIONING_4_DECIMALS_20261201"
   - `host_permissions` cohérentes avec content_scripts
4. **Écriture** : `manifest.json` mis à jour (préserve ordre clés, formatage)
5. **Commit atomique** : `git add manifest.json && git commit -m "chore(ext): bump <ext> to vX.Y.Z.W (ADR-043)"`
6. **Preuve** : Hash SHA-256 du manifest + timestamp UTC

## Extensions supportées (11)

| Extension | Chemin relatif | Strate |
|-----------|----------------|--------|
| CLAW-X | `chrome-ext-clawx/` | ENV3 |
| Sidekeep-X | `sidekeep-x/` | ENV3 |
| Profil Manager | `chrome-ext-profile-manager/` | ENV3 |
| Shard Omnivision | `chrome-ext-shard-omnivision/` | ENV3 |
| ENV6 Bridge | `chrome-ext-env6-bridge/` | ENV3 |
| DOM Bridge | `chromium-dom-bridge/` | ENV3 |
| Proxy v2 | `chromium-proxy-v2/` | ENV3 |
| KEEP-X Bridge | `chrome-ext-keep-x/` | ENV3 |
| QWX (deploy) | `deploy/extensions/QWX/` | ENV3 |
| GEM-X (deploy) | `deploy/extensions/GEM-X/` | ENV3 |
| QWX (racine) | `QWX/` | ENV3 |
| DEEP-X (racine) | `manifest.json` | ENV3 |

## Script principal

```python
# scripts/bump_version.py
# - parse_version(version_str) → (major, minor, patch, build)
# - compute_new_version(current, level) → new_version
# - update_manifest(ext_path, new_version) → manifest_dict
# - validate_manifest(manifest) → bool
# - commit_version(ext_path, new_version, reason) → commit_sha
# - sha256_file(path) → hash
```

## Garde-fous

- **Atomicité** : Un seul manifest par commit
- **Traçabilité** : Message commit inclut niveau, raison, ADR, IntentHash
- **Validation** : Rejet si version invalide ou champs ADR manquants
- **BDCP** : Pas d'appel réseau, git local uniquement
- **Explicit Path** : Chemins absolus via config `extensions.yaml`

## Configuration

`extensions.yaml` (dans skill dir) :
```yaml
extensions:
  chrome-ext-clawx:
    path: "D:/DO/WEB/TOOLS/L0-CANON/ENV3-repo/chrome-ext-clawx"
    repo: "ENV3-repo"
    strate: "ENV3"
  sidekeep-x:
    path: "D:/DO/WEB/TOOLS/L0-CANON/ENV3-repo/sidekeep-x"
    repo: "ENV3-repo"
    strate: "ENV3"
  # ... autres extensions
```

## IntentHash

**0xSKILL_EXTENSION_VERSION_BUMP_4_DECIMALS_20261201**

## ADR de référence

- **ADR-043-EXTENSION-VERSIONING-4-DECIMALS** (REPO-STANDARDS/ADR)
- **ATOM-021** : SemVer 3 décimales (base)