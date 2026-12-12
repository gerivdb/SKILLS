---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CLAWX_CONTENT_SCRIPTS_20261201
status: active
name: clawer-x-content-scripts
description: "Content scripts MV3 pour CLAW-X v1.0.0 sur 3 cibles : Gemini, DeepSeek, Qwen. Inject, extract, info, claw_status par interface."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-dombridge\chrome-ext-clawx/"
targets: ["gemini", "deepseek", "qwen"]
claws: ["inject", "extract", "info", "claw_status"]
untracked: false
---

# SKILL — Content scripts CLAW-X (3 cibles)

## Objectif

Content scripts MV3 pour l'extension CLAW-X sur 3 interfaces de conversation LLM : Gemini, DeepSeek, Qwen. Chaque content script fournit les claws `inject`, `extract`, `info`, `claw_status`.

## Fichiers

| Fichier | Cible | Sélecteur composeur | Sélecteur d'envoi |
|---------|-------|---------------------|-------------------|
| `content_gemini.js` | `https://gemini.google.com/*` | `[aria-label="Saisissez un prompt pour Gemini"]`, `textarea`, `input[type="text"]`, `[contenteditable="true"]` | `button[data-testid="send-button"]`, `button[aria-label*="Envoyer" i]`, `button[aria-label*="Send" i]`, `button[type="submit"]` |
| `content_deepseek.js` | `https://chat.deepseek.com/a/chat/s/*` | `div[contenteditable="true"][role="textbox"]`, `textarea[placeholder*="Message"]`, `textarea#chat-input`, `div.ProseMirror[contenteditable="true"]` | `button[aria-label*="Send" i]`, `button[aria-label*="Envoyer" i]`, `button[data-testid*="send" i]`, `button[type="submit"]` |
| `content_qwen.js` | `https://chat.qwen.ai/*` | `textarea, [contenteditable="true"][role="textbox"]`, `textarea[placeholder*="Question"]`, `textarea[placeholder*="message"]`, `textarea[placeholder*="Demander"]`, `textarea#chat-input`, `div.ProseMirror[contenteditable="true"]` | `button[aria-label*="Send" i]`, `button[aria-label*="Envoyer" i]`, `button[data-testid*="send" i]`, `button[type="submit"]`, `button.qw-send-btn` |

## Méthodes d'injection

- **Textarea/Input** : `textarea.value = text`, dispatch `input` et `change` events
- **ContentEditable** : `document.execCommand('insertText', false, text)` ou `textContent = text`, dispatch `input` event
- **Envoi** : Clic sur le bouton Send, ou simulation `KeyboardEvent` (Enter keydown/keypress/keyup)

## Méthodes d'extraction

- Sélecteurs assistant : `[class*="f9bf"]`, `[class*="assistant-message"]`, `[class*="ai-message"]`, `[class*="bot-message"]`, `[class*="model-message"]`, `.ds-markdown`, `.prose`
- Déduplication par texte normalisé
- Retour des `N` derniers messages

## IntentHash

**0xSKILL_CLAWX_CONTENT_SCRIPTS_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS
