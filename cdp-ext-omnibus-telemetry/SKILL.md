---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_EXT_OMNIBUS_TELEMETRY_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-omnibus-telemetry/SKILL.md
---

# M4 Skill — CDP Ext Omnibus Telemetry (Audit unifié extensions Chromium)

## Définition

Audit unifié en **une seule passe CDP** de toutes les extensions Chromium actives sur le port `9222` (Profil 2, lecture seule) :

- `chrome-ext-clawx` (CLAW-X)
- `chrome-ext-env6-bridge` (ENV6)
- `chrome-ext-keep-x` (KEEP-X)
- `chrome-ext-profile-manager`
- `chrome-ext-shard-omnivision`
- `gemini-synaptic-bridge` / GEM-X
- DEEP-X
- QWX
- Sidekeep-X

Pour chaque extension : version disque vs live, erreurs console, statut du service worker, `storage.local` / IndexedDB, pont SynapticBridge.

**Contraintes fortes** :
- Lecture seule via CDP (`Target.getTargets`, `Runtime.evaluate` en lecture)
- Une seule passe, pas de boucle infinie, timeout 30s
- Pas de fetch direct vers l'extérieur (BDCP, relais 127.0.0.1:8810 uniquement)
- Hash SHA-256 côté **ENV2 (Python)**, jamais par le LLM
- Respect de `cdp-conversation-isolation` (pas d'injection de message)

## Prérequis

- Chromium Profil 2, port CDP 9222 actif sur 127.0.0.1
- Extensions chargées en mode développement (`--load-extension`)
- Python avec modules `json`, `hashlib`, `argparse`, `urllib.request`, `websocket`

## GESTES (séquence atomique)

### GESTE-1 — Préflight CDP
```
GET http://127.0.0.1:9222/json/version
→ Vérifier Chromium (pas headless)
```

### GESTE-2 — Cibles CDP (une passe)
```
GET http://127.0.0.1:9222/json/list
→ Filtrer: url commence par "chrome-extension://"
→ Pour chaque cible : target_id, type, url, title
```

### GESTE-3 — Inspection par extension (lecture seule)
Pour chaque cible d'extension :
- Vérifier `chrome.runtime.getManifest().version` (version live)
- Lire `chrome.storage.local` (clés principales)
- Détecter erreurs console (Runtime.exceptionThrown si activé)
- Vérifier présence de `window.SynapticBridge` (contrat M3)

### GESTE-4 — Normalisation telemetry
| Champ | Description |
|-------|-------------|
| extension_id | ID de l'extension |
| target_id | ID de la cible CDP |
| type | service_worker / popup / sidepanel / content_script |
| url | URL de l'extension |
| version_live | Version déclarée dans le manifest live |
| version_disk | Version du manifest sur disque (si disponible) |
| status | actif / inactif / erreur |
| synaptic_bridge | true si `window.SynapticBridge` présent |
| storage_keys | Clés de stockage locales détectées |
| manifest_valid | 1 si le manifeste est valide (pas de clés non standards) |
| hash_sha256 | Hash de l'enregistrement |

### GESTE-5 — Hash SHA-256 (côté ENV2)
```
telemetry_hash = sha256(json.dumps(telemetry, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-6 — Export tables (YAML/JSON)

## Tables produites

### Table 1 — ext_omnibus_telemetry
| Colonne | Type | Description |
|---------|------|-------------|
| telemetry_id | TEXT | Identifiant de la télémétrie |
| extension_id | TEXT | ID de l'extension Chrome |
| target_id | TEXT | ID de la cible CDP |
| type | TEXT | Type de cible |
| url | TEXT | URL de l'extension |
| version_live | TEXT | Version live du manifest |
| version_disk | TEXT | Version disque du manifest |
| status | TEXT | actif / inactif / erreur |
| synaptic_bridge | INTEGER | 1 si SynapticBridge présent, 0 sinon |
| storage_keys | TEXT | Clés de stockage (séparées par virgule) |
| hash_sha256 | TEXT | Hash de l'enregistrement |
| utc_extraction | TEXT | Horodatage UTC |

### Table 2 — ext_omnibus_summary
| Colonne | Type | Description |
|---------|------|-------------|
| summary_id | TEXT | Identifiant du résumé |
| total_extensions | INTEGER | Nombre d'extensions détectées |
| active_extensions | INTEGER | Nombre d'extensions actives |
| error_extensions | INTEGER | Nombre d'extensions en erreur |
| bridge_missing_count | INTEGER | Nombre sans SynapticBridge |
| manifest_valid_count | INTEGER | Nombre avec manifeste valide |
| telemetry_hash | TEXT | Hash SHA-256 de l'ensemble |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `extract_ext_telemetry.py` | Implémentation audit extensions (Python) |
| `ext_omnibus_tables.yaml` | Schéma des tables |

## Règles de sécurité (non négociables)

| Règle | Application |
|-------|-------------|
| Lecture seule via CDP | Pas d'injection, pas de modification DOM |
| Une seule passe | Timeout 30s, pas de boucle infinie |
| Pas de calcul par LLM | Hash SHA-256 par Python, jamais par Gemini |
| Pas de fetch externe | Relais 127.0.0.1:8810 uniquement |
| Validation des manifestes | Détection des clés non standards via cdp-manifest-validator |
| Champ manifest_valid | Indicateur de conformité du manifeste dans la télémétrie |

## Exemple d'utilisation

```powershell
python extract_ext_telemetry.py --output ext_telemetry.yaml --timeout 30
```

## Lien avec citoyens VEX

Le citizen `cdp-ext-omnibus-telemetry` doit être déclaré dans `vex.yaml`.
