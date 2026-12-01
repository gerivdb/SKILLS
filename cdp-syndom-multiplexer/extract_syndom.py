#!/usr/bin/env python3
"""
extract_syndom.py — Décryptage multiplexé d'une page web via CDP (cœur SYNDOM).

Capture en UNE seule passe CDP (port 9222, Profil 2, lecture seule, pas de boucle) :
  1. DOMSnapshot.captureSnapshot  -> arbre DOM (rôles, texte, coordonnées)
  2. Accessibility.getFullAXTree  -> arbre d'accessibilité hiérarchique (M3-Tree)
  3. Target.getTargets            -> cibles CDP + extensions actives

Normalise en graphe M3 (tree_nodes[], branch_points[], synapse_edges[], extensions[])
avec hash SHA-256 calculé côté ENV2 (Python), jamais par le LLM.

Contraintes :
- Lecture seule (pas d'injection de message, pas de modification DOM)
- Une seule passe, timeout 30s max, arrêt si erreur
- Fragment d'URL lu depuis le DOM observé, jamais deviné
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import urllib.request
import websocket

CDP = "http://127.0.0.1:9222"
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


def find_target_tab(tabs, target_id=None, fragment=None):
    for t in tabs:
        if t.get("type") != "page":
            continue
        url = t.get("url", "")
        if target_id and t.get("id") != target_id:
            continue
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
                if "error" in r:
                    raise RuntimeError(f"CDP erreur {method}: {r['error']}")
                return r.get("result", {})

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Préflight
# ---------------------------------------------------------------------------

def preflight():
    r = urllib.request.urlopen(CDP + "/json/version", timeout=5)
    return json.loads(r.read())


# ---------------------------------------------------------------------------
# Capture multiplexée (une seule passe)
# ---------------------------------------------------------------------------

def capture_snapshot(cdp):
    """DOMSnapshot.captureSnapshot — arbre DOM brut.
    
    computedStyles est obligatoire même vide (sinon Chromium renvoie -32602 Invalid parameters).
    """
    return cdp.send("DOMSnapshot.captureSnapshot", {"computedStyles": []})


def capture_ax_tree(cdp):
    """Accessibility.getFullAXTree — arbre d'accessibilité hiérarchique."""
    return cdp.send("Accessibility.getFullAXTree", {})


def get_targets(cdp):
    """Target.getTargets — liste des cibles CDP (pages, workers, extensions)."""
    return cdp.send("Target.getTargets", {})


# ---------------------------------------------------------------------------
# Normalisation en graphe M3
# ---------------------------------------------------------------------------

def build_text_map(dom_nodes):
    """Construit une map index -> texte pour les nœuds texte du DOM."""
    texts = {}
    for n in dom_nodes.get("nodes", []):
        if n.get("nodeType") == 3:  # TEXT_NODE
            idx = n.get("nodeIndex")
            if idx is not None:
                texts[idx] = n.get("value", "")
    return texts


def build_ax_map(ax_nodes):
    """Indexe les nœuds AX par backendDOMNodeId pour corrélation DOM<->AX."""
    ax_by_backend = {}
    for n in ax_nodes:
        backend = n.get("backendDOMNodeId")
        if backend is not None:
            ax_by_backend[backend] = n
    return ax_by_backend


