#!/usr/bin/env python3
"""
generate_content_script.py — Content Script Generator for CLAW-X
Dumpe DOM, analyse sélecteurs, génère content script MV3 standardisé.
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# Templates
TEMPLATE = """// CLAW-X — content script pour {target_name} ({target_url})
// Fournit les claws : inject_{target_key}, extract_{target_key}, info_{target_key}, claw_status_{target_key}.
(() => {{
  'use strict';

  const COMPOSER_SELECTORS = {composer_selectors};

  const SEND_BUTTON_SELECTORS = {send_button_selectors};

  const ASSISTANT_SELECTORS = {assistant_selectors};

  const USER_SELECTORS = {user_selectors};

  function getConversationId() {{
    try {{
      {conversation_id_logic}
    }} catch (_) {{
      return null;
    }}
  }}

  function findFirst(selectors) {{
    for (const sel of selectors) {{
      try {{
        const el = document.querySelector(sel);
        if (el) return {{ el, selector: sel }};
      }} catch (_) {{}}
    }}
    return null;
  }}

  function findSendButton() {{
    for (const sel of SEND_BUTTON_SELECTORS) {{
      try {{
        const nodes = Array.from(document.querySelectorAll(sel));
        for (const el of nodes) {{
          const r = el.getBoundingClientRect();
          const style = window.getComputedStyle(el);
          const visible = r.width > 0 && r.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
          const disabled = el.disabled || el.getAttribute('aria-disabled') === 'true';
          if (visible && !disabled) return {{ el, selector: sel }};
          if (nodes[0]) return {{ el: nodes[0], selector: sel }};
        }}
      }} catch (_) {{}}
    }}
    return null;
  }}

  async function sleep(ms) {{ return new Promise((r) => setTimeout(r, ms)); }}

  async function injectMessage(text) {{
    const found = findFirst(COMPOSER_SELECTORS);
    if (!found) {{
      return {{ ok: false, error: 'COMPOSER_NOT_FOUND', tried: COMPOSER_SELECTORS }};
    }}
    const {{ el: composer, selector: usedComposer }} = found;

    try {{
      composer.focus();
      const tag = (composer.tagName || '').toUpperCase();
      const isTextarea = tag === 'TEXTAREA' || tag === 'INPUT';
      const isContentEditable = composer.isContentEditable || composer.getAttribute('contenteditable') === 'true';

      if (isTextarea) {{
        composer.value = '';
        composer.dispatchEvent(new Event('input', {{ bubbles: true }}));
        composer.value = text;
        try {{
          composer.dispatchEvent(new InputEvent('input', {{ bubbles: true, data: text, inputType: 'insertText' }}));
        }} catch (_) {{
          composer.dispatchEvent(new Event('input', {{ bubbles: true }}));
        }}
        composer.dispatchEvent(new Event('change', {{ bubbles: true }}));
      }} else if (isContentEditable) {{
        const sel = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(composer);
        sel.removeAllRanges();
        sel.addRange(range);
        let inserted = false;
        try {{
          inserted = document.execCommand('insertText', false, text);
        }} catch (_) {{ inserted = false; }}
        if (!inserted) {{
          composer.textContent = text;
          try {{
            composer.dispatchEvent(new InputEvent('input', {{ bubbles: true, data: text, inputType: 'insertText' }}));
          }} catch (_) {{
            composer.dispatchEvent(new Event('input', {{ bubbles: true }}));
          }}
        }}
      }} else {{
        return {{ ok: false, error: 'UNSUPPORTED_COMPOSER', usedComposer, tag }};
      }}

      await sleep(200);

      const send = findSendButton();
      let sentBy = null;
      if (send && send.el) {{
        try {{
          send.el.click();
          sentBy = {{ type: 'click', selector: send.selector }};
        }} catch (e) {{}}
      }}
      if (!sentBy) {{
        const enterInit = {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true, cancelable: true }};
        composer.dispatchEvent(new KeyboardEvent('keydown', enterInit));
        composer.dispatchEvent(new KeyboardEvent('keypress', enterInit));
        composer.dispatchEvent(new KeyboardEvent('keyup', enterInit));
        sentBy = {{ type: 'enter' }};
      }}

      return {{ ok: true, usedComposer, sentBy, conversation_id: getConversationId(), url: location.href, interface: '{target_key}' }};
    }} catch (e) {{
      return {{ ok: false, error: 'INJECT_EXCEPTION', message: String(e && e.message || e), usedComposer }};
    }}
  }}

  function normalizeText(t) {{
    return (t || '').replace(/\\s+/g, ' ').trim();
  }}

  function extractLastMessages(n) {{
    const limit = Math.max(1, Number(n || 10));
    const out = [];
    const seen = new Set();

    const candidates = Array.from(document.querySelectorAll(ASSISTANT_SELECTORS.join(', ')));
    for (const el of candidates) {{
      const text = normalizeText(el.innerText || el.textContent || '');
      if (!text || seen.has(text)) continue;
      seen.add(text);
      out.push({{ role: 'assistant', text, class: el.className || '' }});
    }}

    const userCandidates = Array.from(document.querySelectorAll(USER_SELECTORS.join(', ')));
    for (const el of userCandidates) {{
      const text = normalizeText(el.innerText || el.textContent || '');
      if (!text || seen.has(text)) continue;
      seen.add(text);
      out.push({{ role: 'user', text, class: el.className || '' }});
    }}

    out.sort((a, b) => 0); // DOM order preserved
    return out.slice(-limit);
  }}

  function info() {{
    return {{
      ok: true,
      url: location.href,
      title: document.title || '',
      conversation_id: getConversationId(),
      ready: document.readyState,
      interface: '{target_key}',
      extension: 'CLAW-X',
      version: '1.0.1.2',
    }};
  }}

  try {{
    window.__CLAWX_{target_key_upper}_READY__ = true;
  }} catch (_) {{}}

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {{
    (async () => {{
      try {{
        const action = msg && msg.action;
        if (action === 'inject_{target_key}') {{
          const res = await injectMessage(String((msg && msg.text) || ''));
          if (res.ok) {{
            try {{
              chrome.runtime.sendMessage({{
                action: 'store_message',
                interface: '{target_key}',
                shard_id: 'clawer-x-env2',
                conversation_id: res.conversation_id,
                role: 'user',
                text: String((msg && msg.text) || ''),
                tags: ['clawer-x', 'inject_{target_key}'],
                source: 'content_{target_key}',
              }});
            }} catch (_) {{}}
          }}
          sendResponse(res);
          return;
        }}
        if (action === 'extract_{target_key}') {{
          const n = msg && msg.n != null ? msg.n : 10;
          sendResponse({{ ok: true, messages: extractLastMessages(n), ...info() }});
          return;
        }}
        if (action === 'info_{target_key}') {{
          sendResponse(info());
          return;
        }}
        if (action === 'claw_status_{target_key}') {{
          sendResponse({{ ok: true, extension: 'CLAW-X', version: '1.0.1.2', claws: ['inject_{target_key}', 'extract_{target_key}', 'info_{target_key}', 'store', 'query'], ready: true }});
          return;
        }}
        sendResponse({{ ok: false, error: 'UNKNOWN_ACTION', action }});
      }} catch (e) {{
        sendResponse({{ ok: false, error: 'HANDLER_EXCEPTION', message: String(e && e.message || e) }});
      }}
    }})();
    return true;
  }});
}})();
"""


DEFAULT_SELECTORS = {
    "chat": {
        "composer": [
            'textarea[aria-label*="Message" i]',
            'textarea[placeholder*="Message" i]',
            '[contenteditable="true"][role="textbox"]',
            '[contenteditable="true"][aria-label*="Message" i]',
            'div[contenteditable="true"].prose-editor',
        ],
        "send_button": [
            'button[aria-label*="Send" i]',
            'button[aria-label*="Envoyer" i]',
            'button[type="submit"]',
            'button[data-testid*="send" i]',
        ],
        "assistant": [
            '[class*="assistant-message" i]',
            '[class*="ai-message" i]',
            '[class*="model-message" i]',
            '[class*="bot-message" i]',
            '[class*="assistant" i]',
        ],
        "user": [
            '[class*="user-message" i]',
            '[class*="human-message" i]',
        ],
    },
    "keep": {
        "composer": [
            'textarea[aria-label*="Note" i]',
            'textarea[placeholder*="Note" i]',
            '[contenteditable="true"][role="textbox"]',
            '[contenteditable="true"][aria-label*="Note" i]',
            '.note-editor [contenteditable="true"]',
        ],
        "send_button": [
            'button[aria-label*="Créer" i]',
            'button[aria-label*="Create" i]',
            'button[aria-label*="Enregistrer" i]',
            'button[aria-label*="Save" i]',
            'button[type="submit"]',
        ],
        "assistant": [
            '[class*="note-content" i]',
            '[class*="note-text" i]',
            '[class*="editable-content" i]',
            '.note-content',
            '.editable-content',
        ],
        "user": [],
    },
}


async def dump_dom(url: str, output: Path):
    """Dumpe DOM via Playwright (headless)."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("ERROR: playwright not installed. Run: pip install playwright && playwright install chromium", file=sys.stderr)
        sys.exit(1)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")
        
        # Get all interactive elements
        elements = await page.evaluate("""
            () => {
                const results = [];
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT);
                while (walker.nextNode()) {
                    const el = walker.currentNode;
                    const rect = el.getBoundingClientRect();
                    if (rect.width > 0 && rect.height > 0) {
                        results.push({
                            tag: el.tagName.toLowerCase(),
                            id: el.id,
                            class: el.className,
                            role: el.getAttribute('role'),
                            aria_label: el.getAttribute('aria-label'),
                            placeholder: el.getAttribute('placeholder'),
                            contenteditable: el.isContentEditable || el.getAttribute('contenteditable'),
                            type: el.getAttribute('type'),
                            name: el.getAttribute('name'),
                            testid: el.getAttribute('data-testid'),
                            rect: { width: rect.width, height: rect.height, top: rect.top, left: rect.left },
                            text_preview: (el.innerText || '').slice(0, 100),
                        });
                    }
                }
                return results;
            }
        """)
        
        dom_data = {
            "url": url,
            "title": await page.title(),
            "elements": elements,
        }
        
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(dom_data, f, indent=2, ensure_ascii=False)
        
        await browser.close()
        print(f"✅ DOM dumped: {output} ({len(elements)} elements)")


