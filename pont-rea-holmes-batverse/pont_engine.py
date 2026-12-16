#!/usr/bin/env python3
r"""
pont_engine.py — Pont moteur virtuel REA → HOLMES → BATVERSE.
Teste virtuellement une arête causale avant injection dans ROOTX → DAG-3 → KG-CAUSAL → CURX.
Lecture seule + simulation : aucune écriture dans KG-CAUSAL, DAG-3, CURX, ROOTX.

BATVERSE est localisé à D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE (core/verse_causal.py : VerseCausalEngine).
Non référencé dans known_repositories.yaml — lacune SOT signalée.

IntentHash: 0xPONT_REA_HOLMES_BATVERSE_20261215
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Chemins absolus (explicit-path-compliance) ------------------------------
REA_DIR = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\rea")
REA_INJECT_EDGE = REA_DIR / "inject_rea_causal_edge.py"
REA_PROBE_BRIDGE = REA_DIR / "rea_causal_probe_bridge.py"

HOLMES_CAUSAL_ENGINE = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES\src\engines\causal_engine.py")

BATVERSE_VERSE_CAUSAL = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\core\verse_causal.py")

VALIDATION_OUTPUT = Path(__file__).resolve().parent / "validation-causale-virtuelle.json"

INTENT_HASH = "0xPONT_REA_HOLMES_BATVERSE_20261215"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_obj(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Phase 1 — REA : extraction des indices causaux (lecture seule)
# ---------------------------------------------------------------------------
def rea_extract_indices(observation: str, cause: str, effet: str) -> dict[str, Any]:
    """REA extrait les indices causaux depuis les fichiers de probe (lecture seule)."""
    rea_files_ok = REA_INJECT_EDGE.exists() and REA_PROBE_BRIDGE.exists()

    hypothesis = {
        "observation": observation,
        "cause": cause,
        "effect": effet,
        "provenance": "rea-causal-probe",
        "source_files": [
            str(REA_INJECT_EDGE),
            str(REA_PROBE_BRIDGE),
        ],
        "rea_files_ok": rea_files_ok,
        "read_only": True,
    }

    return {
        "phase": "REA",
        "status": "OK" if rea_files_ok else "BLOQUÉ",
        "hypothesis": hypothesis,
        "timestamp_utc": utc_now(),
    }


# ---------------------------------------------------------------------------
# Phase 2 — HOLMES : déduction causale (lecture seule, fallback natif)
# ---------------------------------------------------------------------------
def holmes_deduce_cause(hypothesis: dict[str, Any]) -> dict[str, Any]:
    """HOLMES déduit la cause probable via CausalEngine (lecture seule)."""
    result = {
        "phase": "HOLMES",
        "status": "OK",
        "causal_chain": None,
        "cycle_detected": False,
        "reason": None,
        "timestamp_utc": utc_now(),
    }

    try:
        spec = importlib.util.spec_from_file_location("holmes_causal_engine", str(HOLMES_CAUSAL_ENGINE))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        engine = mod.CausalEngine()

        edges = [
            {"from": hypothesis["observation"], "to": hypothesis["cause"]},
            {"from": hypothesis["cause"], "to": hypothesis["effect"]},
        ]

        if hasattr(engine, "build_dag") and engine.build_dag is not None:
            dag = engine.build_dag(edges)
            if hasattr(engine, "detect_cycles") and engine.detect_cycles is not None:
                has_cycle = engine.detect_cycles(dag)
                result["cycle_detected"] = bool(has_cycle)
            result["causal_chain"] = edges
        else:
            graph: dict[str, list[str]] = {}
            for e in edges:
                graph.setdefault(e["from"], []).append(e["to"])
                graph.setdefault(e["to"], graph.get(e["to"], []))

            WHITE, GRAY, BLACK = 0, 1, 2
            color = {n: WHITE for n in graph}

            def has_cycle(node: str) -> bool:
                color[node] = GRAY
                for nxt in graph.get(node, []):
                    if color.get(nxt) == GRAY:
                        return True
                    if color.get(nxt) == WHITE and has_cycle(nxt):
                        return True
                color[node] = BLACK
                return False

            result["causal_chain"] = edges
            result["cycle_detected"] = any(has_cycle(n) for n in graph if color[n] == WHITE)

        if result["cycle_detected"]:
            result["status"] = "BLOQUÉ"
            result["reason"] = "cycle causal détecté par HOLMES"

    except Exception as exc:  # pylint: disable=broad-except
        result["status"] = "À_REVOIR"
        result["reason"] = f"HOLMES indisponible : {exc}"

    return result


# ---------------------------------------------------------------------------
# Phase 3 — BATVERSE : simulation d'impact via VerseCausalEngine (vrai moteur)
# ---------------------------------------------------------------------------
def batverse_simulate_impact(hypothesis: dict[str, Any], holmes_result: dict[str, Any]) -> dict[str, Any]:
    """BATVERSE simule l'impact causal de l'arête via VerseCausalEngine (lecture seule)."""
    result = {
        "phase": "BATVERSE",
        "status": "OK",
        "impact_simule": False,
        "batverse_present": False,
        "dag": None,
        "roles": None,
        "validation": None,
        "reason": None,
        "timestamp_utc": utc_now(),
    }

    if not BATVERSE_VERSE_CAUSAL.exists():
        result["status"] = "À_REVOIR"
        result["reason"] = f"BATVERSE core/verse_causal.py introuvable : {BATVERSE_VERSE_CAUSAL}"
        return result

    try:
        spec = importlib.util.spec_from_file_location("batverse_verse_causal", str(BATVERSE_VERSE_CAUSAL))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        engine = mod.VerseCausalEngine()

        # Construire des événements BATVERSE depuis l'hypothèse REA/HOLMES
        obs = hypothesis["observation"]
        cs = hypothesis["cause"]
        ef = hypothesis["effect"]

        events = [
            {"id": obs, "subverse": "REA", "causes": [], "strength": 1.0},
            {"id": cs, "subverse": "REA", "causes": [obs], "strength": 0.9},
            {"id": ef, "subverse": "REA", "causes": [cs], "strength": 0.8},
        ]

        dag = engine.build_from_verse_events(events)
        roles = engine.identify_verse_roles(dag)
        validation = engine._validate(dag)

        result["batverse_present"] = True
        result["impact_simule"] = True
        result["dag"] = {
            "n_nodes": dag["metadata"].get("n_nodes", 0),
            "n_edges": dag["metadata"].get("n_edges", 0),
            "source": dag["metadata"].get("_source", "batverse:verse_causal"),
        }
        result["roles"] = roles
        result["validation"] = validation

        if not validation.get("acyclic", True):
            result["status"] = "BLOQUÉ"
            result["reason"] = "cycle causal détecté par BATVERSE VerseCausalEngine"

    except Exception as exc:  # pylint: disable=broad-except
        result["status"] = "À_REVOIR"
        result["reason"] = f"BATVERSE VerseCausalEngine erreur : {exc}"

    return result


# ---------------------------------------------------------------------------
# Orchestrateur du pont
# ---------------------------------------------------------------------------
def run_pont(observation: str, cause: str, effet: str) -> dict[str, Any]:
    """Exécute le pont REA → HOLMES → BATVERSE et retourne le verdict."""
    timestamp = utc_now()

    # Phase 1 — REA
    rea_result = rea_extract_indices(observation, cause, effet)
    hypothesis = rea_result["hypothesis"]

    # Phase 2 — HOLMES
    holmes_result = holmes_deduce_cause(hypothesis)

    # Phase 3 — BATVERSE
    batverse_result = batverse_simulate_impact(hypothesis, holmes_result)

    # --- Verdict global ---
    phases = [rea_result, holmes_result, batverse_result]
    statuses = [p["status"] for p in phases]

    if "BLOQUÉ" in statuses:
        verdict = "BLOQUÉ"
    elif "À_REVOIR" in statuses:
        verdict = "À_REVOIR"
    elif all(s == "OK" for s in statuses):
        verdict = "INJECTABLE"
    else:
        verdict = "À_REVOIR"

    verdict_record = {
        "pont": "REA → HOLMES → BATVERSE",
        "intent_hash": INTENT_HASH,
        "timestamp_utc": timestamp,
        "mode": "lecture_seule_simulation",
        "verdict": verdict,
        "observation": observation,
        "cause": cause,
        "effet": effet,
        "phases": phases,
        "hash_sha256": None,  # rempli après sérialisation
    }

    record_for_hash = {k: v for k, v in verdict_record.items() if k != "hash_sha256"}
    verdict_record["hash_sha256"] = sha256_obj(record_for_hash)

    return verdict_record


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pont REA → HOLMES → BATVERSE : test virtuel d'arête causale (lecture seule)"
    )
    parser.add_argument("observation", help="Noeud observation")
    parser.add_argument("cause", help="Noeud cause")
    parser.add_argument("effet", help="Noeud effet")
    parser.add_argument(
        "--output",
        default=str(VALIDATION_OUTPUT),
        help="Chemin du fichier de validation virtuelle (JSON)",
    )
    args = parser.parse_args()

    record = run_pont(args.observation, args.cause, args.effet)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)

    print(json.dumps(record, ensure_ascii=False, indent=2))
    print(f"\n[PONT] verdict={record['verdict']} hash_sha256={record['hash_sha256']} timestamp_utc={record['timestamp_utc']}")
    print(f"[PONT] preuve écrite : {output_path}")

    return 0 if record["verdict"] == "INJECTABLE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