def normalize_tree(dom_snapshot, ax_tree, texts):
    """Construit tree_nodes[] à partir du DOM snapshot et de l'AX tree."""
    nodes = dom_snapshot.get("nodes", [])
    layout = dom_snapshot.get("layoutObjects", [])
    # Index layoutObjectIndex -> boundingBox
    layout_boxes = {}
    for lo in layout:
        lo_idx = lo.get("layoutObjectIndex")
        box = lo.get("boundingBox")
        if lo_idx is not None and box is not None:
            layout_boxes[lo_idx] = box

    ax_by_backend = build_ax_map(ax_tree.get("nodes", []))

    tree_nodes = []
    for n in nodes:
        node_index = n.get("nodeIndex")
        node_type = n.get("nodeType")
        node_name = n.get("nodeName", "")

        # Texte : nœud texte direct, ou texte du nœud élément
        text = ""
        if node_type == 3:
            text = texts.get(node_index, "")
        else:
            # chercher un nœud texte enfant direct
            children = n.get("childNodeIndexes", [])
            for ci in children[:1]:
                if ci in texts:
                    text = texts[ci]
                    break

        # Rôle depuis AX si lié
        role = ""
        ax = None
        backend = n.get("backendNodeId")
        if backend is not None and backend in ax_by_backend:
            ax = ax_by_backend[backend]
            role = ax.get("role", {}).get("value", "")

        # Coordonnées depuis layoutObjectIndex
        x = y = w = h = 0
        lo_idx = n.get("layoutObjectIndex")
        if lo_idx is not None and lo_idx in layout_boxes:
            box = layout_boxes[lo_idx]
            x = box.get("x", 0)
            y = box.get("y", 0)
            w = box.get("width", 0)
            h = box.get("height", 0)

        parent = n.get("parentNodeIndex", -1)

        tree_nodes.append({
            "node_id": str(n.get("backendNodeId", node_index)),
            "node_index": node_index,
            "parent_index": parent,
            "node_type": node_type,
            "node_name": node_name,
            "role": role,
            "text": text[:200],
            "x": round(x, 1),
            "y": round(y, 1),
            "width": round(w, 1),
            "height": round(h, 1),
            "backend_node_id": backend,
        })

    return tree_nodes


