#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dispatcher_gaps.py — Dispatcher BDCP avec appel au moteur de risque et override d'urgence.

Ce module est invoqué avant toute opération de push / sync / merge vers un remote.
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
RISK_ENGINE = REPO_ROOT / "engines" / "bdcp_risk_engine.py"
AUDIT_ENGINE = REPO_ROOT / "engines" / "bdcp_audit_engine.py"
POINTER_VALIDATOR = REPO_ROOT / "engines" / "pointeur_validator.py"


def _run_risk_engine(branch: str, operation: str) -> dict[str, Any]:
    """Appelle bdcp-risk-engine.py et retourne le niveau de risque parsé."""
    result = subprocess.run(
        [sys.executable,
            str(RISK_ENGINE),
            "--branch",
            branch,
            "--operation",
            operation,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"bdcp-risk-engine.py a échoué: {result.stderr}")
    # Parser la sortie du moteur
    output = result.stdout
    risk_level = "jaune"  # défaut
    for line in output.splitlines():
        if line.startswith("risk_level="):
            risk_level = line.split("=", 1)[1].strip()
            break
    return {"branch": branch, "operation": operation, "risk_level": risk_level, "raw": output}


def _validate_pointer(branch: str, operation: str = "push", actor: str = "system") -> dict[str, Any]:
    """Appelle pointeur-validator.py pour valider les pointeurs liés à l'opération."""
    result = subprocess.run(
        [
            sys.executable,
            str(POINTER_VALIDATOR),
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
        raise RuntimeError(f"pointeur-validator.py a échoué: {result.stderr}")
    output = result.stdout
    pointer_valid = False
    for line in output.splitlines():
        if line.startswith("valid="):
            pointer_valid = line.split("=", 1)[1].strip().lower() == "true"
            break
    return {"pointer_valid": pointer_valid, "raw": output}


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


def check_push(branch: str, operation: str = "push", actor: str = "system", override: bool = False, override_reason: str = "") -> dict[str, Any]:
    """
    Vérifie si un push est autorisé selon la politique BDCP.

    Retourne un dict avec :
    - authorized: bool
    - risk_level: str
    - decision: str (autorise/refuse/override)
    - reason: str
    """
    assessment = _run_risk_engine(branch, operation)
    pointer_assessment = _validate_pointer(branch, operation, actor)
    risk_level = assessment["risk_level"]

    # Gate fail-closed : si le pointeur est invalide, bloquer l'opération
    if not pointer_assessment["pointer_valid"]:
        decision = "refuse"
        reason = f"Pointeur invalide : {pointer_assessment.get('raw', '')[:200]}"
        _log_audit(actor, operation, branch, risk_level, decision, reason)
        return {"authorized": False, "risk_level": risk_level, "decision": decision, "reason": reason}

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


def override_push(branch: str, reason: str, actor: str = "system") -> dict[str, Any]:
    """
    Override d'urgence pour une opération de zone rouge.
    Nécessite une raison documentée. Ticket de revue dans les 24h.
    """
    return check_push(branch, operation="push", actor=actor, override=True, override_reason=reason)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BDCP dispatcher gaps")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--operation", default="push", help="Type d'opération")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--override", action="store_true", help="Override d'urgence")
    parser.add_argument("--override-reason", default="", help="Raison de l'override")
    args = parser.parse_args()

    result = check_push(
        branch=args.branch,
        operation=args.operation,
        actor=args.actor,
        override=args.override,
        override_reason=args.override_reason,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
