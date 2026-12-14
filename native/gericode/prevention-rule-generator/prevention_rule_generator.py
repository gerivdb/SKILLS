#!/usr/bin/env python3
"""
prevention-rule-generator — Génère les règles de prévention versionnées.

Lit drift-patterns-registry.yaml et génère prevention-rules.json avec des règles
de prévention versionnées (champ version, status: candidate|active|rejected,
historique). Les règles candidates doivent être testées par prevention-rule-tester
avant activation.

Usage :
    python prevention_rule_generator.py [--registry <chemin_yaml>] [--rules <chemin_json>]
    python prevention_rule_generator.py --activer <id_regle>

Code de sortie :
    0  Génération terminée
    1  Erreur fatale
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REGISTRY_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\drift-patterns-registry.yaml"
)
RULES_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json"
)


def load_registry() -> dict:
    if not REGISTRY_PATH.is_file():
        return {"patterns": []}
    try:
        return yaml.safe_load(REGISTRY_PATH.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {"patterns": []}


def load_rules() -> dict:
    if not RULES_PATH.is_file():
        return {
            "schema_version": "1.0.0",
            "generated_at_utc": None,
            "rules": [],
            "rule_index_by_id": {},
            "stats": {"total_rules": 0, "active_rules": 0, "candidate_rules": 0, "rejected_rules": 0, "rolled_back_rules": 0},
            "versioning": {"current_version": "1.0.0", "history": []},
        }
    try:
        return json.loads(RULES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"rules": []}


def save_rules(data: dict) -> None:
    data["generated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rules = data.setdefault("rules", [])
    index = {r.get("id"): r for r in rules if isinstance(r, dict)}
    data["rule_index_by_id"] = index
    data["stats"] = {
        "total_rules": len(rules),
        "active_rules": sum(1 for r in rules if r.get("status") == "active"),
        "candidate_rules": sum(1 for r in rules if r.get("status") == "candidate"),
        "rejected_rules": sum(1 for r in rules if r.get("status") == "rejected"),
        "rolled_back_rules": sum(1 for r in rules if r.get("status") == "rolled-back"),
    }
    RULES_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def generer_regles(data: dict, rules: dict) -> int:
    """Génère des règles candidates à partir des patterns du registre."""
    patterns = data.get("patterns", [])
    index = rules.setdefault("rule_index_by_id", {})
    existants = {r.get("id") for r in rules.get("rules", [])}
    maintenant = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    nouveaux = 0
    for p in patterns:
        pid = p.get("id")
        if pid in existants:
            continue
        rule = {
            "id": pid,
            "pattern": p.get("pattern"),
            "prevention_rule": p.get("prevention_rule"),
            "severity": p.get("severity", "medium"),
            "skill_concerned": p.get("skill_concerned", "pre-mutation-identity-gate"),
            "citizen_concerned": p.get("citizen_concerned", "drift-analyzer-citizen"),
            "status": "candidate",  # doit être testé avant activation
            "created_at_utc": maintenant,
            "activated_at_utc": None,
            "repeat_count": p.get("repeat_count", 0),
            "source": "drift-patterns-registry",
        }
        rules.setdefault("rules", []).append(rule)
        index[pid] = rule
        existants.add(pid)
        nouveaux += 1
    return nouveaux


def activer_regle(rules: dict, rule_id: str) -> bool:
    """Passe une règle candidate en active (après validation par le testeur)."""
    for r in rules.get("rules", []):
        if r.get("id") == rule_id:
            if r.get("status") == "candidate":
                r["status"] = "active"
                r["activated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                return True
            return False  # déjà active ou rejetée
    return False  # règle introuvable


def main() -> int:
    global REGISTRY_PATH, RULES_PATH
    parser = argparse.ArgumentParser(description="Générateur de règles de prévention")
    parser.add_argument("--registry", default=str(REGISTRY_PATH), help="drift-patterns-registry.yaml")
    parser.add_argument("--rules", default=str(RULES_PATH), help="prevention-rules.json")
    parser.add_argument("--activer", default=None, help="ID d'une règle candidate à activer")
    args = parser.parse_args()

    REGISTRY_PATH = Path(args.registry)
    RULES_PATH = Path(args.rules)

    data = load_registry()
    rules = load_rules()

    if args.activer:
        ok = activer_regle(rules, args.activer)
        if not ok:
            print(f"[prevention-rule-generator] Règle {args.activer} introuvable ou déjà active", file=sys.stderr)
            return 1
        save_rules(rules)
        print(f"[prevention-rule-generator] Règle {args.activer} activée")
        return 0

    nb_nouveaux = generer_regles(data, rules)
    save_rules(rules)
    stats = rules.get("stats", {})
    print(f"[prevention-rule-generator] {nb_nouveaux} nouvelle(s) règle(s) générée(s)")
    print(f"[prevention-rule-generator] total={stats.get('total_rules')} active={stats.get('active_rules')} candidate={stats.get('candidate_rules')}")
    print(f"[prevention-rule-generator] règles écrites : {RULES_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
