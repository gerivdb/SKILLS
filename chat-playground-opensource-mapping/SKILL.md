---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CHAT_PLAYGROUND_OPENSOURCE_MAPPING_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/chat-playground-opensource-mapping/SKILL.md
---

# Skill - chat-playground-opensource-mapping

## Objectif

Recenser et documenter les **projets GitHub open source** qui automatisent ou extraient des interfaces de chat web (Gemini, DeepSeek, Qwen, etc.) via CDP, Playwright, Puppeteer ou extension navigateur.

Ce skill fournit une **cartographie des approches** pour construire ou améliorer les primitives de navigation des chats playground (Gemini, DeepSeek, Qwen) de manière reproductible et empirique.

## Projets open source recensés

### 1. browser-ai-bridge (jeffrey-nz/browser-ai-bridge)

- **URL** : https://github.com/jeffrey-nz/browser-ai-bridge
- **Langage** : JavaScript (Node.js >= 20)
- **Licence** : MIT
- **Approche** : Serveur REST local qui automatise des sessions navigateur réelles via Playwright sur CDP. Onglets chauds pré-authentifiés par provider.
- **Providers supportés** : chatgpt, gemini, deepseek, grok, copilot, kimi, qwen, zai, mistral, perplexity
- **Fonction clé** : `POST /api/ask` → Playwright CDP → onglet Chrome → réponse streamée
- **Audit** : commande `npm run audit` vérifie les sélecteurs CSS et étapes d'automatisation contre l'interface live (5 étapes : new chat, input, send, polling, extraction)

### 2. uwa (sdlab1/uwa)

- **URL** : https://github.com/sdlab1/uwa
- **Langage** : Non précisé (work in progress)
- **Approche** : Traduction bridge — transforme les web UIs déjà authentifiées (ChatGPT, Claude, Gemini, DeepSeek, Kimi, Qwen, Grok, Doubao, AI Studio, Arena) en endpoint OpenAI/Anthropic compatible sur `127.0.0.1`. Lit et écrit via le vrai onglet Chromium.

### 3. BEMP (asish231/BEMP-Browser-Enabled-Model-Protocol)

- **URL** : https://github.com/asish231/BEMP-Browser-Enabled-Model-Protocol-
- **Langage** : Python + Chrome Extension
- **Licence** : CC BY-NC-SA 4.0
- **Approche** : Extension Chrome + pont local (HTTP/WebSocket). L'extension injecte un content script dans les pages IA, remplit le champ, appuie sur Send, attend la réponse, scrape le texte. Bridge expose `POST /send` et `ws://localhost:8765/ws`.

### 4. mcp-advisors-suite (mukeshrebari/mcp-advisors-suite)

- **URL** : https://github.com/mukeshrebari/mcp-advisors-suite
- **Langage** : TypeScript
- **Licence** : MIT
- **Approche** : 3 serveurs MCP qui automatisent le web UI de Gemini, DeepSeek, Qwen via Playwright (`channel: "chrome"` navigateur système). Réutilise la session connectée existante. Chaque serveur expose des outils de navigation (envoyer un prompt, lire les messages, gérer les threads).

### 5. parley (Satyajeet-04/parley)

- **URL** : https://github.com/Satyajeet-04/parley
- **Langage** : Python 3.8+
- **Licence** : MIT
- **Approche** : Framework CDP léger, lecture du DOM texte (pas de screenshots). Primitives : `read-dom`, `extract`, `click`, `type`, `navigate`, `wait-for`, `eval`, `cookies`. Détection de fin de streaming via `MutationObserver` (pas de polling naïf). AI-to-AI bridging entre deux tabs. Zéro lourde dépendance (juste `websocket-client`).
- **Commandes clés** : `list`, `read`, `send`, `send-wait`, `type`, `click`, `navigate`, `eval`, `bridge`, `read-dom`, `extract`, `wait-for`, `cookies`

### 6. openbrowser-ai (billy-enrizky/openbrowser-ai)

- **URL** : https://github.com/billy-enrizky/openbrowser-ai/
- **Langage** : Python
- **Licence** : MIT
- **Approche** : Framework d'automatisation navigateur avec CodeAgent (LLM écrit du Python exécuté dans un namespace persistant) + CDP brut. 15 providers LLM. MCP server, CLI daemon, enregistrement de workflows.

### 7. web_agents (itsDigvijaysing/web_agents)

- **URL** : https://github.com/itsDigvijaysing/web_agents
- **Langage** : Python
- **Approche** : Multi-LLM, CDP via `cdp-use`, architecture événementielle avec 12 watchdog services (DOM, popups, sécurité, etc.), mémoire de trajectoire (RAG des leçons passées), DOM sérialisation avec arbre d'accessibilité.

### 8. CtrlAgent (kaizen403/CtrlAgent)

