---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_BROWSER_RELOADER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-browser-reloader/SKILL.md
---

# M4 Skill — CDP Browser Reloader

## Définition

Relance Chromium Profil 2 avec `--load-extension` pour une liste d'extensions donnée. Formalise le script PowerShell utilisé manuellement : arrêt des processus, purge des verrous LOCK, réparation des Preferences, lancement détaché via WMI, attente du socket CDP.

**Contraintes fortes** :
- Utilise PowerShell via WMI (Win32_Process.Create) pour détacher du Job Object Windows
- Une seule passe, timeout 60s
- Pas de calcul par LLM
- Vérifie que le port CDP répond après lancement

## Prérequis

- Windows avec PowerShell 7+
- Chromium installé à `C:\Users\GG\AppData\Local\Chromium\Application\chrome.exe`
- Profil 2 existant à `C:\Users\GG\AppData\Local\Chromium\User Data\Profile 2`

## GESTES (séquence atomique)

### GESTE-1 — Arrêter les processus Chromium
Stop-Process sur tous les processus `chrome`.

### GESTE-2 — Purger les verrous LOCK orphelins
Supprimer les fichiers LOCK de taille 0 dans le répertoire du profil.

### GESTE-3 — Réparer Preferences (exit_type = Normal)

### GESTE-4 — Lancer Chromium avec WMI
Commande : `chrome.exe --user-data-dir=... --profile-directory=Profile 2 --remote-debugging-port=9222 --remote-allow-origins=* --load-extension=ext1,ext2,...`

### GESTE-5 — Attendre le socket CDP
Boucle d'attente (max 15s) sur `http://127.0.0.1:9222/json/version`.

### GESTE-6 — Calcul du hash de reload (côté ENV2)
```
reload_hash = sha256(json.dumps(rapport, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-7 — Export du rapport (YAML/JSON)

## Tables produites

### Table 1 — browser_reload_log
| Colonne | Type | Description |
|---------|------|-------------|
| reload_id | TEXT | Identifiant du reload |
| pid | INTEGER | PID du processus Chromium |
| extensions_chargees | TEXT | Extensions chargées (séparées par virgule) |
| cdp_port | INTEGER | Port CDP utilisé |
| statut | TEXT | Statut : reloaded / failed |
| hash_sha256 | TEXT | Hash SHA-256 du rapport |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `reload_browser.ps1` | Script PowerShell de rechargement |
| `browser_reload_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
pwsh -File reload_browser.ps1 --extensions "GEM-X,DEEP-X,Sidekeep-X,CLAW-X" --output reload_log.yaml
```

## Lien avec citoyens VEX

Le citizen `cdp-browser-reloader` doit être déclaré dans `vex.yaml`.
