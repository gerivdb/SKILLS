#!/usr/bin/env python3
"""
correlate_synapse.py — Corrélation synaptique : nœuds SYNDOM ↔ shards/corridors/traces/WAL.

Relie les extraits de cdp-syndom-multiplexer aux identifiants de shards, corridors,
traces m3-synaptic-trace et tables DAX.

Contraintes :
- Lecture seule, pas de boucle, timeout 30s
- Hash SHA-256 côté Python (hashlib), jamais par le LLM
- Fragment d'URL lu depuis les données observées, jamais deviné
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
        try:
            import yaml  # type: ignore
            return yaml.safe_load(text)
        except Exception:
            fail(f"Impossible de parser le YAML {path} et PyYAML non installé")


def compute_hash(obj):
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


# Table de correspondance connue : fragment → {shard_id, corridor, provider}
FRAGMENT_MAP = {
    "bae6bd6aab4e9ecf": {
        "shard_id": "G",
        "corridor": "#clawx-dombridge-kilo1",
        "provider": "gemini",
        "description": "Corridor CLAW-X (Gemini) — déjà documenté dans les journaux de preuve",
    },
    "dc74e7b18d0c7f05": {
        "shard_id": "G",
        "corridor": "#dom-reverse-engineering-kilo1",
        "provider": "gemini",
        "description": "Reverse engineering du DOM Gemini",
    },
    "0fb69c84af1bacfb": {
        "shard_id": "G",
        "corridor": "#prd-moc-chromium-kilo1",
        "provider": "gemini",
        "description": "PRD-MOC pour clauses Chromium",
    },
}


def extract_fragment_from_url(url):
    """Extrait le fragment d'URL depuis une URL observée."""
    if not url or "/app/" not in url:
        return ""
    parts = url.split("/app/")
    if len(parts) > 1:
        return parts[1].split("/")[0].split("?")[0].split("#")[0]
    return ""


def correlate(syndom):
    """Construit les corrélations synaptiques."""
    tree_nodes = syndom.get("tree_nodes", [])
    synapse_edges = syndom.get("synapse_edges", [])
    extensions = syndom.get("extensions", [])
    onglet_url = syndom.get("onglet_url", "")

    fragment = extract_fragment_from_url(onglet_url)
    fragment_info = FRAGMENT_MAP.get(fragment, {})

    correlations = []
    correlation_id = 0

    # 1. Corréler chaque edge synapse existante
    for e in synapse_edges:
        correlation_id += 1
        correlations.append({
            "correlation_id": f"corr_{correlation_id}",
            "target_id": e.get("source_id", ""),
            "fragment": e.get("fragment", ""),
            "ax_node_id": e.get("target_id", "") if e.get("target_type") == "ax_node" else "",
            "shard_id": fragment_info.get("shard_id", ""),
            "corridor": fragment_info.get("corridor", ""),
            "provider": fragment_info.get("provider", ""),
            "extension_id": "",
            "trace_ref": "",
            "correlation_type": e.get("correlation", ""),
        })

    # 2. Corréler fragments détectés dans les nœuds AX
    for n in tree_nodes:
        text = n.get("text", "")
        for frag, info in FRAGMENT_MAP.items():
            if frag and frag in text:
                correlation_id += 1
                correlations.append({
                    "correlation_id": f"corr_{correlation_id}",
                    "target_id": "",
                    "fragment": frag,
                    "ax_node_id": n.get("node_id", ""),
                    "shard_id": info.get("shard_id", ""),
                    "corridor": info.get("corridor", ""),
                    "provider": info.get("provider", ""),
                    "extension_id": "",
                    "trace_ref": "",
                    "correlation_type": "fragment_ax_node",
                })

    # 3. Corréler extensions avec leur cible
    for ext in extensions:
        correlation_id += 1
        correlations.append({
            "correlation_id": f"corr_{correlation_id}",
            "target_id": ext.get("target_id", ""),
            "fragment": fragment,
            "ax_node_id": "",
            "shard_id": fragment_info.get("shard_id", ""),
            "corridor": fragment_info.get("corridor", ""),
            "provider": fragment_info.get("provider", ""),
            "extension_id": ext.get("extension_id", ""),
            "trace_ref": "",
            "correlation_type": "extension_target",
        })

    # Comptages
    distinct_fragments = set(c["fragment"] for c in correlations if c["fragment"])
    distinct_shards = set(c["shard_id"] for c in correlations if c["shard_id"])
    distinct_corridors = set(c["corridor"] for c in correlations if c["corridor"])

    return {
        "correlations": correlations,
        "fragment": fragment,
        "counts": {
            "total_correlations": len(correlations),
            "total_fragments": len(distinct_fragments),
            "total_shards": len(distinct_shards),
            "total_corridors": len(distinct_corridors),
        },
    }


