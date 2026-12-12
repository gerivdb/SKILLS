---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_EXTENSION_CLEANER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-extension-cleaner/SKILL.md
---

# M4 Skill — CDP Extension Cleaner

## Définition

Nettoie un répertoire d'extension Chrome **avant chargement**. Supprime les dossiers et fichiers réservés/interdits qui empêchent le chargement par Chrome (`__pycache__`, `.git`, `node_modules`, `.vscode`, et tout fichier/dossier commençant par `_`).

**Contraintes fortes** :
- Opération sur le filesystem uniquement (lecture + suppression)
- Une seule passe, timeout 30s
- Pas de calcul par LLM
- Les fichiers supprimés sont déplacés en quarantaine (option `--quarantine-dir`) ou supprimés définitivement

## Prérequis

- Python avec modules `shutil`, `hashlib`, `argparse`, `pathlib`
- Répertoire d'extension à nettoyer

## GESTES (séquence atomique)

### GESTE-1 — Scanner le répertoire
Lister tous les dossiers et fichiers à la racine et récursivement.

### GESTE-2 — Identifier les éléments à supprimer
Détecter : `__pycache__`, `.git`, `node_modules`, `.vscode`, et tout élément commençant par `_`.

### GESTE-3 — Suppression ou quarantaine
Déplacer vers le répertoire de quarantaine (si spécifié) ou supprimer définitivement.

### GESTE-4 — Calcul du hash de nettoyage (côté ENV2)
```
cleanup_hash = sha256(json.dumps(rapport, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-5 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — extension_cleanup_log
| Colonne | Type | Description |
|---------|------|-------------|
| log_id | TEXT | Identifiant du log |
| extension_path | TEXT | Chemin du répertoire nettoyé |
| files_removed | TEXT | Fichiers supprimés (séparés par virgule) |
| dirs_removed | TEXT | Dossiers supprimés (séparés par virgule) |
| quarantine_dir | TEXT | Répertoire de quarantaine (si utilisé) |
| status | TEXT | statut : cleaned / partial / error |
| hash_sha256 | TEXT | Hash SHA-256 du rapport |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `clean_extension.py` | Implémentation de nettoyage (Python) |
| `extension_cleanup_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python clean_extension.py --extension-path "D:\DO\WEB\TOOLS\L4-TOOLS\GEM-X" --output cleanup_log.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-extension-cleaner` doit être déclaré dans `vex.yaml`.
