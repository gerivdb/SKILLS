#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-domain-classifier.py — Classe chaque règle de pointeur comme stratégique
ou opérationnelle.

Séparation définie dans GOVERNANCE-HUB/ADR/ADR-2026-12-17-011-pointeur-strategic-vs-operational.md.
"""

from __future__ import annotations

from typing import Final

# Règles opérationnelles (chemin doré, automatisé, pas de HITL sur feat/*)
OPERATIONAL_RULES: Final[frozenset[str]] = frozenset(
    {
        "push_feat_branch",
        "create_pointer",
        "create_branch",
        "merge_pr_tests_green",
        "cleanup_session",
        "cleanup_merged_branch",
    }
)

# Règles stratégiques (processus ADR complet, HITL explicite)
STRATEGIC_RULES: Final[frozenset[str]] = frozenset(
    {
        "change_stack",
        "close_repo",
        "modify_governance_rule",
        "delete_repo",
        "choose_technical_stack",
        "global_architecture",
    }
)


def classify_rule(rule_name: str) -> dict[str, Any]:
    """
    Classe une règle BDCP comme stratégique ou opérationnelle.

    Retourne un dict avec :
    - domain: str ("strategique" / "operationnel" / "inconnu")
    - process: str ("chemin_dore" / "adr_complet")
    - hitl_required: bool
    - reason: str
    """
    from typing import Any

    if rule_name in OPERATIONAL_RULES:
        return {
            "domain": "operationnel",
            "process": "chemin_dore",
            "hitl_required": False,
            "reason": f"Règle {rule_name} opérationnelle — chemin doré, pas de HITL",
        }

    if rule_name in STRATEGIC_RULES:
        return {
            "domain": "strategique",
            "process": "adr_complet",
            "hitl_required": True,
            "reason": f"Règle {rule_name} stratégique — processus ADR, HITL requis",
        }

    return {
        "domain": "inconnu",
        "process": "a_definir",
        "hitl_required": True,
        "reason": f"Règle {rule_name} non classée — HITL par défaut",
    }


if __name__ == "__main__":
    import argparse
    import json
    from typing import Any

    parser = argparse.ArgumentParser(description="Classificateur de domaine BDCP")
    parser.add_argument("--rule", required=True, help="Nom de la règle à classifier")
    args = parser.parse_args()

    result = classify_rule(rule_name=args.rule)
    print(json.dumps(result, ensure_ascii=False, indent=2))