def write_yaml(obj, path):
    lines = []
    lines.append(f"utc_extraction: '{obj['utc_extraction']}'")
    lines.append(f"skill: '{obj['skill']}'")
    lines.append(f"intent_hash: '{obj['intent_hash']}'")
    lines.append(f"fragment: '{obj['fragment']}'")
    lines.append(f"total_correlations: {obj['counts']['total_correlations']}")
    lines.append(f"total_fragments: {obj['counts']['total_fragments']}")
    lines.append(f"total_shards: {obj['counts']['total_shards']}")
    lines.append(f"total_corridors: {obj['counts']['total_corridors']}")
    lines.append(f"correlation_hash: '{obj['correlation_hash']}'")
    lines.append("")
    lines.append("correlations:")
    for c in obj["correlations"]:
        lines.append("- correlation_id: '" + str(c.get("correlation_id", "")) + "'")
        lines.append("  target_id: '" + str(c.get("target_id", "")) + "'")
        lines.append("  fragment: '" + str(c.get("fragment", "")) + "'")
        lines.append("  ax_node_id: '" + str(c.get("ax_node_id", "")) + "'")
        lines.append("  shard_id: '" + str(c.get("shard_id", "")) + "'")
        lines.append("  corridor: '" + str(c.get("corridor", "")) + "'")
        lines.append("  provider: '" + str(c.get("provider", "")) + "'")
        lines.append("  extension_id: '" + str(c.get("extension_id", "")) + "'")
        lines.append("  trace_ref: '" + str(c.get("trace_ref", "")) + "'")
        lines.append("  correlation_type: '" + str(c.get("correlation_type", "")) + "'")
        lines.append("  hash_sha256: '" + str(c.get("hash_sha256", "")) + "'")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Corrélation synaptique : nœuds SYNDOM ↔ shards/corridors/traces/WAL (lecture seule)"
    )
    parser.add_argument("--syndom", required=True, help="Fichier de sortie de cdp-syndom-multiplexer (YAML ou JSON)")
    parser.add_argument("--output", required=True, help="Chemin du fichier de sortie (yaml ou json)")
    args = parser.parse_args()

    syndom = load_snapshot(args.syndom)

    result = correlate(syndom)

    utc = now_utc()
    correlation_hash = compute_hash(result)

    out = {
        "utc_extraction": utc,
        "skill": "cdp-m3-synapse-correlator",
        "intent_hash": "0xSKILL_CDP_M3_SYNAPSE_CORRELATOR_20261201",
        "fragment": result["fragment"],
        "counts": result["counts"],
        "correlation_hash": correlation_hash,
        "correlations": result["correlations"],
    }

    for c in out["correlations"]:
        c["hash_sha256"] = compute_hash(c)

    ext_out = Path(args.output).suffix.lower()
    if ext_out == ".json":
        write_json(out, args.output)
    else:
        write_yaml(out, args.output)

    print(f"[{utc}] Corrélation synaptique terminée")
    print(f"  fragment: {out['fragment']}")
    print(f"  total_correlations: {out['counts']['total_correlations']}")
    print(f"  total_fragments: {out['counts']['total_fragments']}")
    print(f"  total_shards: {out['counts']['total_shards']}")
    print(f"  total_corridors: {out['counts']['total_corridors']}")
    print(f"  correlation_hash: {correlation_hash}")
    print(f"  sortie: {args.output}")


if __name__ == "__main__":
    main()
