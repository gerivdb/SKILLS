---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_MANIFEST_VALIDATOR_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-manifest-validator/SKILL.md
---

# M4 Skill — CDP Manifest Validator

## Définition

Valide un manifeste Chrome MV3 **avant chargement** dans le navigateur. Détecte les clés non standards (ex: `_adr`, `_intent_hash`), les dossiers réservés/interdits (ex: `__pycache__`, `.git`, `node_modules`), et les permissions manquantes.

Ce skill empêche le chargement d'extension invalide qui provoquerait une erreur Chrome (`Unrecognized manifest key ...`).

**Contraintes fortes** :
- Lecture seule du fichier `manifest.json` et du répertoire d'extension
- Pas d'exécution de code dans l'extension
- Une seule passe, timeout 30s
- Hash SHA-256 calculé côté ENV2 (Python), jamais par le LLM

## Prérequis

- Python avec modules `json`, `hashlib`, `argparse`, `pathlib`
- Répertoire d'extension contenant un `manifest.json`

## GESTES (séquence atomique)

### GESTE-1 — Lire le manifest.json
Lire et parser le fichier JSON.

### GESTE-2 — Valider les clés du manifest
Vérifier que chaque clé est dans la liste blanche MV3 autorisée. Détecter les clés commençant par `_` (réservées au système Chrome).

### GESTE-3 — Scanner le répertoire
Détecter les dossiers et fichiers réservés : `__pycache__`, `.git`, `node_modules`, `.vscode`, et tout fichier/dossier commençant par `_`.

### GESTE-4 — Vérifier les permissions obligatoires
Vérifier la présence de `manifest_version`, `name`, `version`.

### GESTE-5 — Calcul du hash de conformité (côté ENV2)
```
conformity_hash = sha256(json.dumps(rapport, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-6 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — manifest_validation_report
| Colonne | Type | Description |
|---------|------|-------------|
| report_id | TEXT | Identifiant du rapport |
| extension_path | TEXT | Chemin du répertoire d'extension |
| manifest_valid | INTEGER | 1 si valide, 0 si invalide |
| invalid_keys | TEXT | Clés non standards détectées (séparées par virgule) |
| reserved_dirs | TEXT | Dossiers réservés détectés (séparés par virgule) |
| missing_required | TEXT | Clés obligatoires manquantes (séparées par virgule) |
| error_count | INTEGER | Nombre d'erreurs détectées |
| hash_sha256 | TEXT | Hash SHA-256 du rapport |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `validate_manifest.py` | Implémentation de validation (Python) |
| `manifest_validation_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python validate_manifest.py --extension-path "D:\DO\WEB\TOOLS\L4-TOOLS\GEM-X" --output validation_report.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-manifest-validator` doit être déclaré dans `vex.yaml`.
