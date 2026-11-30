# M3 Skill — CDP Chat Gemini Read
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_READ_20261124

## Définition
Lecture de la réponse assistant du chat Gemini via CDP (port 9222, Profil 2).
Lit le sélecteur CSS depuis la base de données UI cartographie (chat-playground-ui.db).
Utilise du polling avec détection de stabilité pour capturer la réponse complète.

## Source
- base_de_donnees: D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db
- table: ui_elements (playground_id=2, label='Message assistant')
- table: selectors_validation (is_valid=1, validation_method='cdp_dom_explore')

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Python avec modules websocket, urllib.request, sqlite3
- Onglet Gemini ouvert avec une conversation en cours

## GESTES (séquence atomique)

### GESTE-1 — Préflight CDP
```
GET http://127.0.0.1:9222/json/version
→ Vérifier que le port CDP répond
```

### GESTE-2 — Trouver l'onglet Gemini
```
GET http://127.0.0.1:9222/json/list
→ Filtrer: url contient gemini.google.com
→ Récupérer webSocketDebuggerUrl
```

### GESTE-3 — Connexion WebSocket + Runtime.enable
```
WS connect: ws://127.0.0.1:9222/devtools/page/<target_id>
CDP: Runtime.enable
CDP: Page.enable
```

### GESTE-4 — Lire le sélecteur depuis la base
```
SELECT css_selector FROM ui_elements e
JOIN ui_groups g ON e.group_id = g.id
JOIN playgrounds p ON e.playground_id = p.id
WHERE p.name = 'gemini' AND e.label = 'Message assistant'
→ Résultat attendu: '.message-text'
```

### GESTE-5 — Polling avec détection de stabilité
```
CDP: Runtime.evaluate (répété jusqu'à stabilité)
expression: var els = document.querySelectorAll('.message-text');
          var last = els[els.length - 1];
          if(last) { last.innerText.trim(); } else 'no_message'
returnByValue: true

Logique de stabilité:
  - Lire le dernier message .message-text
  - Comparer la longueur avec la lecture précédente
  - Si identique sur 2 polls consécutifs → stabilité atteinte
  - Timeout maximal: 60 secondes
  - Intervalle entre polls: 1000 ms
```

## Paramètres d'entrée
| Paramètre | Type | Description |
|-----------|------|-------------|
| cdp_tab_id | string (optionnel) | ID de l'onglet CDP cible (défaut: auto-détection) |
| timeout_sec | integer | Timeout maximal en secondes (défaut: 60) |
| poll_interval_ms | integer | Intervalle entre polls en ms (défaut: 1000) |
| stability_polls | integer | Nombre de polls consécutifs identiques pour valider la stabilité (défaut: 2) |

## Résultat de sortie
```json
{
  "ok": true,
  "skill": "cdp-chat-gemini-read",
  "playground": "gemini",
  "selector": ".message-text",
  "response": "<texte de la réponse assistant>",
  "response_length": N,
  "sha256_response": "<hash>",
  "stability_polls": 2,
  "timestamp_utc": "2026-11-24T06:XX:XXZ",
  "cdp_tab_id": "<tab_id>"
}
```

## Règles d'or
- Le sélecteur CSS est lu depuis la base SQLite, pas durci dans le code
- Hash SHA-256 de la réponse enregistré pour preuve d'intégrité
- Détection de stabilité: le texte ne change plus sur 2 polls consécutifs
- Aucun envoi réseau direct, tout passe par CDP

## Preuve d'exécution
- Horodatage UTC au moment de la lecture
- Hash SHA-256 de la réponse lue
- ID de l'onglet CDP
- Nombre de polls de stabilité

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-read\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-read\impl\cdp_chat_gemini_read.py` |
| Base de données UI | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db` |

## Hash de ce skill
Horodatage: 2026-11-24T06:29:00Z | WAL: 0x243 | IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_READ_20261124
