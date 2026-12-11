#!/usr/bin/env python3
"""
extract_col_g.py — Extraction lecture seule de la colonne G (barre latérale gauche)
de l'interface chat playground Gemini (https://gemini.google.com/app) via CDP.

Contraintes :
- Lecture seule (pas d'envoi de message, pas de modification du DOM)
- Une seule passe d'extraction (pas de boucle infinie, pas de polling répété)
- Hash SHA-256 calculé côté ENV2 (Python), jamais par le LLM
- Timeout 30s max, arrêt si erreur
"""

import json
import sys
import hashlib
import argparse
from datetime import datetime, timezone
from pathlib import Path

import urllib.request
import websocket

CDP = "http://127.0.0.1:9222"
COL_G_LEFT_THRESHOLD = 0.35  # fraction de la largeur écran pour identifier la col_G
TIMEOUT_DEFAULT = 30


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def fail(msg, code=1):
    print(f"ERREUR [{now_utc()}] {msg}")
    sys.exit(code)


def list_tabs():
    try:
        return json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    except Exception as e:
        fail(f"Impossible de joindre le port CDP {CDP} : {e}")


def find_gemini_tab(tabs, target_id=None, fragment=None):
    for t in tabs:
        if t.get("type") != "page":
            continue
        url = t.get("url", "")
        if "gemini.google.com" not in url:
            continue
        # Si un target_id est spécifié, matcher l'id de cible CDP
        if target_id and t.get("id") != target_id:
            continue
        # Si un fragment est spécifié, matcher l'URL de la conversation
        if fragment and f"/app/{fragment}" not in url:
            continue
        return t
    return None