- **URL** : https://github.com/kaizen403/CtrlAgent
- **Langage** : Non précisé
- **Approche** : Agent boucler — capture l'état de la page via arbre d'accessibilité + overlay visuel, construit des prompts pour le raisonnement LLM, exécute via Playwright ou CDP direct. Encodage des éléments `{frameIndex}-{backendNodeId}`.

---

### Projets spécifiques à Gemini

| Projet | URL | Approche |
|--------|-----|----------|
| gemini-web-exporter | https://github.com/brentlintner/gemini-web-exporter | Extraction d'historique Gemini via CDP, scroll automatique sidebar, formats JSON/MD/HTML |
| gemx | https://github.com/ra0x3/gemx | Drive Gemini web UI via Playwright, lit `message-content .markdown`, retient le pic du texte streamé |
| gemini-web-mcp | https://github.com/ridloabelian/gemini-web-mcp | MCP server Playwright/Patchright, profil persistant, sélection de modèle, upload de fichiers |
| gemini-web-proxy | https://github.com/zemenbeg/gemini-web-proxy | Proxy OpenAI-compatible pour Gemini via Playwright |
| gemini-chat-exporter | https://github.com/davidmalko87/gemini-chat-exporter | Userscript + Python toolkit, vérification de contenu (SHA-256), formats JSON+MD |

---

## Mapping des primitives de navigation (synthèse empirique)

| Primitive | Approche open source commune | Sélecteur générique recommandé |
|-----------|------------------------------|-------------------------------|
| Zone de saisie | Contenteditable ou textarea, injection via `input` event + `change` | `div[contenteditable="true"], textarea, input[type="text"]` |
| Bouton envoyer | Clic sur button avec aria-label ou type submit | `button[aria-label*="Envoyer"], button[aria-label*="Send"], button[type="submit"]` |
| Conteneur réponse | `model-response`, `.markdown-main-panel`, `[class*="message"]` | `model-response, [class*="message"], [class*="response"], [class*="markdown"]` |
| Nouvelle conversation | Bouton "Nouvelle conversation" / "New chat" dans la sidebar | `button, a` contenant "nouvelle conversation" / "new chat" |
| Sélecteur de modèle | `[class*="model"]`, `[aria-label*="model"]` | `[class*="model"], [aria-label*="model"], [aria-label*="Modèle"]` |
| Historique / sidebar | `nav, aside, [class*="sidebar"], [class*="history"]` | `nav, aside, [class*="sidebar"], [class*="history"]` |
| Liens de conversation | `a[href*="/c/"]`, `a[href*="/chat/"]`, `[class*="conversation-item"]` | `a[href*="/c/"], a[href*="/chat/"], [class*="conversation-item"]` |
| Détection fin de streaming | `MutationObserver` (parley) ou attente de stabilité du DOM | Poll le DOM jusqu'à stabilité de la longueur du texte |
| Extraction preuve brute | Timestamp UTC + hash SHA-256 + longueur + URL | Timestamp UTC + hash SHA-256 + longueur + URL vérifiée |

---

## Workflow empirique d'exploration d'un chat playground (procédure standard)

### Phase 1 : Découverte CDP
```
1. Lister les tabs CDP : http://127.0.0.1:9222/json/list
2. Filtrer par URL cible (gemini.google.com/app, chat.deepseek.com, chat.qwen.ai)
3. Se connecter au WebSocket CDP
4. Vérifier document.readyState === 'complete'
```

### Phase 2 : Cartographie DOM (une seule fois par provider)
```
1. Identifier la zone de saisie
2. Identifier le bouton envoyer
3. Identifier la sidebar et les liens de conversation
4. Identifier le sélecteur de modèle
5. Identifier le conteneur de réponse
6. Vérifier l'absence de bannière bloquante (section.gem-banner-container)
```

### Phase 3 : Navigation inter-conversations
```
1. Cliquer sur un lien de conversation dans la sidebar
2. Attendre le chargement (poll le DOM, attendre len > 300)
3. Extraire le texte du conteneur de réponse
4. Répéter pour chaque conversation cible
```

### Phase 4 : Preuve brute
```
Timestamp UTC + SHA-256 du texte + longueur + URL vérifiée
```

## Règles obligatoires

- **Profil 2 obligatoire** : Chromium Profil 2 authentifié
- **Zéro script inline** : tout passe par ce skill canonique
- **Un onglet par shard** : ne pas fermer d'onglet tiers
- **Vérifier l'URL avant attache** : confirmation du domaine cible
- **Empirisme DOM** : ne jamais supposer un sélecteur sans preuve CDP
- **Test non déterministe** : ne pas relancer sans changement de variable (ADR-2026-11-24-002)

## IntentHash

`0xSKILL_CHAT_PLAYGROUND_OPENSOURCE_MAPPING_20261124`

## Version

1.0.0
