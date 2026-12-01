# M4 Skill — Gemini Colonne G (col_G) Interface Study
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0.0
IntentHash: 0xSKILL_GEMINI_COL_G_STUDY_20261201

## Définition

Étude de la colonne gauche (col_G) de l'interface chat playground Gemini (https://gemini.google.com/app) via CDP (port 9222, Profil 2).

Cette compétence est **valable pour toute structure** : elle extrait de manière générique tous les éléments de la barre latérale gauche (conversations, shards, fragments d'URL, titres) et produit des tables d'analyse pour DAX.

**Contrainte forte** : lecture seule. Aucun message n'est envoyé à Gemini. Aucun calcul n'est délégué à un LLM. Le hash SHA-256 est calculé côté ENV2 (Python), jamais par le LLM.

## Objectif

Récupérer depuis la colonne G (barre latérale gauche) :
- Titre de chaque conversation
- Fragment d'URL (l'ID après `/app/`)
- Lien complet de chaque conversation
- Rôle ARIA / attributs DOM
- Position gauche (pour identifier la col_G vs le contenu principal)

Ces données sont exportées vers des tables YAML/JSON prêtes pour ingestion dans DAX (registre d'intégrité, IntentHash, citizens).

## Source

- Runtime CDP : http://127.0.0.1:9222 (Profil 2, Chromium)
- Cible : onglet https://gemini.google.com/app
- Sélecteur DOM observé : `a[href*="/app/"]` (liens de conversation dans la sidebar gauche)
- Filtre col_G : éléments avec `getBoundingClientRect().left < window.innerWidth * 0.35`

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Python avec modules websocket, urllib.request, hashlib, json, yaml
- Onglet Gemini ouvert (conversations listées dans la barre latérale gauche)

## GESTES (séquence atomique, lecture seule)

### GESTE-1 — Préflight CDP
```
GET http://127.0.0.1:9222/json/version
→ Vérifier que le port CDP répond
→ Browser: Chrome/147.x, Protocol-Version: 1.3
```

### GESTE-2 — Lister les onglets et cibler Gemini
```
GET http://127.0.0.1:9222/json/list
→ Filtrer: type == "page" ET url contient "gemini.google.com"
→ Récupérer webSocketDebuggerUrl
→ Si aucun onglet Gemini : STOP, retourner erreur "no_gemini_tab"
```

### GESTE-3 — Connexion WebSocket + Runtime.enable + DOM.enable
```
WS connect: <webSocketDebuggerUrl>
CDP: Runtime.enable
CDP: DOM.enable
```

### GESTE-4 — Extraire les éléments de la colonne G (lecture DOM seule)
Expression évaluée côté navigateur, retour par valeur :
- Tous les `<a href*="/app/">` (liens de conversation)
- Filtre col_G : `rect.left < window.innerWidth * 0.35`
- Pour chaque élément : texte, aria-label, href complet, fragment d'URL, position left/top, classe CSS, rôle

### GESTE-5 — Calcul du hash SHA-256 (côté ENV2, pas par LLM)
```
hash_sha256 = sha256(json.dumps(elements, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-6 — Export tables DAX (YAML/JSON)
Écrire les tables dans le répertoire de sortie spécifié.

## Règles de sécurité (non négociables)

| Règle | Application |
|-------|-------------|
| Pas de boucle infinie | Une seule passe d'extraction, pas de polling en boucle, pas de re-scan répété |
| Pas de calcul par LLM | Le hash SHA-256 est calculé par Python (hashlib), jamais demandé à Gemini |
| Pas d'envoi de message par défaut | Aucune injection de prompt, aucune simulation de clavier Enter (sauf option --send-message explicite) |
| Lecture seule | Runtime.evaluate en mode lecture, pas de modification du DOM |
| Critère d'arrêt | Max 1 passe d'extraction, timeout 30s, arrêt si erreur |
| Fragment d'URL | Jamais deviné ; toujours lu depuis le DOM observé |

## Tables DAX produites

### Table 1 — col_g_conversations
| Colonne | Type | Description |
|---------|------|-------------|
| conversation_id | TEXT | Fragment d'URL (ex: bae6bd6aab4e9ecf) |
| titre | TEXT | Texte affiché de la conversation |
| lien_complet | TEXT | https://gemini.google.com/app/<fragment> |
| aria_label | TEXT | Attribut aria-label de l'élément |
| css_classe | TEXT | Classe CSS de l'élément |
| pos_left | INTEGER | Position gauche (px) |
| pos_top | INTEGER | Position haut (px) |
| role | TEXT | Rôle ARIA de l'élément |
| hash_sha256 | TEXT | Hash de l'enregistrement |
| utc_extraction | TEXT | Horodatage UTC de l'extraction |

### Table 2 — col_g_structure
| Colonne | Type | Description |
|---------|------|-------------|
| total_conversations | INTEGER | Nombre de conversations détectées |
| onglet_url | TEXT | URL de l'onglet Gemini observé |
| port_cdp | INTEGER | Port CDP utilisé (9222) |
| profil | TEXT | Profil Chromium (Profil 2) |
| hash_ensemble | TEXT | Hash SHA-256 de l'ensemble des données |
| utc_extraction | TEXT | Horodatage UTC |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `extract_col_g.py` | Script d'extraction lecture seule (Python) |
| `dax_col_g_tables.yaml` | Schéma des tables DAX |

## Exemple d'utilisation

```powershell
python extract_col_g.py --output dax_col_g_export.yaml --timeout 30
```

Sortie attendue :
```yaml
utc_extraction: "2026-12-01T22:45:00Z"
total_conversations: 42
hash_ensemble: "0x..."
conversations:
  - conversation_id: "bae6bd6aab4e9ecf"
    titre: "Extension VS Code pour ENV2"
    lien_complet: "https://gemini.google.com/app/bae6bd6aab4e9ecf"
    aria_label: "Extension VS Code pour ENV2"
    pos_left: 0
    pos_top: 120
  - conversation_id: "dc74e7b18d0c7f05"
    titre: "Reverse engineering du DOM Gemini"
    ...
```

## Lien avec les citoyens VEX

Un citizen `gemini-col-g-study` doit être déclaré dans `vex.yaml` (L3-CITIZENS/VEX) pour l'orchestration et le health check de cette étude d'interface.
