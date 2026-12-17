#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bdcp-domain-classifier.py — Classe chaque règle BDCP comme stratégique ou opérationnelle.

Séparation définie dans GOVERNANCE-HUB/ADR/ADR-BDCP-STRATEGIC-VS-OPERATIONAL-20261217.md.
"""

from __future__ import annotations

from typing import Final

# Règles opérationnelles (chemin doré, automatisé, pas de HITL sur feat/*)
OPERATIONAL_RULES: Final[frozenset[str]] = frozenset(
    {
        "push_feat_branch",
        "creation_branche",
        "merge_pr_tests_verts",
        "nettoyage_session",
        "nettoyage_branche_mergee",
    }
)

# Règles stratégiques (processus ADR complet, HITL explicite)
STRATEGIC_RULES: Final[frozenset[str]] = frozenset(
    {
        "changement_stack",
        "fermeture_repo",
        "modification_regle_gouvernance",
        "suppression_repo",
        "choix_stack_technologique",
        "architecture_globale",
    }
)


def classify_rule(rule_name: str) -> dict[str, Any]:
    """
    Classe une règle BDCP comme stratégique ou opérationnelle.

    Retourne un dict avec :
    - domain: str ("strategique" / "operationnel" / "inconnu")
    - process: str ("adr_complet" / "chemin_dore")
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
    from typing import Any

    parser = argparse.ArgumentParser(description="BDCP domain classifier")
    parser.add_argument("--rule", required=True, help="Nom de la règle à classifier")
    args = parser.parse_args()

    result = classify_rule(rule_name=args.rule)
    print(json.dumps(result, ensure_ascii=False, indent=2))
