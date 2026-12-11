---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_PAGE_LOAD_DIAGNOSTIC_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-page-load-diagnostic/SKILL.md
---

# M4 Skill — CDP Page Load Diagnostic

## Définition

Diagnostique pourquoi une page CDP ne se charge pas (URL vide, 0 nœuds DOM, readyState non complet). Vérifie :
- document.readyState
- iframes et frames
- Erreurs console (Runtime.exceptionThrown)
- Requêtes réseau échouées (Network.loadingFailed)

**Contraintes fortes** :
- Lecture seule, une seule passe, timeout 30s
- Pas de calcul par LLM

## Prérequis

- Chromium Profil 2, port CDP 9222 actif
- Onglet cible ouvert

## GESTES (séquence atomique)

### GESTE-1 — Vérifier readyState
Lire `document.readyState`.

### GESTE-2 — Lister les iframes/frames
Page.getFrameTree pour lister toutes les frames.

### GESTE-3 — Vérifier erreurs console
Activer Runtime.exceptionThrown et lire les erreurs.

### GESTE-4 — Vérifier requêtes réseau échouées
Activer Network et lire les loadingFailed.

### GESTE-5 — Calcul du hash de diagnostic (côté ENV2)
```
diagnostic_hash = sha256(json.dumps(rapport, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-6 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — page_load_diagnostic
| Colonne | Type | Description |
|---------|------|-------------|
| diagnostic_id | TEXT | Identifiant du diagnostic |
| url | TEXT | URL de la page |
| ready_state | TEXT | readyState (loading / interactive / complete) |
| console_errors | TEXT | Erreurs console (séparées par ;) |
| failed_requests | TEXT | Requêtes échouées (séparées par ;) |
| iframes | TEXT | Nombre d'iframes détectées |
| statut | TEXT | Statut : ok / partial / failed |
| hash_sha256 | TEXT | Hash SHA-256 du rapport |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `diagnose_page_load.py` | Implémentation de diagnostic (Python) |
| `page_load_diagnostic_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python diagnose_page_load.py --output diagnostic.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-page-load-diagnostic` doit être déclaré dans `vex.yaml`.
