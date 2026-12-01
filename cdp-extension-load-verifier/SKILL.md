---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_EXTENSION_LOAD_VERIFIER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-extension-load-verifier/SKILL.md
---

# M4 Skill — CDP Extension Load Verifier

## Définition

Vérifie qu'une liste d'extensions est réellement chargée et active dans le navigateur CDP. Vérifie :
- Présence des service workers d'extension via Target.getTargets
- Correspondance version disque vs version live (chrome.runtime.getManifest().version)
- Statut de chaque extension (actif / inactif / erreur)

**Contraintes fortes** :
- Lecture seule via CDP, une seule passe, timeout 30s
- Pas de calcul par LLM

## Prérequis

- Chromium Profil 2, port CDP 9222 actif
- Extensions chargées (via --load-extension)

## GESTES (séquence atomique)

### GESTE-1 — Lister les cibles CDP
Target.getTargets pour trouver les service workers d'extension.

### GESTE-2 — Vérifier chaque extension attendue
Pour chaque extension de la liste attendue, vérifier qu'un service worker correspondant existe.

### GESTE-3 — Vérifier version disque vs live
Pour chaque extension active, lire chrome.runtime.getManifest().version et comparer avec le manifest sur disque.

### GESTE-4 — Calcul du hash de vérification (côté ENV2)
```
verification_hash = sha256(json.dumps(rapport, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-5 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — extension_load_verification
| Colonne | Type | Description |
|---------|------|-------------|
| verification_id | TEXT | Identifiant de la vérification |
| extension_id | TEXT | ID de l'extension |
| version_disque | TEXT | Version du manifest sur disque |
| version_live | TEXT | Version live lue via CDP |
| statut | TEXT | Statut : charge / non_charge / erreur |
| hash_sha256 | TEXT | Hash SHA-256 du rapport |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `verify_extension_load.py` | Implémentation de vérification (Python) |
| `extension_load_verification_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python verify_extension_load.py --extensions "GEM-X,DEEP-X,Sidekeep-X,CLAW-X" --output verification.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-extension-load-verifier` doit être déclaré dans `vex.yaml`.
