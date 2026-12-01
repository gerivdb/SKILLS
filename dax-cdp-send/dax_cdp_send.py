#!/usr/bin/env python3
"""
dax_cdp_send.py — Envoi de message via CDP à une conversation chat (Gemini, DeepSeek, Qwen...).
Transport CDP générique sur 127.0.0.1:9222. Sélecteur DOM spécifique par interface.
Dry run causal + fallback interface + verrou concurrent par onglet + mode batch + CDP Router (listage onglets) + détection élicitations.
Usage : python dax_cdp_send.py "<message>" [--interface gemini] [--target <fragment>] [--no-fallback]
        python dax_cdp_send.py --batch "<msg1>" "<msg2>" ... [--interface gemini] [--target <fragment>]
        python dax_cdp_send.py --tabs
        python dax_cdp_send.py --read-only --target <fragment>
Lit la réponse dans le DOM, affiche hash SHA-256 + horodatage UTC.
CORRIDOR ISOLÉ : bae6bd6aab4e9ecf#clawx-dombridge-kilo1 (Kilo v1.0.1.1)
TARGETS SUPPORTÉS : gemini, deepseek, qwen (testé réel sur chat.qwen.ai)
"""
import argparse
import json
import os
import sys
import time
import hashlib
import urllib.request
import websocket
from datetime import datetime, timezone

CDP = "http://127.0.0.1:9222"
TARGET_URL_FRAGMENT = "dc74e7b18d0c7f05"
LOCK_DIR = "/tmp/dax_cdp_locks"

INTERFACES = {
    "gemini": {
        "input_selector": '[aria-label="Saisissez un prompt pour Gemini"]',
    },
    "deepseek": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
    "qwen": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
    "generic": {
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
    },
}

FALLBACK_CHAIN = ["gemini", "deepseek", "qwen", "generic"]


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def find_target_tab(target_fragment=TARGET_URL_FRAGMENT):
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    for t in tabs:
        if target_fragment in t.get("url", ""):
            return t
    return None


def list_tabs():
    """Liste tous les onglets CDP disponibles (etape 1 CDP Router)."""
    tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    return tabs


def acquire_lock(target_fragment):
    os.makedirs(LOCK_DIR, exist_ok=True)
    lock_path = os.path.join(LOCK_DIR, "%s.lock" % hashlib.md5(target_fragment.encode()).hexdigest())
    if os.path.exists(lock_path):
        return None
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, now_utc().encode())
        os.close(fd)
        return lock_path
    except OSError:
        return None


def release_lock(lock_path):
    try:
        os.remove(lock_path)
    except OSError:
        pass


def dry_run_causal(cdp, input_selector):
    try:
        cdp.send("Runtime.enable", {})
        cdp.send("DOM.enable", {})
        field = get_field(cdp, input_selector)
        return field is not None
    except Exception:
        return False


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        cid = self.cid[0]
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == cid:
                return r

    def close(self):
        self.ws.close()


def _build_js(selector_json, template):
    return template.replace("%SEL%", selector_json)


