# M3 Skill — CDP Chat Gemini Inject
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_INJECT_20261124

## Définition
Injection d'un prompt dans la zone de saisie du chat Gemini via CDP (port 9222, Profil 2).
Lit le sélecteur CSS depuis la base de données UI cartographie (chat-playground-ui.db).

## Source
- base_de_donnees: D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db
- table: ui_elements (playground_id=2, label='Saisissez un prompt pour Gemini')
- table: selectors_validation (is_valid=1, validation_method='cdp_dom_explore')

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Python avec modules websocket, urllib.request, sqlite3
- Onglet Gemini ouvert sur https://gemini.google.com/app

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
WHERE p.name = 'gemini' AND e.label = 'Saisissez un prompt pour Gemini'
→ Résultat attendu: 'div.ql-editor.textarea'
```

### GESTE-5 — Injecter le prompt
```
CDP: Runtime.evaluate
expression: document.querySelector('div.ql-editor.textarea').focus();
          document.querySelector('div.ql-editor.textarea').textContent = '<PROMPT>';
          var ev = new Event('input', {bubbles: true});
          document.querySelector('div.ql-editor.textarea').dispatchEvent(ev);
returnByValue: true
```

## Paramètres d'entrée
| Paramètre | Type | Description |
|-----------|------|-------------|
| prompt | string | Texte à injecter dans la zone de saisie Gemini |
| cdp_tab_id | string (optionnel) | ID de l'onglet CDP cible (défaut: auto-détection) |
| timeout_sec | integer | Timeout en secondes (défaut: 30) |

## Résultat de sortie
```json
{
  "ok": true,
  "skill": "cdp-chat-gemini-inject",
  "playground": "gemini",
  "selector": "div.ql-editor.textarea",
  "prompt_length": N,
  "sha256_selector": "<hash>",
  "timestamp_utc": "2026-11-24T06:XX:XXZ",
  "cdp_tab_id": "<tab_id>"
}
```

## Règles d'or
- Le sélecteur CSS est lu depuis la base SQLite, pas durci dans le code
- Hash SHA-256 du sélecteur enregistré pour preuve d'intégrité
- Aucun envoi réseau direct, tout passe par CDP
- Si le sélecteur n'est pas trouvé en base, le skill échoue avec is_valid=0

## Preuve d'exécution
- Horodatage UTC au moment de l'injection
- Hash SHA-256 du sélecteur utilisé
- ID de l'onglet CDP

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-inject\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-chat-gemini-inject\impl\cdp_chat_gemini_inject.py` |
| Base de données UI | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chat-playground-ui.db` |

## Hash de ce skill
Horodatage: 2026-11-24T06:29:00Z | WAL: 0x243 | IntentHash: 0xM3_SKILL_CDP_CHAT_GEMINI_INJECT_20261124