class CDPSession:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=30)
        self.cid = [0]

    def send(self, method, params={}):
        self.cid[0] += 1
        c = self.cid[0]
        self.ws.send(json.dumps({"id": c, "method": method, "params": params}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == c:
                return r

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def extract_col_g(cdp):
    """Extrait les éléments de la colonne G via une expression évaluée côté navigateur."""
    # Runtime.enable + DOM.enable
    cdp.send("Runtime.enable", {})
    cdp.send("DOM.enable", {})

    expression = r"""
    (() => {
        const results = [];
        const seen = new Set();

        // Sélecteur générique des liens de conversation dans la sidebar
        document.querySelectorAll('a[href*="/app/"]').forEach(el => {
            const rect = el.getBoundingClientRect();
            // Filtre col_G : uniquement la barre latérale gauche
            if (rect.left >= window.innerWidth * COL_G_LEFT_THRESHOLD_PLACEHOLDER) {
                return;
            }
            if (rect.width === 0 || rect.height === 0) {
                return;
            }

            const text = (el.textContent || "").trim();
            const aria = el.getAttribute("aria-label") || "";
            const href = el.getAttribute("href") || "";
            const role = el.getAttribute("role") || "";
            const cls = el.className || "";

            // Fragment d'URL après /app/
            let fragment = "";
            try {
                const u = new URL(href);
                const parts = u.pathname.split("/app/");
                if (parts.length > 1) {
                    fragment = parts[1];
                }
            } catch (e) {
                // href peut être relatif, on tente un split simple
                const m = href.match(/\/app\/([^\/?#]+)/);
                if (m) fragment = m[1];
            }

            const key = fragment || href || text;
            if (!key || seen.has(key)) {
                return;
            }
            seen.add(key);

            results.push({
                type: "link",
                tag: el.tagName,
                text: text.slice(0, 200),
                aria_label: aria.slice(0, 200),
                href: href.slice(0, 300),
                fragment: fragment,
                role: role,
                class: cls.slice(0, 200),
                pos_left: Math.round(rect.left),
                pos_top: Math.round(rect.top),
                pos_width: Math.round(rect.width),
                pos_height: Math.round(rect.height),
            });
        });

        // Trier par position (top, puis left) pour un ordre stable
        results.sort((a, b) => a.pos_top - b.pos_top || a.pos_left - b.pos_left);

        return {
            total: results.length,
            window_width: window.innerWidth,
            conversations: results,
        };
    })()
    """.replace("COL_G_LEFT_THRESHOLD_PLACEHOLDER", str(COL_G_LEFT_THRESHOLD))

    r = cdp.send("Runtime.evaluate", {
        "expression": expression,
        "returnByValue": True,
        "awaitPromise": True
    })

    value = r.get("result", {}).get("result", {}).get("value")
    if value is None:
        fail("L'évaluation CDP n'a retourné aucune valeur (DOM peut-être pas prêt)")
    return value


def compute_hash(entries):
    payload = json.dumps(entries, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_output(data, utc):
    conversations = data.get("conversations", [])
    hash_ensemble = compute_hash(conversations)

    out = {
        "utc_extraction": utc,
        "skill": "gemini-col-g-study",
        "intent_hash": "0xSKILL_GEMINI_COL_G_STUDY_20261201",
        "cdp_port": 9222,
        "profil": "Profil 2",
        "onglet_url": "https://gemini.google.com/app",
        "total_conversations": data.get("total", 0),
        "hash_ensemble": hash_ensemble,
        "col_g_threshold": COL_G_LEFT_THRESHOLD,
        "conversations": [],
    }

    for c in conversations:
        entry = {
            "conversation_id": c.get("fragment", ""),
            "titre": c.get("text", ""),
            "lien_complet": c.get("href", ""),
            "aria_label": c.get("aria_label", ""),
            "css_classe": c.get("class", ""),
            "role": c.get("role", ""),
            "pos_left": c.get("pos_left", 0),
            "pos_top": c.get("pos_top", 0),
            "pos_width": c.get("pos_width", 0),
            "pos_height": c.get("pos_height", 0),
            "hash_sha256": compute_hash([c]),
            "utc_extraction": utc,
        }
        out["conversations"].append(entry)

    return out


def write_yaml_like(obj, path):
    """Écriture simple YAML-compatible sans dépendance externe."""
    lines = []

    def emit(o, indent=0):
        pad = "  " * indent
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    lines.append(f"{pad}{k}:")
                    emit(v, indent + 1)
                elif isinstance(v, str):
                    # échapper les simples quotes
                    esc = v.replace("'", "''")
                    lines.append(f"{pad}{k}: '{esc}'")
                elif v is None:
                    lines.append(f"{pad}{k}: null")
                else:
                    lines.append(f"{pad}{k}: {v}")
        elif isinstance(o, list):
            for item in o:
                lines.append(f"{pad}- ")
                if isinstance(item, (dict, list)):
                    # ré-indenter le contenu de l'item
                    sub_lines = []
                    emit(item, indent + 1)
                    # décaler les lignes produites
                    # (simplification : on ré-émettrait proprement, mais pour la lisibilité on fait plat)
                    pass
                else:
                    esc = str(item).replace("'", "''")
                    lines[-1] = lines[-1] + f"'{esc}'"

    # Pour un YAML lisible, on ré-écrit manuellement la structure plate
    lines.clear()
    lines.append(f"utc_extraction: '{obj['utc_extraction']}'")
    lines.append(f"skill: '{obj['skill']}'")
    lines.append(f"intent_hash: '{obj['intent_hash']}'")
    lines.append(f"cdp_port: {obj['cdp_port']}")
    lines.append(f"profil: '{obj['profil']}'")
    lines.append(f"onglet_url: '{obj['onglet_url']}'")
    lines.append(f"total_conversations: {obj['total_conversations']}")
    lines.append(f"hash_ensemble: '{obj['hash_ensemble']}'")
    lines.append(f"col_g_threshold: {obj['col_g_threshold']}")
    lines.append("conversations:")
    for c in obj["conversations"]:
        lines.append("- conversation_id: '" + c["conversation_id"] + "'")
        lines.append("  titre: '" + c["titre"] + "'")
        lines.append("  lien_complet: '" + c["lien_complet"] + "'")
        lines.append("  aria_label: '" + c["aria_label"] + "'")
        lines.append("  css_classe: '" + c["css_classe"] + "'")
        lines.append("  role: '" + c["role"] + "'")
        lines.append("  pos_left: " + str(c["pos_left"]))
        lines.append("  pos_top: " + str(c["pos_top"]))
        lines.append("  pos_width: " + str(c["pos_width"]))
        lines.append("  pos_height: " + str(c["pos_height"]))
        lines.append("  hash_sha256: '" + c["hash_sha256"] + "'")
        lines.append("  utc_extraction: '" + c["utc_extraction"] + "'")

    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Extraction col_G de Gemini via CDP (lecture seule)")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    parser.add_argument("--timeout", type=int, default=TIMEOUT_DEFAULT, help="Timeout max en secondes")
    parser.add_argument("--target-id", help="ID de cible CDP de l'onglet Gemini (multi-shard)")
    parser.add_argument("--fragment", help="Fragment d'URL de conversation pour cibler un onglet précis")
    args = parser.parse_args()

    t0 = datetime.now()

    tabs = list_tabs()
    tab = find_gemini_tab(tabs, target_id=args.target_id, fragment=args.fragment)
    if not tab:
        fail("Aucun onglet Gemini trouvé sur le port CDP", code=2)

    print(f"[{now_utc()}] Onglet Gemini trouvé: {tab.get('url')}")

    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    try:
        data = extract_col_g(cdp)
    finally:
        cdp.close()

    utc = now_utc()
    out = build_output(data, utc)

    ext = Path(args.output).suffix.lower()
    if ext == ".json":
        write_json(out, args.output)
    else:
        write_yaml_like(out, args.output)

    t1 = datetime.now()
    print(f"[{now_utc()}] Extraction terminée en {(t1 - t0).total_seconds():.2f}s")
    print(f"  total_conversations: {out['total_conversations']}")
    print(f"  hash_ensemble: {out['hash_ensemble']}")
    print(f"  sortie: {args.output}")


if __name__ == "__main__":
    main()
