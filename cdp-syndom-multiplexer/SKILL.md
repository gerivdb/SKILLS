---
type: SKILL
version: "1.0.0"
status: active
date: "2026-12-01"
intent_hash: 0xSKILL_CDP_SYNDOM_MULTIPLEXER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-syndom-multiplexer/SKILL.md
---

# M4 Skill — CDP SYNDOM Multiplexer (décryptage d'une page M3)

## Définition

Décryptage multiplexé d'une page web (Gemini, DeepSeek, Qwen, Keep, etc.) en **une seule passe CDP** (port `9222`, Profil 2, lecture seule, sans boucle).

Ce skill remplace les *scrapers* isolés par capture atomique de **4 plans corrélés** sur une même page + ses extensions actives :

| Plan capturé | Primitives CDP | Cible M3 |
|---|---|---|
| 1. Structure & Sémantique | `DOMSnapshot.captureSnapshot` + `Accessibility.getFullAXTree` | **M3-Tree** |
| 2. Branches & Versions | Nœuds de bifurcation + hash par sous-arbre | **M3-Branch** |
| 3. Contextes & Extensions | `Target.getTargets` + *isolated worlds* des extensions | **Extensions Chromium** |
| 4. Corrélation Synaptique | `target_id` ↔ `fragment_url` ↔ `ax_node_id` ↔ `extension_id` | **M3-Synapse** |

Produit un graphe normalisé (`tree_nodes[]`, `branch_points[]`, `synapse_edges[]`) avec `sha256` calculé côté **ENV2 (Python)**, jamais par le LLM.

**Contraintes fortes** :
- Lecture seule : aucun message injecté, aucune modification DOM, aucun envoi à Gemini.
- Une seule passe : `DOMSnapshot` + `AXTree` + `Target.getTargets`, pas de polling, pas de boucle infinie.
- Timeout 30s max, arrêt si erreur.
- Le fragment d'URL de conversation cible est lu depuis le DOM observé, jamais deviné (règle `cdp-conversation-isolation`).
- Hash SHA-256 calculé par Python (`hashlib`), jamais demandé à un LLM.

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1`
- Python avec modules `websocket`, `urllib.request`, `hashlib`, `json`, `datetime`
- Onglet cible ouvert (Gemini/DeepSeek/Qwen/Keep) dans le Profil 2

## GESTES (séquence atomique)

### GESTE-1 — Préflight CDP
```
GET http://127.0.0.1:9222/json/version
→ Vérifier que le port CDP répond
→ Browser: Chromium (pas headless)
```

### GESTE-2 — Lister les onglets et cibler
```
GET http://127.0.0.1:9222/json/list
→ Filtrer: type == "page"
→ Optionnel --target-id ou --fragment pour cibler un onglet précis (multi-shard)
→ Récupérer webSocketDebuggerUrl
```

### GESTE-3 — Connexion WebSocket
```
WS connect: <webSocketDebuggerUrl>
CDP: Runtime.enable
CDP: Page.enable
CDP: Accessibility.enable
CDP: Target.enable
```

### GESTE-4 — Capture multiplexée 1 passe
1. `DOMSnapshot.captureSnapshot` → arbre DOM complet avec coordonnées, rôles, texte
2. `Accessibility.getFullAXTree` → arbre d'accessibilité hiérarchique
3. `Target.getTargets` → liste des cibles (pages, service workers, extensions)
4. Détection des clés non standards dans les manifestes des extensions (via `cdp-manifest-validator`)

### GESTE-5 — Normalisation graphe M3
- `tree_nodes[]` : nœuds DOM/AX avec id, rôle, texte, coordonnées, parent
- `branch_points[]` : nœuds de bifurcation (versions, éditions, régénérations) avec hash de sous-arbre
- `synapse_edges[]` : arêtes corrélant `target_id` ↔ `fragment` ↔ `ax_node_id` ↔ `extension_id`

### GESTE-6 — Hash SHA-256 (côté ENV2)
```
hash_sha256 = sha256(json.dumps(graphe, ensure_ascii=False).encode("utf-8")).hexdigest()
```

### GESTE-7 — Export tables (YAML/JSON)
Écrire les tables dans le répertoire de sortie spécifié.

## Règles de sécurité (non négociables)

| Règle | Application |
|-------|-------------|
| Pas de boucle infinie | Une seule passe d'extraction, timeout 30s |
| Pas de calcul par LLM | Hash SHA-256 par Python, jamais par Gemini |
| Pas d'envoi de message | Aucune injection, aucune simulation clavier |
| Lecture seule | Runtime.evaluate en lecture, pas de modification DOM |
| Fragment d'URL | Lu depuis le DOM observé, jamais deviné |
| Manifestes des extensions | Détection des clés non standards (_adr, _intent_hash) via cdp-manifest-validator |

## Tables produites

### Table 1 — syndom_tree_nodes
| Colonne | Type | Description |
|---------|------|-------------|
| node_id | TEXT | Identifiant du nœud DOM/AX |
| parent_id | TEXT | Nœud parent |
| role | TEXT | Rôle ARIA |
| tag | TEXT | Balise HTML |
| text | TEXT | Texte du nœud (tronqué) |
| x | INTEGER | Coordonnée X |
| y | INTEGER | Coordonnée Y |
| width | INTEGER | Largeur |
| height | INTEGER | Hauteur |
| hash_sha256 | TEXT | Hash du nœud |
| utc_extraction | TEXT | Horodatage UTC |

### Table 2 — syndom_branch_points
| Colonne | Type | Description |
|---------|------|-------------|
| branch_id | TEXT | Identifiant de la branche |
| node_id | TEXT | Nœud de bifurcation |
| subtree_hash | TEXT | Hash du sous-arbre |
| version | TEXT | Version (1/2, édition, régénération) |
| hash_sha256 | TEXT | Hash de l'enregistrement |

### Table 3 — syndom_synapse_edges
| Colonne | Type | Description |
|---------|------|-------------|
| edge_id | TEXT | Identifiant de l'arête |
| source_type | TEXT | Type source (target/fragment/ax_node/extension) |
| source_id | TEXT | ID source |
| target_type | TEXT | Type cible |
| target_id | TEXT | ID cible |
| correlation | TEXT | Type de corrélation (cdp/fragment/corridor/shard) |
| hash_sha256 | TEXT | Hash de l'arête |

### Table 4 — syndom_extensions
| Colonne | Type | Description |
|---------|------|-------------|
| extension_id | TEXT | ID de l'extension Chromium |
| target_id | TEXT | ID de la cible CDP associée |
| type | TEXT | service_worker / popup / sidepanel / content_script |
| url | TEXT | URL de l'extension |
| status | TEXT | actif / inactif / erreur |
| hash_sha256 | TEXT | Hash de l'enregistrement |

## Fichiers du skill

| Fichier | Rôle |
|---------|------|
| `SKILL.md` | Cette spécification |
| `extract_syndom.py` | Implémentation extraction multiplexée (Python) |
| `syndom_m3_tables.yaml` | Schéma des tables M3 (Tree/Branch/Synapse/Extensions) |

## Exemple d'utilisation

```powershell
python extract_syndom.py --output syndom_export.yaml --timeout 30
```

## Lien avec M3 et citoyens VEX

- Alimente directement **M3-Tree**, **M3-Branch**, **M3-Synapse** via les tables ci-dessus.
- Le citizen `cdp-syndom-multiplexer` doit être déclaré dans `vex.yaml` (L3-CITIZENS/VEX) pour l'orchestration et le health check.