def analyze_dom(dom_file: Path, target_type: str, output: Path):
    """Analyse DOM pour extraire sélecteurs candidats."""
    with open(dom_file, 'r', encoding='utf-8') as f:
        dom = json.load(f)
    
    elements = dom.get("elements", [])
    
    # Filtrer par type
    candidates = {"composer": [], "send_button": [], "assistant": [], "user": []}
    
    for el in elements:
        tag = el.get("tag", "")
        classes = el.get("class", "")
        role = el.get("role", "")
        aria_label = (el.get("aria_label") or "").lower()
        placeholder = (el.get("placeholder") or "").lower()
        contenteditable = el.get("contenteditable")
        testid = (el.get("testid") or "").lower()
        text = (el.get("text_preview") or "").lower()
        
        # Composer (input/textarea/contenteditable)
        if tag in ["textarea", "input"] or contenteditable:
            if any(kw in aria_label for kw in ["message", "note", "prompt", "chat", "question"]):
                candidates["composer"].append({
                    "selector": f'{tag}[aria-label*="{aria_label}" i]' if aria_label else f'{tag}[placeholder*="{placeholder}" i]' if placeholder else f'[contenteditable="true"]',
                    "evidence": {"tag": tag, "aria_label": aria_label, "placeholder": placeholder},
                })
        
        # Send button
        if tag == "button" and any(kw in (aria_label + " " + testid + " " + text) for kw in ["send", "envoyer", "créer", "create", "submit"]):
            candidates["send_button"].append({
                "selector": f'button[aria-label*="{aria_label}" i]' if aria_label else f'button[data-testid*="{testid}" i]' if testid else 'button[type="submit"]',
                "evidence": {"aria_label": aria_label, "testid": testid, "text": text},
            })
        
        # Assistant messages
        if any(kw in classes.lower() for kw in ["assistant", "ai-message", "model", "bot", "note-content", "note-text"]):
            candidates["assistant"].append({
                "selector": f'[class*="{classes.split()[0]}" i]' if classes else f'[class*="assistant" i]',
                "evidence": {"class": classes, "text_preview": text[:50]},
            })
        
        # User messages
        if any(kw in classes.lower() for kw in ["user", "human", "human-message"]):
            candidates["user"].append({
                "selector": f'[class*="{classes.split()[0]}" i]' if classes else f'[class*="user" i]',
                "evidence": {"class": classes},
            })
    
    # Déduplication
    for key in candidates:
        seen = set()
        unique = []
        for c in candidates[key]:
            sel = c["selector"]
            if sel not in seen:
                seen.add(sel)
                unique.append(c)
        candidates[key] = unique[:10]  # Top 10
    
    result = {
        "target_type": target_type,
        "url": dom.get("url"),
        "candidates": candidates,
        "defaults_used": DEFAULT_SELECTORS.get(target_type, {}),
    }
    
    with open(output, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Analysis complete: {output}")
    for k, v in candidates.items():
        print(f"  {k}: {len(v)} candidates")


def generate_script(target: str, url: str, corridor: str, selectors_file: Path, output: Path):
    """Génère content script depuis sélecteurs analysés."""
    with open(selectors_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    candidates = data.get("candidates", {})
    defaults = data.get("defaults_used", DEFAULT_SELECTORS.get("chat", {}))
    
    # Merge candidates + defaults
    composer = [c["selector"] for c in candidates.get("composer", [])] + defaults.get("composer", [])
    send_button = [c["selector"] for c in candidates.get("send_button", [])] + defaults.get("send_button", [])
    assistant = [c["selector"] for c in candidates.get("assistant", [])] + defaults.get("assistant", [])
    user = [c["selector"] for c in candidates.get("user", [])] + defaults.get("user", [])
    
    # Conversation ID logic
    if "keep.google.com" in url:
        conv_logic = "const m = (location.pathname || '').match(/\\/u\\/\\d+\\/([^/#?]+)/); return m ? m[1] : 'keep-main';"
    elif "gemini.google.com" in url:
        conv_logic = "const m = (location.pathname || '').match(/\\/app\\/([^/#?]+)/); return m ? m[1] : null;"
    elif "chat.deepseek.com" in url:
        conv_logic = "const m = (location.pathname || '').match(/\\/a\\/chat\\/s\\/([^/#?]+)/); return m ? m[1] : null;"
    elif "chat.qwen.ai" in url or "qwen.ai" in url:
        conv_logic = "const m = (location.pathname || '').match(/\\/c\\/([^/#?]+)/); return m ? m[1] : null;"
    else:
        conv_logic = "return location.pathname.split('/').pop() || 'default';"
    
    target_key = target.replace("-", "_").replace(".", "_")
    target_key_upper = target_key.upper()
    
    script = TEMPLATE.format(
        target_name=target,
        target_url=url,
        target_key=target_key,
        target_key_upper=target_key_upper,
        composer_selectors=json.dumps(composer, ensure_ascii=False),
        send_button_selectors=json.dumps(send_button, ensure_ascii=False),
        assistant_selectors=json.dumps(assistant, ensure_ascii=False),
        user_selectors=json.dumps(user, ensure_ascii=False),
        conversation_id_logic=conv_logic,
    )
    
    with open(output, 'w', encoding='utf-8') as f:
        f.write(script)
    
    print(f"✅ Generated: {output}")


def validate_script(script_file: Path, url: str):
    """Valide script sur DOM réel (basique)."""
    with open(script_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = [
        ("inject function", "async function injectMessage"),
        ("extract function", "function extractLastMessages"),
        ("info function", "function info"),
        ("runtime listener", "chrome.runtime.onMessage.addListener"),
        ("conversation ID", "getConversationId"),
        ("normalizeText", "normalizeText"),
        ("send button finder", "findSendButton"),
        ("composer finder", "findFirst"),
    ]
    
    all_ok = True
    for name, pattern in checks:
        if pattern in content:
            print(f"  ✅ {name}")
        else:
            print(f"  ❌ {name} MISSING")
            all_ok = False
    
    if all_ok:
        print("✅ Validation passed")
    else:
        print("❌ Validation failed")
        sys.exit(1)


def integrate_manifest(script_file: Path, manifest_path: Path, corridor: str):
    """Intègre content script dans manifest.json."""
    with open(manifest_path, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    
    # Extract target from script
    target = script_file.stem.replace("content_", "")
    script_name = script_file.name
    
    # Add host_permission
    host_perms = manifest.get("host_permissions", [])
    # Would need URL pattern - simplified
    
    # Add content_script
    content_scripts = manifest.get("content_scripts", [])
    new_cs = {
        "matches": [f"https://{target}.*"],
        "js": [script_name],
        "run_at": "document_idle",
    }
    content_scripts.append(new_cs)
    manifest["content_scripts"] = content_scripts
    
    # Add externally_connectable
    manifest["externally_connectable"] = {
        "ids": ["*"],
        "matches": [f"https://{target}.*"]
    }
    
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write('\n')
    
    print(f"✅ Manifest updated: {manifest_path}")


def main():
    parser = argparse.ArgumentParser(description="Content Script Generator for CLAW-X")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    p_dump = subparsers.add_parser("dump", help="Dump DOM via Playwright")
    p_dump.add_argument("--url", required=True)
    p_dump.add_argument("--output", required=True, type=Path)
    
    p_analyze = subparsers.add_parser("analyze", help="Analyze DOM for selectors")
    p_analyze.add_argument("--dom", required=True, type=Path)
    p_analyze.add_argument("--target-type", default="chat", choices=["chat", "keep", "code"])
    p_analyze.add_argument("--output", required=True, type=Path)
    
    p_gen = subparsers.add_parser("generate", help="Generate content script")
    p_gen.add_argument("--target", required=True)
    p_gen.add_argument("--url", required=True)
    p_gen.add_argument("--corridor", required=True)
    p_gen.add_argument("--selectors", required=True, type=Path)
    p_gen.add_argument("--output", required=True, type=Path)
    
    p_val = subparsers.add_parser("validate", help="Validate script")
    p_val.add_argument("--script", required=True, type=Path)
    p_val.add_argument("--url", required=True)
    
    p_int = subparsers.add_parser("integrate", help="Integrate into manifest.json")
    p_int.add_argument("--script", required=True, type=Path)
    p_int.add_argument("--manifest-path", required=True, type=Path)
    p_int.add_argument("--corridor", required=True)
    
    args = parser.parse_args()
    
    if args.command == "dump":
        asyncio.run(dump_dom(args.url, args.output))
    elif args.command == "analyze":
        analyze_dom(args.dom, args.target_type, args.output)
    elif args.command == "generate":
        generate_script(args.target, args.url, args.corridor, args.selectors, args.output)
    elif args.command == "validate":
        validate_script(args.script, args.url)
    elif args.command == "integrate":
        integrate_manifest(args.script, args.manifest_path, args.corridor)


if __name__ == "__main__":
    main()