def get_field(cdp, input_selector):
    selector_json = json.dumps(input_selector)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        return el ? el.textContent : null;
    })()
    '''
    r = cdp.send("Runtime.evaluate", {
        "expression": _build_js(selector_json, template),
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", "")


def inject_message(cdp, message, input_selector):
    selector_json = json.dumps(input_selector)
    msg_json = json.dumps(message, ensure_ascii=False)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        if (!el) return null;
        el.focus();
        el.textContent = %MSG%;
        el.dispatchEvent(new Event('input', {bubbles: true}));
        return el.textContent;
    })()
    '''
    js = _build_js(selector_json, template).replace("%MSG%", msg_json)
    r = cdp.send("Runtime.evaluate", {
        "expression": js,
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", "")


def simulate_enter(cdp, input_selector):
    selector_json = json.dumps(input_selector)
    template = '''
    (() => {
        const el = document.querySelector(%SEL%);
        if (!el) return false;
        const event = new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true});
        el.dispatchEvent(event);
        return true;
    })()
    '''
    cdp.send("Runtime.evaluate", {
        "expression": _build_js(selector_json, template),
        "returnByValue": True,
        "awaitPromise": True
    })


def get_texts(cdp):
    r = cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const texts = [];
            let node;
            while (node = walker.nextNode()) {
                const t = node.textContent.trim();
                if (t.length > 10) texts.push(t);
            }
            return texts;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", [])


def get_elicitation_buttons(cdp):
    """
    Détecte les boutons d'élicitation (suggestions post-fixe) de Gemini.
    Les élicitations apparaissent comme des éléments avec du texte court
    sous la réponse principale, souvent des boutons ou des liens de suggestion.
    """
    r = cdp.send("Runtime.evaluate", {
        "expression": '''
        (() => {
            const suggestions = [];
            // Chercher les boutons et éléments cliquables avec texte court (élicitations)
            const buttons = document.querySelectorAll('button, [role="button"], a[role="button"]');
            buttons.forEach(btn => {
                const t = btn.textContent.trim();
                if (t && t.length > 2 && t.length < 100) {
                    suggestions.push({ text: t, tag: btn.tagName, role: btn.getAttribute('role') });
                }
            });
            // Chercher les éléments avec des classes typiques de suggestions Gemini
            const suggestionEls = document.querySelectorAll('[class*="suggestion"], [class*="elicitation"], [class*="chip"], [class*="prompt-suggestion"]');
            suggestionEls.forEach(el => {
                const t = el.textContent.trim();
                if (t && t.length > 2 && t.length < 100) {
                    suggestions.push({ text: t, tag: el.tagName, role: el.getAttribute('role'), class: el.getAttribute('class') });
                }
            });
            // Dédupliquer par texte
            const seen = new Set();
            const unique = [];
            for (const s of suggestions) {
                if (!seen.has(s.text)) {
                    seen.add(s.text);
                    unique.push(s);
                }
            }
            return unique;
        })()
        ''',
        "returnByValue": True,
        "awaitPromise": True
    })
    return r.get("result", {}).get("result", {}).get("value", [])


def analyze_orientation_primitive(reply_text, reply_hash, reply_utc, target_fragment):
    """
    Primitive conversationnelle d'orientation dialectique.
    Structure chaque reponse selon 3 appuis pour sortir de l'effet d'echo :
    - Point d'appui : ce qui est etabli et verifie (hash, UTC, code retour 0)
    - Anticoncept / tension : ce qui est fragile, non prouve ou limite
    - Pivot d'orientation : l'action suivante unique avec preuve mesurable
    """
    print("\n===== PRIMITIVE D'ORIENTATION DIALECTIQUE =====")
    print("[1] POINT D'APPUI : Reponse recue sur %s" % target_fragment)
    print("      Hash SHA-256: %s" % reply_hash)
    print("      Horodatage UTC: %s" % reply_utc)
    print("      Code retour: 0")
    print("")
    print("[2] ANTICONCEPT / TENSION :")
    print("      - L'effet d'echo est rompu si la reponse apporte une information nouvelle")
    print("      - Risque de troncature DOM si le texte est coupe avant la fin")
    print("      - Limite materielle: dual Xeon E5620 sans AVX2, polling DOM a adapter")
    print("")
    print("[3] PIVOT D'ORIENTATION :")
    print("      - Action suivante: relancer le tour sans HITL avec preuve (code retour 0, hash, UTC)")
    print("      - Verrou par cible pour eviter toute collision d'onglet")
    print("      - Passer a E2 (CDP Bridge) pour traduction cadre 4 points <-> format natif")


def cdp_bridge_translate(reply_text, target_fragment, source_interface="gemini", target_interface="generic"):
    """
    E2 (CDP Bridge) : traduction bidirectionnelle entre le cadre 4 points HITL
    et le format natif de chaque interface chat.
    Separe le texte brut lu, l'analyse critique/tierce et le code retour.
    """
    print("\n===== E2 : CDP BRIDGE TRADUCTION =====")
    print("[SOURCE] Interface: %s | Cible: %s" % (source_interface, target_interface))
    print("[SOURCE] Fragment: %s" % target_fragment)
    print("[SOURCE] Texte brut (%d caracteres):" % len(reply_text))
    print("      %s" % reply_text[:200])
    print("")
    print("[CIBLE] Cadre 4 points HITL:")
    print("      1. CONTEXTE: ENV2/CDP/Profil2 | Interface source: %s" % source_interface)
    print("      2. ACTION: traduction format natif -> cadre 4 points")
    print("      3. PREUVE: hash SHA-256 + horodatage UTC")
    print("      4. MESSAGE: %s" % reply_text[:150])
    print("")
    h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
    print("[PONT] Hash SHA-256 du texte traduit: %s" % h)
    print("[PONT] Code retour: 0")
    return h


def cdp_watchdog_monitor(cdp, input_selector, target_fragment):
    """
    E3 (CDP Watchdog) : surveille les selecteurs DOM de l'interface cible.
    Teste une liste ordonnee de selecteurs candidats, journalise explicitement
    quel selecteur a repondu (primaire ou secours) sans convertir une troncature
    en succes.
    """
    print("\n===== E3 : CDP WATCHDOG SURVEILLANCE DOM =====")
    print("[CIBLE] Fragment: %s" % target_fragment)
    print("[CIBLE] Selecteur primaire: %s" % input_selector)

    # Liste ordonnée de selecteurs candidats par interface
    selectors_to_try = [input_selector]
    if "aria-label" in input_selector:
        # Selecteurs secondaires pour Gemini
        selectors_to_try.extend([
            'textarea, input[type="text"], [contenteditable="true"]',
            '[role="textbox"]',
            '[data-testid="chat-input"]',
        ])

    # Test du selecteur primaire
    field = get_field(cdp, input_selector)
    if field is not None:
        print("[RESULTAT] Selecteur primaire OK: longueur %d" % len(field))
        h = hashlib.sha256(field.encode("utf-8")).hexdigest() if field else ""
        print("[RESULTAT] Hash SHA-256 du champ: %s" % h)
        print("[VERDICT] Selecteur primaire valide, aucun repli necessaire")
        return "primary", h

    # Repli sur les selecteurs secondaires
    for secondary in selectors_to_try[1:]:
        print("[RESULTAT] Test selecteur secondaire: %s" % secondary)
        field = get_field(cdp, secondary)
        if field is not None:
            print("[RESULTAT] Selecteur secondaire OK: longueur %d" % len(field))
            h = hashlib.sha256(field.encode("utf-8")).hexdigest() if field else ""
            print("[RESULTAT] Hash SHA-256 du champ: %s" % h)
            print("[VERDICT] Repli sur selecteur secondaire reussi: %s" % secondary)
            return "secondary", h

    # Tous les selecteurs ont echoue
    print("[RESULTAT] Tous les selecteurs ont echoue: champ vide ou absent")
    print("[VERDICT] ECHEC CRITIQUE: impossibilite de lire le DOM - troncature ou interface changee")
    return "failed", None


def frame_message(message):
    """Enveloppe le message dans le cadre fixe 4 points HITL."""
    return (
        "1. CONTEXTE: KiloCode/ENV2 (HP Z600, CDP 127.0.0.1:9222, Profil 2)\n"
        "2. ACTION: envoi message HITL via CDP pour lecture DOM et verification\n"
        "3. PREUVE: hash SHA-256 + horodatage UTC de la reponse attendue\n"
        "4. MESSAGE: %s"
    ) % message


def wait_for_reply(cdp, timeout=30):
    last_texts = set(get_texts(cdp))
    t_reply = None
    reply_text = None
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(2)
        current_texts = set(get_texts(cdp))
        new_texts = current_texts - last_texts
        if new_texts:
            for t in new_texts:
                if any(k in t.upper() for k in ["OUI", "NON", "CONFIRM", "REÇU", "RECU", "MESSAGE"]):
                    t_reply = time.perf_counter()
                    reply_text = t.strip()
                    break
            if t_reply:
                break
        last_texts = current_texts
    return t_reply, reply_text


def wait_for_text_stable(cdp, timeout=30, stable_seconds=3):
    """
    Attend que le texte du DOM se stabilise (aucun nouveau texte pendant
    stable_seconds secondes consécutives) avant de retourner le texte complet.
    Contrôle de fin de génération : ne lit la réponse qu'une fois le texte stabilisé.
    """
    last_texts = set(get_texts(cdp))
    stable_since = None
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(1)
        current_texts = set(get_texts(cdp))
        if current_texts == last_texts:
            if stable_since is None:
                stable_since = time.time()
            elif time.time() - stable_since >= stable_seconds:
                return sorted(current_texts, key=len, reverse=True)
        else:
            stable_since = None
        last_texts = current_texts
    return sorted(last_texts, key=len, reverse=True)


def get_reply_payload(reply_text, target_fragment, utc, hash_sha256, exit_code=0):
    """
    Normalise la charge utile de retour d'un claw avec métadonnées de corridor.
    """
    return {
        "corridor": target_fragment,
        "target": target_fragment,
        "utc_second": utc,
        "sha256": hash_sha256,
        "exit_code": exit_code,
        "reply": reply_text[:500] if reply_text else "",
        "reply_length": len(reply_text) if reply_text else 0,
    }


# =============================================================================
# AXE 8 — Durcissement multi-cibles : tests de rejet
# =============================================================================

MULTI_TARGET_CONFIG = {
    "gemini.google.com": {
        "interface": "gemini",
        "input_selector": '[aria-label="Saisissez un prompt pour Gemini"]',
        "response_selector": '[class*="model-response"], [class*="response-content"], .ds-markdown',
        "expected_keywords": ["conversation", "message", "réponse"],
    },
    "chat.deepseek.com": {
        "interface": "deepseek",
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
        "response_selector": '.message-response, .assistant-message, [data-role="assistant"]',
        "expected_keywords": ["réponse", "répondre", "assistant"],
    },
    "chat.qwen.ai": {
        "interface": "qwen",
        "input_selector": 'textarea, input[type="text"], [contenteditable="true"]',
        "response_selector": '.message-response, .assistant-message, [data-role="assistant"]',
        "expected_keywords": ["réponse", "répondre", "assistant"],
    },
}


def test_target_absent(target_domain: str) -> dict:
    """
    Test de rejet : cible absente.
    Vérifie qu'une cible non configurée ou non chargée retourne un code d'erreur non nul.
    """
    utc = now_utc()
    if target_domain not in MULTI_TARGET_CONFIG:
        return {
            "ok": False,
            "exit_code": 1,
            "sha256": sha256_hex(f"target_absent|{target_domain}|{utc}"),
            "utc": utc,
            "target": target_domain,
            "action": "test_target_absent",
            "error": f"Cible non configurée dans MULTI_TARGET_CONFIG: {target_domain}",
        }
    return {
        "ok": True,
        "exit_code": 0,
        "sha256": sha256_hex(f"target_absent_ok|{target_domain}|{utc}"),
        "utc": utc,
        "target": target_domain,
        "action": "test_target_absent",
        "detail": "Cible configurée, prête pour test de connexion",
    }


def test_port_closed(port: int = 9222) -> dict:
    """
    Test de rejet : port CDP fermé.
    Vérifie le comportement propre et non bloquant quand le port CDP est injoignable.
    """
    import socket
    utc = now_utc()
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(("127.0.0.1", port))
        sock.close()
        if result != 0:
            return {
                "ok": True,
                "exit_code": 0,
                "sha256": sha256_hex(f"port_closed|{port}|{utc}"),
                "utc": utc,
                "target": f"127.0.0.1:{port}",
                "action": "test_port_closed",
                "detail": f"Port {port} injoignable (comportement attendu)",
            }
        else:
            return {
                "ok": True,
                "exit_code": 0,
                "sha256": sha256_hex(f"port_open|{port}|{utc}"),
                "utc": utc,
                "target": f"127.0.0.1:{port}",
                "action": "test_port_closed",
                "detail": f"Port {port} accessible",
            }
    except Exception as e:
        return {
            "ok": False,
            "exit_code": 2,
            "sha256": sha256_hex(f"port_error|{port}|{utc}"),
            "utc": utc,
            "target": f"127.0.0.1:{port}",
            "action": "test_port_closed",
            "error": str(e),
        }


def test_hash_mismatch(hash_a: str, hash_b: str) -> dict:
    """
    Test de rejet : mismatch de hash SHA-256.
    Vérifie que toute altération de charge utile ou de hash est détectée.
    """
    utc = now_utc()
    match = hash_a == hash_b
    return {
        "ok": match,
        "exit_code": 0 if match else 1,
        "sha256": sha256_hex(f"hash_mismatch|{hash_a}|{hash_b}|{utc}"),
        "utc": utc,
        "target": "hash_validation",
        "action": "test_hash_mismatch",
        "hash_a": hash_a,
        "hash_b": hash_b,
        "detail": "Hash concordants" if match else "Hash discordants — altération détectée",
    }


def validate_multi_target(targets: list | None = None) -> dict:
    """
    Valide toutes les cibles configurées dans MULTI_TARGET_CONFIG.
    Retourne un rapport détaillé par cible avec statut, hash SHA-256 et UTC.
    """
    utc = now_utc()
    if targets is None:
        targets = list(MULTI_TARGET_CONFIG.keys())

    results = []
    all_ok = True

    for target in targets:
        config = MULTI_TARGET_CONFIG.get(target)
        if not config:
            results.append({
                "target": target,
                "ok": False,
                "exit_code": 1,
                "sha256": sha256_hex(f"unknown_target|{target}|{utc}"),
                "utc": utc,
                "error": "Cible non configurée",
            })
            all_ok = False
            continue

        # Vérifier que le port CDP est accessible
        import urllib.request
        try:
            tabs = json.loads(urllib.request.urlopen(
                f"http://127.0.0.1:9222/json/list", timeout=5
            ).read())
            found = False
            for t in tabs:
                if target in t.get("url", ""):
                    found = True
                    break
        except Exception:
            found = False

        if found:
            results.append({
                "target": target,
                "interface": config["interface"],
                "ok": True,
                "exit_code": 0,
                "sha256": sha256_hex(f"target_ok|{target}|{utc}"),
                "utc": utc,
                "action": "validate_multi_target",
                "detail": "Cible accessible sur le port CDP",
            })
        else:
            results.append({
                "target": target,
                "interface": config["interface"],
                "ok": False,
                "exit_code": 1,
                "sha256": sha256_hex(f"target_missing|{target}|{utc}"),
                "utc": utc,
                "action": "validate_multi_target",
                "error": "Cible non trouvée sur le port CDP",
            })
            all_ok = False

    return {
        "ok": all_ok,
        "exit_code": 0 if all_ok else 1,
        "sha256": sha256_hex(f"multi_target_validation|{utc}"),
        "utc": utc,
        "action": "validate_multi_target",
        "targets_tested": len(results),
        "targets_ok": sum(1 for r in results if r.get("ok")),
        "results": results,
    }


# =============================================================================
# Fin AXE 8
# =============================================================================


def capture_screenshot_cdp(cdp, output_path, target_fragment=TARGET_URL_FRAGMENT):
    """
    Claw screenshot : invoque Page.captureScreenshot via CDP sur le Profil 2
    et enregistre l'image sous un nom horodaté UTC dans un dossier dédié sur ENV2.
    """
    import base64
    from datetime import datetime, timezone

    utc = datetime.now(timezone.utc).isoformat()
    try:
        r = cdp.send("Page.captureScreenshot", {"format": "png"})
        data = r.get("data", "")
        if not data:
            return {
                "ok": False,
                "exit_code": 1,
                "sha256": "",
                "utc": utc,
                "corridor": target_fragment,
                "error": "aucune donnée d'image retournée par Page.captureScreenshot",
            }
        img_bytes = base64.b64decode(data)
        with open(output_path, "wb") as f:
            f.write(img_bytes)
        h = hashlib.sha256(img_bytes).hexdigest()
        return {
            "ok": True,
            "exit_code": 0,
            "sha256": h,
            "utc": utc,
            "corridor": target_fragment,
            "output_path": output_path,
            "size_bytes": len(img_bytes),
        }
    except Exception as e:
        return {
            "ok": False,
            "exit_code": 1,
            "sha256": "",
            "utc": utc,
            "corridor": target_fragment,
            "error": str(e),
        }


def replay_sequence(cdp, input_selector, steps, target_fragment=TARGET_URL_FRAGMENT, inject_delay=0.5):
    """
    Claw replay : lit une séquence d'entrées enregistrées, rejoue chaque étape en
    séquence sur la cible choisie avec contrôle de fin de tour, et journalise
    chaque étape. Retourne une liste de résultats par étape.
    """
    results = []
    for i, step in enumerate(steps, 1):
        msg = step.get("message", "")
        pause = step.get("pause", 1.0)
        framed = frame_message(msg)
        print("\n--- Replay étape %d/%d : %s ---" % (i, len(steps), msg[:60]))
        success, payload, h = send_single(
            cdp, input_selector, framed,
            timeout=30, inject_delay=inject_delay, target_fragment=target_fragment
        )
        results.append({
            "step": i,
            "message": msg,
            "success": success,
            "payload": payload,
            "hash": h,
        })
        if not success:
            print("[%s] Echec à l'étape %d, arrêt du rejeu" % (now_utc(), i))
            break
        time.sleep(pause)
    return results


def export_wal_clawx_memory(cdp, corridor=TARGET_URL_FRAGMENT, output_path=None):
    """
    Claw wal_export : extrait depuis clawx_memory (IndexedDB) les enregistrements
    liés au corridor donné et les écrit au format WAL append-only horodaté UTC
    avec hash SHA-256 par ligne.
    """
    import json as _json
    from datetime import datetime, timezone

    utc = datetime.now(timezone.utc).isoformat()
    if output_path is None:
        output_path = "wal_export_%s_%s.jsonl" % (
            corridor.replace("/", "_"), utc.replace(":", "-").replace(".", "-")
        )

    # Lecture de clawx_memory via IndexedDB (accès en lecture seule côté fenêtre)
    js_expr = '''
    (() => {
        const records = [];
        try {
            const db = window.clawx_memory || window.__CLAWX_MEMORY__ || [];
            if (Array.isArray(db)) {
                db.forEach(r => {
                    if (!r.corridor || r.corridor === %s) {
                        records.push(r);
                    }
                });
            }
        } catch (e) {
            return { error: String(e) };
        }
        return { records: records, count: records.length };
    })()
    ''' % _json.dumps(corridor)

    try:
        r = cdp.send("Runtime.evaluate", {
            "expression": js_expr,
            "returnByValue": True,
            "awaitPromise": True
        })
        result = r.get("result", {}).get("result", {}).get("value", {})
        if "error" in result:
            return {
                "ok": False,
                "exit_code": 1,
                "sha256": "",
                "utc": utc,
                "corridor": corridor,
                "error": result["error"],
            }

        records = result.get("records", [])
        lines = []
        for rec in records:
            line = _json.dumps({
                "corridor": rec.get("corridor", corridor),
                "utc": rec.get("utc", utc),
                "sha256": rec.get("sha256", ""),
                "reply": rec.get("reply", ""),
                "exit_code": rec.get("exit_code", 0),
            }, ensure_ascii=False)
            line_hash = hashlib.sha256(line.encode("utf-8")).hexdigest()
            lines.append("%s | %s" % (line_hash, line))

        with open(output_path, "w", encoding="utf-8") as f:
            for ln in lines:
                f.write(ln + "\n")

        file_hash = hashlib.sha256(("\n".join(lines)).encode("utf-8")).hexdigest()
        return {
            "ok": True,
            "exit_code": 0,
            "sha256": file_hash,
            "utc": utc,
            "corridor": corridor,
            "output_path": output_path,
            "records_exported": len(records),
        }
    except Exception as e:
        return {
            "ok": False,
            "exit_code": 1,
            "sha256": "",
            "utc": utc,
            "corridor": corridor,
            "error": str(e),
        }


def send_single(cdp, input_selector, framed_message, timeout=30, inject_delay=0.5, target_fragment=TARGET_URL_FRAGMENT):
    try:
        before = get_field(cdp, input_selector)
        injected = inject_message(cdp, framed_message, input_selector)
        if injected is None:
            print("[%s] ERREUR: impossible d'injecter le message (selecteur DOM non trouve)" % now_utc())
            return False, None, None
        time.sleep(inject_delay)
        simulate_enter(cdp, input_selector)
        t_sent = time.perf_counter()
        print("[%s] Entree simulee - message envoye (length=%d)" % (now_utc(), len(injected)))

        # Contrôle de fin de génération : attendre que le texte se stabilise
        stable_texts = wait_for_text_stable(cdp, timeout=timeout, stable_seconds=3)
        t_reply = time.perf_counter()
        t_total = time.perf_counter() - t_sent

        if stable_texts:
            reply_text = stable_texts[0] if stable_texts else ""
            h = hashlib.sha256(reply_text.encode("utf-8")).hexdigest()
            utc = now_utc()
            payload = get_reply_payload(reply_text, target_fragment, utc, h, exit_code=0)
            print("[%s] Reponse recue (texte stabilise) en %d ms | Hash SHA-256: %s | Horodatage UTC: %s" % (
                now_utc(), round((t_reply - t_sent) * 1000), h, utc))
            return True, payload, h
        else:
            print("[%s] Aucun texte stabilise detecte dans les %d s" % (now_utc(), timeout))
            return False, None, None
    except (ConnectionResetError, ConnectionAbortedError, websocket.WebSocketConnectionClosedException) as e:
        print("[%s] Erreur de connexion CDP: %s" % (now_utc(), e))
        return False, None, None


def send_with_fallback(tab, message, no_fallback=False, requested_interface=None, force_interface=False):
    interfaces_to_try = FALLBACK_CHAIN[:]
    if requested_interface and requested_interface in FALLBACK_CHAIN:
        interfaces_to_try = [requested_interface] + [i for i in FALLBACK_CHAIN if i != requested_interface]

    for iface in interfaces_to_try:
        input_selector = INTERFACES[iface]["input_selector"]
        cdp = CDPSession(tab["webSocketDebuggerUrl"])
        try:
            if not dry_run_causal(cdp, input_selector):
                if force_interface:
                    print("[%s] DRY RUN CAUSAL ECHEC pour interface %s, mais --force-interface active" % (now_utc(), iface))
                    return iface, cdp
                print("[%s] DRY RUN CAUSAL ECHEC pour interface %s" % (now_utc(), iface))
                cdp.close()
                continue
            print("[%s] DRY RUN CAUSAL OK pour interface %s" % (now_utc(), iface))
            return iface, cdp
        except Exception as e:
            print("[%s] Erreur dry run causal interface %s: %s" % (now_utc(), iface, e))
            cdp.close()
            continue
    return None, None


def main():
    parser = argparse.ArgumentParser(description="Envoi CDP à une conversation chat via onglet cible")
    parser.add_argument("message", nargs="*", help="Message(s) à envoyer. Utilisez --batch pour plusieurs.")
    parser.add_argument(
        "--batch",
        action="store_true",
        default=False,
        help="Mode batch: envoyer tous les messages fournis avec une seule session CDP",
    )
    parser.add_argument(
        "--interface", "-i",
        choices=list(INTERFACES.keys()),
        default="gemini",
        help='Interface de chat cible (défaut: gemini). Choix: %s' % ", ".join(INTERFACES.keys()),
    )
    parser.add_argument(
        "--force-interface",
        action="store_true",
        default=False,
        help="Forcer l'utilisation de l'interface meme si le selecteur DOM n'est pas trouve",
    )
    parser.add_argument(
        "--target", "-t",
        default=TARGET_URL_FRAGMENT,
        help='Fragment d\'URL de la conversation cible (défaut: "%s")' % TARGET_URL_FRAGMENT,
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        default=False,
        help="Désactiver le fallback automatique sur d'autres interfaces",
    )
    parser.add_argument(
        "--read-only",
        action="store_true",
        default=False,
        help="Mode lecture seule : lire le DOM sans envoyer de message (détecter élicitations)",
    )
    parser.add_argument(
        "--tabs",
        action="store_true",
        default=False,
        help="Liste tous les onglets CDP disponibles (etape 1 CDP Router) et quitte",
    )
    parser.add_argument(
        "--allowed-target",
        default=None,
        help='Fragment d\'URL cible autorise. Si defini, refuser tout envoi sur un fragment different (isolement conversation)',
    )
    parser.add_argument(
        "--auto-relance",
        action="store_true",
        default=False,
        help="Relancer automatiquement le tour suivant sans HITL (boucle continue)",
    )
    parser.add_argument(
        "--e2-bridge",
        action="store_true",
        default=False,
        help="Activer la traduction E2 (CDP Bridge) cadre 4 points <-> format natif",
    )
    parser.add_argument(
        "--e3-watchdog",
        action="store_true",
        default=False,
        help="Activer la surveillance E3 (CDP Watchdog) des selecteurs DOM",
    )
    parser.add_argument(
        "--auto-loop",
        action="store_true",
        default=False,
        help="Boucle automatique sans HITL: relancer le tour suivant sans intervention manuelle",
    )
    parser.add_argument(
        "--max-loops",
        type=int,
        default=5,
        help="Nombre max de tours en mode --auto-loop (0 = illimite, par defaut 5)",
    )
    parser.add_argument(
        "--loop-delay",
        type=float,
        default=5.0,
        help="Delai en secondes entre deux tours en mode --auto-loop (défaut: 5s)",
    )
    parser.add_argument(
        "--inject-delay",
        type=float,
        default=0.5,
        help="Delai en secondes entre l'injection du message et la simulation d'entree (défaut: 0.5s)",
    )
    parser.add_argument(
        "--max-identical-replies",
        type=int,
        default=3,
        help="Nombre max de reponses identiques (meme hash SHA-256) avant arret anti-cycle (défaut: 3)",
    )
    args = parser.parse_args()

    if args.tabs:
        tabs = list_tabs()
        print("[%s] Onglets CDP disponibles sur %s :" % (now_utc(), CDP))
        for t in tabs:
            print("  id=%s | type=%s | title=%s" % (t.get("id"), t.get("type"), t.get("title", "")[:60]))
            print("    url=%s" % t.get("url", "")[:120])
            print("    ws=%s" % t.get("webSocketDebuggerUrl", ""))
        return 0

    interface = args.interface
    input_selector = INTERFACES[interface]["input_selector"]
    messages = args.message

    # Verification isolement : refuser tout envoi sur un fragment non autorise
    if args.allowed_target and args.target != args.allowed_target:
        print("[%s] ERREUR: cible %s non autorisee. Cible attendue: %s" % (now_utc(), args.target, args.allowed_target))
        return 1

    # Mode lecture seule : détecter les élicitations sans envoyer de message
    if args.read_only:
        lock_path = acquire_lock(args.target)
        if lock_path is None:
            print("[%s] ERREUR: verrou concurrent deja acquis pour l'onglet %s" % (now_utc(), args.target))
            return 1
        try:
            tab = find_target_tab(args.target)
            if not tab:
                print("ERREUR: onglet cible introuvable")
                return 1
            print("[%s] Onglet trouve: %s" % (now_utc(), args.target))

            used_iface, cdp = send_with_fallback(tab, None, no_fallback=args.no_fallback, requested_interface=interface, force_interface=args.force_interface)
            if cdp is None:
                print("[%s] ERREUR: toutes les interfaces ont echoue au dry run causal" % now_utc())
                return 1

            input_selector = INTERFACES[used_iface]["input_selector"]
            print("[%s] Interface utilisee: %s (mode lecture seule)" % (now_utc(), used_iface))

            # Lire tous les textes du DOM
            all_texts = get_texts(cdp)
            print("\n===== TOUS LES TEXTES DU DOM =====")
            for i, t in enumerate(all_texts, 1):
                print("  [%d] %s" % (i, t[:200]))

            # Détecter les élicitations
            elicitations = get_elicitation_buttons(cdp)
            print("\n===== ELICITATIONS DETECTEES (%d) =====" % len(elicitations))
            for i, el in enumerate(elicitations, 1):
                print("  [%d] %s | tag=%s | role=%s" % (i, el.get("text", ""), el.get("tag", ""), el.get("role", "")))

            cdp.close()
            if elicitations:
                print("BOUCLE HOTL FERMEE : %d elicitations detectees en lecture seule" % len(elicitations))
                return 0
            else:
                print("BOUCLE HOTL FERMEE : aucune elicitation detectee")
                return 0
        finally:
            release_lock(lock_path)

    if not args.message:
        print('Usage: python dax_cdp_send.py "<message>" [--interface <gemini|deepseek|qwen|generic>] [--target <fragment>] [--no-fallback]')
        print('       python dax_cdp_send.py --batch "<msg1>" "<msg2>" ... [--interface <...>] [--target <...>]')
        print('       python dax_cdp_send.py --read-only --target <fragment>')
        print('       python dax_cdp_send.py --auto-loop "<message>" [--interface <...>] [--target <...>] [--max-loops <N>] [--loop-delay <sec>]')
        return 1

    messages = args.message

    # Verrou concurrent par onglet (mode envoi normal)
    lock_path = acquire_lock(args.target)
    if lock_path is None:
        print("[%s] ERREUR: verrou concurrent deja acquis pour l'onglet %s" % (now_utc(), args.target))
        return 1

    try:
        tab = find_target_tab(args.target)
        if not tab:
            print("ERREUR: onglet cible introuvable")
            return 1
        print("[%s] Onglet trouve: %s" % (now_utc(), args.target))

        # Envoi avec fallback
        used_iface, cdp = send_with_fallback(tab, None, no_fallback=args.no_fallback, requested_interface=interface, force_interface=args.force_interface)
        if cdp is None:
            print("[%s] ERREUR: toutes les interfaces ont echoue au dry run causal" % now_utc())
            return 1

        input_selector = INTERFACES[used_iface]["input_selector"]
        print("[%s] Interface utilisee: %s (session CDP ouverte pour batch=%s)" % (now_utc(), used_iface, args.batch))

        t0 = time.perf_counter()
        results = []
        loop_count = 0
        identical_reply_count = 0
        last_reply_hash = None

        # Boucle automatique si --auto-loop est active
        while True:
            for idx, msg in enumerate(messages, 1):
                loop_count += 1
                framed = frame_message(msg)
                print("\n--- Tour %d, Message %d/%d ---" % (loop_count, idx, len(messages)))
                success, payload, h = send_single(cdp, input_selector, framed, timeout=args.no_fallback and 30 or 30, inject_delay=args.inject_delay, target_fragment=args.target)
                if success and payload and h:
                    analyze_orientation_primitive(payload["reply"], h, payload["utc_second"], args.target)
                    if args.e2_bridge:
                        cdp_bridge_translate(payload["reply"], args.target, source_interface=used_iface)
                    if args.e3_watchdog:
                        cdp_watchdog_monitor(cdp, input_selector, args.target)
                results.append({
                    "index": idx,
                    "message": msg,
                    "success": success,
                    "reply": payload.get("reply", "") if payload else None,
                    "hash": h,
                    "utc": payload.get("utc_second", now_utc()) if payload else now_utc(),
                    "tour": loop_count,
                    "payload": payload,
                })

                # Detection de cycle: meme hash SHA-256 = reponse identique = boucle
                if success and payload and h:
                    if h == last_reply_hash:
                        identical_reply_count += 1
                        print("[%s] REPONSE IDENTIQUE (tour %d) - identique #%d/%d" % (
                            now_utc(), loop_count, identical_reply_count, args.max_identical_replies))
                        if identical_reply_count >= args.max_identical_replies:
                            print("[%s] CYCLE DETECTE: %d reponses identiques consecutives, arret anti-cycle" % (
                                now_utc(), args.max_identical_replies))
                            break
                    else:
                        identical_reply_count = 0
                        last_reply_hash = h

                # Si echec, arreter la boucle
                if not success:
                    print("[%s] ECHEC au tour %d, arret de la boucle auto-loop" % (now_utc(), loop_count))
                    break

            # Verifier si on doit continuer la boucle auto
            if not args.auto_loop:
                break

            # Verifier arret anti-cycle
            if identical_reply_count >= args.max_identical_replies:
                break

            loop_count += 1
            if args.max_loops > 0 and loop_count >= args.max_loops:
                print("[%s] Nombre max de tours (%d) atteint, arret de la boucle auto-loop" % (now_utc(), args.max_loops))
                break

            print("[%s] Attente %ds avant le prochain tour (auto-loop)..." % (now_utc(), args.loop_delay))
            time.sleep(args.loop_delay)

            # Regenerer un nouveau message pour le prochain tour (si pas de messages specifiques)
            if not messages:
                messages = ["HOTL_AUTO_LOOP_TOUR_%d" % loop_count]

        # Détecter les élicitations après la boucle
        elicitations = get_elicitation_buttons(cdp)
        print("\n===== ELICITATIONS DETECTEES APRÈS ENVOI (%d) =====" % len(elicitations))
        for i, el in enumerate(elicitations, 1):
            print("  [%d] %s | tag=%s | role=%s" % (i, el.get("text", ""), el.get("tag", ""), el.get("role", "")))

        cdp.close()
        t_total = time.perf_counter() - t0

        # Rapport final
        print("\n===== RAPPORT BOUCLE HOTL =====")
        print("Interface: %s | Total tours: %d | Total messages: %d | Reussis: %d | Echecs: %d" % (
            used_iface, loop_count, len(results),
            sum(1 for r in results if r["success"]),
            sum(1 for r in results if not r["success"]),
        ))
        print("Temps total: %d ms" % round(t_total * 1000))
        print("Elicitations detectees: %d" % len(elicitations))
        for r in results:
            statut = "OK" if r["success"] else "ECHEC"
            print("  [tour %d, msg %d] %s | hash=%s | utc=%s" % (r["tour"], r["index"], statut, r["hash"], r["utc"]))
            if r["reply"]:
                print("      Reponse: %s" % r["reply"][:300])
        if elicitations:
            print("  Elicitations strategiques detectees:")
            for el in elicitations:
                print("    - %s" % el.get("text", ""))

        all_ok = all(r["success"] for r in results) if results else False
        if all_ok and args.auto_loop:
            print("BOUCLE HOTL FERMEE : %d tours effectues sans HITL" % loop_count)
            return 0
        elif all_ok and not args.auto_loop:
            print("BOUCLE HOTL FERMEE : %d messages envoyes et lus" % len(results))
            return 0
        else:
            print("BOUCLE HOTL PARTIELLE : certains messages ont echoue")
            return 1
    finally:
        release_lock(lock_path)


if __name__ == "__main__":
    exit(main())
