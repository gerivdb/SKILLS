#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
implementer_v2.py — Implémenteur BDCP v2 avec appel au moteur de risque et override d'urgence.

Ce module est invoqué pour implémenter des opérations de déploiement / sync / merge.
Il consulte engines/bdcp-risk-engine.py pour déterminer le niveau de risque, puis :
- vert  : autorise sans clapet (zone verte HOTL)
- jaune : autorise avec revue asynchrone (pas de blocage synchro)
- rouge : bloque sauf override d'urgence documenté
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS")
RISK_ENGINE = REPO_ROOT / "engines" / "bdcp-risk-engine.py"
AUDIT_ENGINE = REPO_ROOT / "engines" / "bdcp-audit-engine.py"
POINTER_RESOLVER = REPO_ROOT / "engines" / "pointeur-resolver.py"


def _run_risk_engine(branch: str, operation: str) -> dict[str, Any]:
    """Appelle bdcp-risk-engine.py et retourne le niveau de risque parsé."""
    result = subprocess.run(
        [sys.executable, str(RISK_ENGINE), branch, operation],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"bdcp-risk-engine.py a échoué: {result.stderr}")
    output = result.stdout
    risk_level = "jaune"
    for line in output.splitlines():
        if line.startswith("risk_level="):
            risk_level = line.split("=", 1)[1].strip()
            break
    return {"branch": branch, "operation": operation, "risk_level": risk_level, "raw": output}


def _resolve_pointer(branch: str, operation: str = "deploy", actor: str = "system") -> dict[str, Any]:
    """Appelle pointeur-resolver.py pour résoudre les pointeurs liés à l'opération."""
    result = subprocess.run(
        [
            sys.executable,
            str(POINTER_RESOLVER),
            "--branch",
            branch,
            "--operation",
            operation,
            "--actor",
            actor,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"pointeur-resolver.py a échoué: {result.stderr}")
    output = result.stdout
    pointer_resolved = False
    for line in output.splitlines():
        if line.startswith("resolved="):
            pointer_resolved = line.split("=", 1)[1].strip().lower() == "true"
            break
    return {"pointer_resolved": pointer_resolved, "raw": output}


def _log_audit(actor: str, operation: str, branch: str, risk_level: str, decision: str, reason: str = "") -> None:
    """Écrit une entrée d'audit via bdcp-audit-engine.py."""
    subprocess.run(
        [
            sys.executable,
            str(AUDIT_ENGINE),
            "--actor",
            actor,
            "--operation",
            operation,
            "--branch",
            branch,
            "--risk-level",
            risk_level,
            "--decision",
            decision,
            "--reason",
            reason,
        ],
        capture_output=True,
        text=True,
    )


def check_operation(branch: str, operation: str = "deploy", actor: str = "system", override: bool = False, override_reason: str = "") -> dict[str, Any]:
    """
    Vérifie si une opération est autorisée selon la politique BDCP.

    Retourne un dict avec :
    - authorized: bool
    - risk_level: str
    - decision: str (autorise/refuse/override)
    - reason: str
    """
    assessment = _run_risk_engine(branch, operation)
    pointer_resolution = _resolve_pointer(branch, operation, actor)

    # Gate fail-closed : si le pointeur n'est pas résolu, bloquer l'opération
    if not pointer_resolution["pointer_resolved"]:
        decision = "refuse"
        reason = f"Pointeur non résolu : {pointer_resolution.get('raw', '')[:200]}"
        _log_audit(actor, operation, branch, assessment["risk_level"], decision, reason)
        return {"authorized": False, "risk_level": assessment["risk_level"], "decision": decision, "reason": reason}

    risk_level = assessment["risk_level"]

    if risk_level == "vert":
        decision = "autorise"
        reason = "Liste blanche feat/* ou engine de risque: vert"
        _log_audit(actor, operation, branch, risk_level, decision, reason)
        return {"authorized": True, "risk_level": risk_level, "decision": decision, "reason": reason}

    if risk_level == "jaune":
        decision = "autorise"
        reason = "Engine de risque: jaune, revue asynchrone"
        _log_audit(actor, operation, branch, risk_level, decision, reason)
        return {"authorized": True, "risk_level": risk_level, "decision": decision, "reason": reason}

    # risque rouge
    if override:
        decision = "override"
        reason = override_reason or "Override d'urgence documenté"
        _log_audit(actor, operation, branch, risk_level, decision, reason)
        return {
            "authorized": True,
            "risk_level": risk_level,
            "decision": decision,
            "reason": reason,
            "cooling_off": "Ticket de revue dans les 24h",
        }

    decision = "refuse"
    reason = "Clapet BDCP requis — niveau rouge. Mots-clés : 'ouvre le clapet', 'passe en FREE', 'désactive BDCP'"
    _log_audit(actor, operation, branch, risk_level, decision, reason)
    return {"authorized": False, "risk_level": risk_level, "decision": decision, "reason": reason}


def override_operation(branch: str, reason: str, actor: str = "system") -> dict[str, Any]:
    """
    Override d'urgence pour une opération de zone rouge.
    Nécessite une raison documentée. Ticket de revue dans les 24h.
    """
    return check_operation(branch, operation="deploy", actor=actor, override=True, override_reason=reason)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BDCP implementer v2")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--operation", default="deploy", help="Type d'opération")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--override", action="store_true", help="Override d'urgence")
    parser.add_argument("--override-reason", default="", help="Raison de l'override")
    args = parser.parse_args()

    result = override_operation(
        branch=args.branch,
        reason=args.override_reason,
        actor=args.actor,
    ) if args.override else check_operation(
        branch=args.branch,
        operation=args.operation,
        actor=args.actor,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
