---
name: stratum-index-engine
description: >
  Indexe par strate L* tous les REPO.yaml et .repo-identity.yaml de l'ecosystème
  gerivdb. Produit un stratum-index.json consolide permettant de router les
  corrections strate/stratum/version sans recherche glob vaste.
version: "1.0.0"
status: active
intent_hash: 0xSTRATUM_INDEX_ENGINE_20261212
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/stratum-index-engine/SKILL.md
triggers:
  - "index strates"
  - "stratum index"
  - "audit strate stratum version"
  - "repertoire par strate"
tools:
  - read
  - write
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - stratum-index-engine

> **Verdict** : **SKILL D'EXECUTION** - Indexation par strate des identites de depot.

---

## Objectif

Parcourir `D:\DO\WEB\TOOLS\L{0-6}\*`, lire chaque `REPO.yaml` et `.repo-identity.yaml`,
et produire un `stratum-index.json` consolide par strate. Cet index permet de
router les corrections `strate → stratum → version` sans effectuer de recherche
glob vaste sur l'arborescence entière.

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `search_root` | Path | Racine de recherche (defaut: `D:\DO\WEB\TOOLS`) |
| `strates` | list[str] | Strates a scanner (defaut: L0-CANON..L6-WORK) |
| `output_path` | Path | Chemin du fichier index genere |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `stratum-index.json` | file | Index consolide par strate |
| `index` | dict | Index en memoire |

---

## Format de stratum-index.json

```json
{
  "generated_at_utc": "2026-12-12T21:00:00Z",
  "search_root": "D:/DO/WEB/TOOLS",
  "strates": {
    "L0-CANON": [
      {
        "repo": "gerivdb/NEXUS",
        "path": "D:/DO/WEB/TOOLS/L0-CANON/NEXUS",
        "file": "REPO.yaml",
        "strate": "L0-CANON",
        "stratum": "L0-CANON",
        "version": "1.0.0",
        "order_ok": true,
        "schema": "repo_identity_v1"
      }
    ],
    "L4-TOOLS": [ ... ]
  },
  "summary": {
    "total_repos": 142,
    "total_files_indexed": 156,
    "missing_strate": 8,
    "missing_stratum": 6,
    "missing_version": 6,
    "order_ko": 4
  }
}
```

---

## Regles

1. Scanner uniquement les dossiers `L{0-6}\*` sous `search_root`.
2. Pour chaque depot, lire `REPO.yaml` puis `.repo-identity.yaml` s'ils existent.
3. Extraire les champs `strate`, `stratum`, `version` s'ils sont presents.
4. Verifier l'ordre canonique `strate -> stratum -> version` dans le fichier source.
5. Marquer `order_ok: true` si l'ordre est respecte, `false` sinon.
6. Ne jamais modifier les fichiers source lors de l'indexation (lecture seule).
7. Ecrire l'index en JSON UTF-8 avec `generated_at_utc`.

---

## Exemple d'usage

```python
from pathlib import Path
from stratum_index_engine import StratumIndexEngine

engine = StratumIndexEngine(
    search_root=Path("D:/DO/WEB/TOOLS"),
    output_path=Path("D:/DO/WEB/TOOLS/L0-CANON/GOVERNANCE-HUB/sot/stratum-index.json"),
)
index = engine.build()
engine.save(index)
print(index["summary"])
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_scan_strates` | Scan L0..L6 | Index par strate cree |
| `test_extract_keys` | Extraction strate/stratum/version | Keys presentes si existantes |
| `test_order_ok` | Verification ordre canonique | order_ok juste |
| `test_save_index` | Sauvegarde JSON | Fichier cree et lisible |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-1001   stratum-index.json existe et est valide JSON                       |
| P-1002   Chaque strate L* possede une entree (meme vide)                    |
| P-1003   total_repos == somme des entites par strate                        |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | stratum-index.json genere sans erreur |
| [OK] | P-1001, P-1002, P-1003 passent |
| [OK] | Aucun fichier source modifie |

---

## Rollback

Supprimer `stratum-index.json`. L'index est regenerable a la demande.

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml`
- `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`
- `C:\Users\GG\.kilocode\rules\slm-fragmented-approach.md`
