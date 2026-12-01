# M3 Skill — CDP Chat Gemini Send
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_SEND_20261124

## Définition
Clic sur le bouton "Envoyer un message" du chat Gemini via CDP (port 9222, Profil 2).
Lit le sélecteur CSS depuis la base de données UI cartographie (chat-playground-ui.db).

## Source
- base_de_donnees: D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db
- table: ui_elements (playground_id=2, label='Envoyer un message')
- table: selectors_validation (is_valid=1, validation_method='cdp_dom_explore')

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Python avec modules websocket, urllib.request, sqlite3
- Onglet Gemini ouvert avec un prompt déjà saisi dans la zone de saisie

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
WHERE p.name = 'gemini' AND e.label = 'Envoyer un message'
→ Résultat attendu: 'button[aria-label="Envoyer un message"]'
```

### GESTE-5 — Clic sur le bouton Envoyer
```
CDP: Runtime.evaluate
expression: var btn = document.querySelector('button[aria-label="Envoyer un message"]');
          if(btn) { btn.focus(); btn.click(); 'clicked'; } else 'button_not_found';
returnByValue: true
```

## Paramètres d'entrée
| Paramètre | Type | Description |
|-----------|------|-------------|
| cdp_tab_id | string (optionnel) | ID de l'onglet CDP cible (défaut: auto-détection) |
| timeout_sec | integer | Timeout en secondes (défaut: 10) |

## Résultat de sortie
```json
{
  "ok": true,
  "skill": "cdp-chat-gemini-send",
  "playground": "gemini",
  "selector": "button[aria-label='Envoyer un message']",
  "action": "click",
  "sha256_selector": "<hash>",
  "timestamp_utc": "2026-11-24T06:XX:XXZ",
  "cdp_tab_id": "<tab_id>"
}
```

## Règles d'or
- Le sélecteur CSS est lu depuis la base SQLite, pas durci dans le code
- Hash SHA-256 du sélecteur enregistré pour preuve d'intégrité
- Aucun envoi réseau direct, tout passe par CDP
- Si le bouton est désactivé, le clic est quand même dispatché (le navigateur gère l'état)

## Preuve d'exécution
- Horodatage UTC au moment du clic
- Hash SHA-256 du sélecteur utilisé
- ID de l'onglet CDP

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-send\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-send\impl\cdp_chat_gemini_send.py` |
| Base de données UI | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db` |

## Hash de ce skill
Horodatage: 2026-11-24T06:29:00Z | WAL: 0x243 | IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_SEND_20261124
