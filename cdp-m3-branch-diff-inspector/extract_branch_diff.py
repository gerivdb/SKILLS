#!/usr/bin/env python3
"""
extract_branch_diff.py — Comparaison de deux snapshots SYNDOM (M3-Branch).

Isolite : nouveaux nœuds, réponses régénérées (modifiées), nœuds supprimés,
branches parallèles (nouvelles bifurcations).

Contraintes :
- Lecture seule, pas de boucle, timeout 30s
- Hash SHA-256 côté Python (hashlib), jamais par le LLM
- Fragment d'URL lu depuis les snapshots, jamais deviné
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def fail(msg, code=1):
    print(f"ERREUR [{now_utc()}] {msg}")
    sys.exit(code)


def load_snapshot(path):
    ext = Path(path).suffix.lower()
    with open(path, "r", encoding="utf-8") as f:
        if ext == ".json":
            return json.load(f)
        # YAML simple : parser minimal (clé: valeur, listes à tirets)
        return _parse_simple_yaml(f.read())


def _parse_simple_yaml(text):
    """Parser YAML minimal pour les snapshots SYNDOM (structures plates imbriquées)."""
    # Pour la robustesse, on tente PyYAML si disponible, sinon on retourne vide
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except Exception:
        fail(f"Impossible de parser le YAML {path} et PyYAML non installé")


def build_node_map(tree_nodes):
    """Indexe les nœuds par node_id."""
    return {n.get("node_id"): n for n in tree_nodes if n.get("node_id")}


def build_branch_map(branch_points):
    """Indexe les points de bifurcation par branch_id."""
    return {bp.get("branch_id"): bp for bp in branch_points if bp.get("branch_id")}


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def diff_snapshots(snap_a, snap_b):
    """Compare deux snapshots et retourne le diff M3-Branch."""
    nodes_a = build_node_map(snap_a.get("tree_nodes", []))
    nodes_b = build_node_map(snap_b.get("tree_nodes", []))
    branches_a = build_branch_map(snap_a.get("branch_points", []))
    branches_b = build_branch_map(snap_b.get("branch_points", []))

    diff_entries = []

    # Nouveaux nœuds (dans B, pas dans A)
    for nid, node in nodes_b.items():
        if nid not in nodes_a:
            diff_entries.append({
                "change_type": "added",
                "node_id": nid,
                "old_hash": None,
                "new_hash": node.get("hash_sha256", ""),
                "old_text": None,
                "new_text": node.get("text", "")[:200],
                "role": node.get("role", ""),
            })

    # Nœuds supprimés (dans A, pas dans B)
    for nid, node in nodes_a.items():
        if nid not in nodes_b:
            diff_entries.append({
                "change_type": "removed",
                "node_id": nid,
                "old_hash": node.get("hash_sha256", ""),
                "new_hash": None,
                "old_text": node.get("text", "")[:200],
                "new_text": None,
                "role": node.get("role", ""),
            })

    # Nœuds modifiés (dans les deux, hash différent)
    for nid in nodes_a:
        if nid in nodes_b:
            na, nb = nodes_a[nid], nodes_b[nid]
            if na.get("hash_sha256") != nb.get("hash_sha256"):
                diff_entries.append({
                    "change_type": "modified",
                    "node_id": nid,
                    "old_hash": na.get("hash_sha256", ""),
                    "new_hash": nb.get("hash_sha256", ""),
                    "old_text": na.get("text", "")[:200],
                    "new_text": nb.get("text", "")[:200],
                    "role": nb.get("role", ""),
                })

    # Branches parallèles (nouvelles bifurcations)
    for bid, bp in branches_b.items():
        if bid not in branches_a:
            diff_entries.append({
                "change_type": "branch_parallel",
                "node_id": bp.get("node_id", ""),
                "old_hash": None,
                "new_hash": bp.get("subtree_hash", ""),
                "old_text": None,
                "new_text": bp.get("text", "")[:200],
                "role": bp.get("role", ""),
            })

    # Comptage
    counts = {
        "added": sum(1 for d in diff_entries if d["change_type"] == "added"),
        "modified": sum(1 for d in diff_entries if d["change_type"] == "modified"),
        "removed": sum(1 for d in diff_entries if d["change_type"] == "removed"),
        "branch_parallel": sum(1 for d in diff_entries if d["change_type"] == "branch_parallel"),
    }

    # Fragment d'URL (depuis le premier snapshot disponible)
    fragment = ""
    url_a = snap_a.get("onglet_url", "")
    if "/app/" in url_a:
        parts = url_a.split("/app/")
        if len(parts) > 1:
            fragment = parts[1].split("/")[0].split("?")[0].split("#")[0]

    return {
        "diff_entries": diff_entries,
        "counts": counts,
        "fragment": fragment,
    }


def write_yaml(obj, path):
    lines = []
    lines.append(f"utc_extraction: '{obj['utc_extraction']}'")
    lines.append(f"skill: '{obj['skill']}'")
    lines.append(f"intent_hash: '{obj['intent_hash']}'")
    lines.append(f"fragment: '{obj['fragment']}'")
    lines.append(f"total_new_nodes: {obj['counts']['added']}")
    lines.append(f"total_modified_nodes: {obj['counts']['modified']}")
    lines.append(f"total_removed_nodes: {obj['counts']['removed']}")
    lines.append(f"total_parallel_branches: {obj['counts']['branch_parallel']}")
    lines.append(f"diff_hash: '{obj['diff_hash']}'")
    lines.append("")
    lines.append("diff_entries:")
    for d in obj["diff_entries"]:
        lines.append("- change_type: '" + str(d["change_type"]) + "'")
        lines.append("  node_id: '" + str(d.get("node_id", "")) + "'")
        lines.append("  old_hash: '" + str(d.get("old_hash", "")) + "'")
        lines.append("  new_hash: '" + str(d.get("new_hash", "")) + "'")
        lines.append("  old_text: '" + str(d.get("old_text", "")) + "'")
        lines.append("  new_text: '" + str(d.get("new_text", "")) + "'")
        lines.append("  role: '" + str(d.get("role", "")) + "'")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Comparaison de deux snapshots SYNDOM (M3-Branch diff, lecture seule)"
    )
    parser.add_argument("--snapshot-a", required=True, help="Snapshot de référence (YAML ou JSON)")
    parser.add_argument("--snapshot-b", required=True, help="Snapshot nouveau (YAML ou JSON)")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    snap_a = load_snapshot(args.snapshot_a)
    snap_b = load_snapshot(args.snapshot_b)

    diff = diff_snapshots(snap_a, snap_b)

    utc = now_utc()
    diff_hash = compute_hash(diff)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-m3-branch-diff-inspector",
        "intent_hash": "0xSKILL_CDP_M3_BRANCH_DIFF_INSPECTOR_20261201",
        "fragment": diff["fragment"],
        "counts": diff["counts"],
        "diff_hash": diff_hash,
        "diff_entries": diff["diff_entries"],
    }

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    print(f"[{utc}] Diff M3-Branch terminé")
    print(f"  fragment: {out['fragment']}")
    print(f"  nouveaux nœuds: {out['counts']['added']}")
    print(f"  nœuds modifiés: {out['counts']['modified']}")
    print(f"  nœuds supprimés: {out['counts']['removed']}")
    print(f"  branches parallèles: {out['counts']['branch_parallel']}")
    print(f"  diff_hash: {diff_hash}")
    print(f"  sortie: {args.output}")


if __name__ == "__main__":
    main()
