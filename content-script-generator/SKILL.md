---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CONTENT_SCRIPT_GENERATOR_20261201
status: active
name: content-script-generator
description: "Générateur de content scripts MV3 pour nouveaux targets LLM (Gemini, DeepSeek, Qwen, Keep, etc.). Basé sur rule-dom-empiricism : dumpe le DOM réel, extrait sélecteurs valides, génère content script CLAW-X standard (inject, extract, info, claw_status). Intègre corridor, WAL 0x243, externally_connectable."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\content-script-generator\scripts\generate_content_script.py"
untracked: false
---

# SKILL — Content Script Generator (New LLM Targets)

## Objectif

Industrialise la création de **content scripts MV3** pour CLAW-X sur nouveaux targets LLM. Respecte `rule-dom-empiricism` : dumpe le DOM réel avant toute génération, valide sélecteurs empiriquement, génère code standardisé (inject, extract, info, claw_status) compatible corridor, WAL 0x243, externally_connectable.

## Workflow DOM-Empirique (Rule-DOM-Empiricism)

```bash
# 1. Dumper DOM target
python scripts/generate_content_script.py dump --url "https://new-llm.ai/chat" --output dom_dump.json

# 2. Analyser sélecteurs candidats
python scripts/generate_content_script.py analyze --dom dom_dump.json --target-type chat

# 3. Générer content script
python scripts/generate_content_script.py generate \
  --target new-llm \
  --url "https://new-llm.ai/*" \
  --corridor "#clawx-newllm-kilo1" \
  --output content_newllm.js

# 4. Valider sur DOM réel
python scripts/generate_content_script.py validate --script content_newllm.js --url "https://new-llm.ai/chat"
```

## Template Content Script CLAW-X Standard

```javascript
// CLAW-X — content script pour {TARGET} ({URL})
// Claws: inject_{target}, extract_{target}, info_{target}, claw_status_{target}
(() => {
  'use strict';

  const COMPOSER_SELECTORS = [ /* empiriquement validés */ ];
  const SEND_BUTTON_SELECTORS = [ /* empiriquement validés */ ];
  const ASSISTANT_SELECTORS = [ /* empiriquement validés */ ];

  function getConversationId() { /* URL parsing spécifique */ }
  function findFirst(selectors) { /* robuste */ }
  function findSendButton() { /* visible + enabled */ }
  async function injectMessage(text) { /* textarea + contenteditable */ }
  function extractLastMessages(n) { /* déduplication + normalisation */ }
  function info() { /* métadonnées standard */ }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    // Actions: inject_{target}, extract_{target}, info_{target}, claw_status_{target}
    // Store message via background (IndexedDB clawx_memory)
  });
})();
```

## CLI

```bash
# Dumper DOM (étape 1)
python scripts/generate_content_script.py dump \
  --url "https://chat.new-llm.ai/" \
  --output dom_newllm.json

# Analyser sélecteurs (étape 2)
python scripts/generate_content_script.py analyze \
  --dom dom_newllm.json \
  --target-type chat \
  --output selectors_newllm.json

# Générer script (étape 3)
python scripts/generate_content_script.py generate \
  --target new-llm \
  --url "https://chat.new-llm.ai/*" \
  --corridor "#clawx-newllm-kilo1" \
  --selectors selectors_newllm.json \
  --output content_newllm.js

# Valider (étape 4)
python scripts/generate_content_script.py validate \
  --script content_newllm.js \
  --url "https://chat.new-llm.ai/chat/123"

# Intégrer à CLAW-X (manifest.json + manifest)
python scripts/generate_content_script.py integrate \
  --script content_newllm.js \
  --manifest-path "D:/DO/WEB/TOOLS/L0-CANON/ENV3-repo/chrome-ext-clawx/manifest.json" \
  --corridor "#clawx-newllm-kilo1"
```

## Sélecteurs Standards par Type

| Type | Composer | Send Button | Assistant |
|------|----------|-------------|-----------|
| **chat** | `textarea[aria-label*="Message"]`, `[contenteditable="true"][role="textbox"]` | `button[aria-label*="Send"]`, `button[type="submit"]` | `[class*="assistant"]`, `[class*="ai-message"]`, `[class*="model"]` |
| **keep** | `textarea[aria-label*="Note"]`, `[contenteditable="true"][role="textbox"]` | `button[aria-label*="Create"]`, `button[type="submit"]` | `[class*="note-content"]`, `[class*="note-text"]` |
| **code** | `textarea[aria-label*="Code"]`, `.monaco-editor` | `button[aria-label*="Run"]`, `button[type="submit"]` | `[class*="output"]`, `[class*="result"]` |

## Intégration Manifeste

```json
{
  "host_permissions": ["https://new-llm.ai/*"],
  "content_scripts": [{
    "matches": ["https://new-llm.ai/*"],
    "js": ["content_newllm.js"],
    "run_at": "document_idle"
  }],
  "externally_connectable": {
    "ids": ["*"],
    "matches": ["https://new-llm.ai/*"]
  }
}
```

## Corridor & WAL

- **Corridor** : `#clawx-{target}-kilo1` (ex: `#clawx-newllm-kilo1`)
- **WAL 0x243** : Auto via `store_message` → background → IndexedDB `clawx_memory`
- **Sync** : `wal-0x243-sync-orchestrator` pour push vers KEEP-X Core

## IntentHash

**0xSKILL_CONTENT_SCRIPT_GENERATOR_20261201**

## ADR de référence

- **rule-dom-empiricism** (DOM empirique obligatoire)
- **ADR-2026-12-01-001-KEEP-CLAWX-HARMONIZATION** (architecture)
- **ADR-043-EXTENSION-VERSIONING-4-DECIMALS** (versionning)
- **bdcp-kiva-workflow** (BDCP obligatoire)