def normalize_branch_points(tree_nodes):
    """Détecte les nœuds de bifurcation (M3-Branch) depuis l'arbre normalisé."""
    # Compte les enfants par parent pour identifier les bifurcations
    child_count = {}
    for n in tree_nodes:
        p = n.get("parent_index", -1)
        if p >= 0:
            child_count[p] = child_count.get(p, 0) + 1

    branch_points = []
    for n in tree_nodes:
        idx = n.get("node_index")
        if idx is not None and child_count.get(idx, 0) >= 2:
            subtree_hash = hashlib.sha256(
                json.dumps(n, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ).hexdigest()
            branch_points.append({
                "branch_id": f"bp_{n.get('backend_node_id', idx)}",
                "node_index": idx,
                "node_id": n.get("node_id"),
                "child_count": child_count[idx],
                "subtree_hash": subtree_hash,
                "role": n.get("role", ""),
                "text": n.get("text", "")[:100],
            })
    return branch_points


def normalize_synapse_edges(cdp_targets, tree_nodes, fragment_map):
    """Construit synapse_edges[] corrélant cible CDP <-> fragment <-> nœud AX <-> extension."""
    edges = []
    for t in cdp_targets.get("targets", []):
        target_id = t.get("targetId", "")
        target_type = t.get("type", "")
        url = t.get("url", "")
        title = t.get("title", "")
        # Fragment d'URL lu depuis l'URL observée, jamais deviné
        fragment = ""
        if "/app/" in url:
            parts = url.split("/app/")
            if len(parts) > 1:
                fragment = parts[1].split("/")[0].split("?")[0].split("#")[0]

        edges.append({
            "edge_id": f"se_{target_id[:8]}",
            "source_type": "cdp_target",
            "source_id": target_id,
            "target_type": "url",
            "target_id": url,
            "correlation": "cdp_target_url",
            "title": title[:100],
            "fragment": fragment,
        })

        # Corrélation cible -> extension si c'est un service worker / extension
        if target_type in ("service_worker", "shared_worker", "browser"):
            edges.append({
                "edge_id": f"se_ext_{target_id[:8]}",
                "source_type": "extension",
                "source_id": target_id,
                "target_type": "cdp_target",
                "target_id": target_id,
                "correlation": "extension_target",
                "title": title[:100],
                "fragment": fragment,
            })

    # Corrélation fragment -> nœuds AX qui contiennent ce fragment dans leur texte
    for n in tree_nodes:
        if fragment_map and n.get("text"):
            for frag in fragment_map:
                if frag and frag in n.get("text", ""):
                    edges.append({
                        "edge_id": f"se_ax_{frag[:8]}_{n.get('node_id','')[:8]}",
                        "source_type": "fragment",
                        "source_id": frag,
                        "target_type": "ax_node",
                        "target_id": n.get("node_id", ""),
                        "correlation": "fragment_ax_node",
                        "title": n.get("text", "")[:100],
                        "fragment": frag,
                    })

    return edges


def normalize_extensions(cdp_targets):
    """Construit la liste des extensions détectées dans les cibles CDP."""
    extensions = []
    for t in cdp_targets.get("targets", []):
        target_type = t.get("type", "")
        url = t.get("url", "")
        target_id = t.get("targetId", "")
        title = t.get("title", "")
        if target_type in ("service_worker", "shared_worker", "browser") or "chrome-extension://" in url:
            ext_id = ""
            if "chrome-extension://" in url:
                parts = url.split("chrome-extension://")
                if len(parts) > 1:
                    ext_id = parts[1].split("/")[0]
            extensions.append({
                "extension_id": ext_id or target_id[:32],
                "target_id": target_id,
                "type": target_type,
                "url": url[:300],
                "status": "actif",
                "title": title[:100],
            })
    return extensions


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


# ---------------------------------------------------------------------------
# Export YAML simple (sans dépendance externe)
# ---------------------------------------------------------------------------

def write_yaml(obj, path):
    lines = []
    lines.append(f"utc_extraction: '{obj['utc_extraction']}'")
    lines.append(f"skill: '{obj['skill']}'")
    lines.append(f"intent_hash: '{obj['intent_hash']}'")
    lines.append(f"cdp_port: {obj['cdp_port']}")
    lines.append(f"profil: '{obj['profil']}'")
    lines.append(f"onglet_url: '{obj['onglet_url']}'")
    lines.append(f"hash_ensemble: '{obj['hash_ensemble']}'")
    lines.append(f"total_tree_nodes: {obj['total_tree_nodes']}")
    lines.append(f"total_branch_points: {obj['total_branch_points']}")
    lines.append(f"total_synapse_edges: {obj['total_synapse_edges']}")
    lines.append(f"total_extensions: {obj['total_extensions']}")
    lines.append("")
    lines.append("tree_nodes:")
    for n in obj["tree_nodes"]:
        lines.append("- node_id: '" + str(n.get("node_id", "")) + "'")
        lines.append("  node_name: '" + str(n.get("node_name", "")) + "'")
        lines.append("  role: '" + str(n.get("role", "")) + "'")
        lines.append("  text: '" + str(n.get("text", "")) + "'")
        lines.append("  x: " + str(n.get("x", 0)))
        lines.append("  y: " + str(n.get("y", 0)))
        lines.append("  width: " + str(n.get("width", 0)))
        lines.append("  height: " + str(n.get("height", 0)))
        lines.append("  parent_index: " + str(n.get("parent_index", -1)))
        lines.append("  hash_sha256: '" + str(n.get("hash_sha256", "")) + "'")
    lines.append("")
    lines.append("branch_points:")
    for bp in obj["branch_points"]:
        lines.append("- branch_id: '" + str(bp.get("branch_id", "")) + "'")
        lines.append("  node_index: " + str(bp.get("node_index", -1)))
        lines.append("  child_count: " + str(bp.get("child_count", 0)))
        lines.append("  subtree_hash: '" + str(bp.get("subtree_hash", "")) + "'")
        lines.append("  role: '" + str(bp.get("role", "")) + "'")
        lines.append("  text: '" + str(bp.get("text", "")) + "'")
    lines.append("")
    lines.append("synapse_edges:")
    for e in obj["synapse_edges"]:
        lines.append("- edge_id: '" + str(e.get("edge_id", "")) + "'")
        lines.append("  source_type: '" + str(e.get("source_type", "")) + "'")
        lines.append("  source_id: '" + str(e.get("source_id", "")) + "'")
        lines.append("  target_type: '" + str(e.get("target_type", "")) + "'")
        lines.append("  target_id: '" + str(e.get("target_id", "")) + "'")
        lines.append("  correlation: '" + str(e.get("correlation", "")) + "'")
        lines.append("  fragment: '" + str(e.get("fragment", "")) + "'")
    lines.append("")
    lines.append("extensions:")
    for ext in obj["extensions"]:
        lines.append("- extension_id: '" + str(ext.get("extension_id", "")) + "'")
        lines.append("  target_id: '" + str(ext.get("target_id", "")) + "'")
        lines.append("  type: '" + str(ext.get("type", "")) + "'")
        lines.append("  status: '" + str(ext.get("status", "")) + "'")
        lines.append("  url: '" + str(ext.get("url", "")) + "'")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Décryptage multiplexé d'une page via CDP (cœur SYNDOM, lecture seule)"
    )
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    parser.add_argument("--timeout", type=int, default=TIMEOUT_DEFAULT, help="Timeout max en secondes")
    parser.add_argument("--target-id", help="ID de cible CDP de l'onglet (multi-shard)")
    parser.add_argument("--fragment", help="Fragment d'URL de conversation pour cibler un onglet précis")
    args = parser.parse_args()

    t0 = datetime.now()

    # Préflight CDP
    try:
        version_info = preflight()
    except Exception as e:
        fail(f"Préflight CDP échoué : {e}")

    browser = version_info.get("Browser", "")
    ua = version_info.get("User-Agent", "")
    if "Chrome" not in browser and "Chrome" not in ua:
        fail("Le port CDP n'expose pas un navigateur Chromium", code=3)
    if "Headless" in browser:
        fail("Le navigateur CDP est en mode headless (interdit par chromium-runtime-invariants)", code=3)

    print(f"[{now_utc()}] Préflight CDP OK: {browser[:60]}")

    # Ciblage onglet
    tabs = list_tabs()
    tab = find_target_tab(tabs, target_id=args.target_id, fragment=args.fragment)
    if not tab:
        fail("Aucun onglet cible trouvé sur le port CDP", code=2)

    print(f"[{now_utc()}] Onglet cible: {tab.get('url')}")

    # Capture multiplexée
    cdp = CDPSession(tab["webSocketDebuggerUrl"])
    try:
        cdp.send("Runtime.enable", {})
        cdp.send("Page.enable", {})
        cdp.send("Accessibility.enable", {})
        cdp.send("Target.enable", {})

        dom_snapshot = capture_snapshot(cdp)
        ax_tree = capture_ax_tree(cdp)
        targets = get_targets(cdp)
    finally:
        cdp.close()

    # Normalisation
    texts = build_text_map(dom_snapshot)
    tree_nodes = normalize_tree(dom_snapshot, ax_tree, texts)

    # hash par nœud
    for n in tree_nodes:
        n["hash_sha256"] = compute_hash(n)

    branch_points = normalize_branch_points(tree_nodes)
    for bp in branch_points:
        bp["hash_sha256"] = compute_hash(bp)

    # Fragment map pour corrélation synapse
    fragment_map = set()
    url = tab.get("url", "")
    if "/app/" in url:
        parts = url.split("/app/")
        if len(parts) > 1:
            fragment_map.add(parts[1].split("/")[0].split("?")[0].split("#")[0])

    synapse_edges = normalize_synapse_edges(targets, tree_nodes, fragment_map)
    for e in synapse_edges:
        e["hash_sha256"] = compute_hash(e)

    extensions = normalize_extensions(targets)
    for ext in extensions:
        ext["hash_sha256"] = compute_hash(ext)

    utc = now_utc()
    graphe = {
        "tree_nodes": tree_nodes,
        "branch_points": branch_points,
        "synapse_edges": synapse_edges,
        "extensions": extensions,
    }
    hash_ensemble = compute_hash(graphe)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-syndom-multiplexer",
        "intent_hash": "0xSKILL_CDP_SYNDOM_MULTIPLEXER_20261201",
        "cdp_port": 9222,
        "profil": "Profil 2",
        "browser": browser,
        "onglet_url": url,
        "hash_ensemble": hash_ensemble,
        "total_tree_nodes": len(tree_nodes),
        "total_branch_points": len(branch_points),
        "total_synapse_edges": len(synapse_edges),
        "total_extensions": len(extensions),
        "tree_nodes": tree_nodes,
        "branch_points": branch_points,
        "synapse_edges": synapse_edges,
        "extensions": extensions,
    }

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    t1 = datetime.now()
    print(f"[{now_utc()}] Extraction SYNDOM terminée en {(t1 - t0).total_seconds():.2f}s")
    print(f"  total_tree_nodes: {out['total_tree_nodes']}")
    print(f"  total_branch_points: {out['total_branch_points']}")
    print(f"  total_synapse_edges: {out['total_synapse_edges']}")
    print(f"  total_extensions: {out['total_extensions']}")
    print(f"  hash_ensemble: {hash_ensemble}")
    print(f"  sortie: {args.output}")


if __name__ == "__main__":
    main()
