#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
implementer_v2.py — Implémenteur BDCP v2 avec appel au moteur de risque et override d'urgence.

Ce module est invoqué pour implémenter des opérations de déploiement / sync / merge.
Il consulte engines/bdcp-risk-engine.py pour déterminer le niveau de risque, puis :
- vert  : autorise sans clapet (zone verte HOTL)
- jaune : autorise avec revue asynchrone (pas de blocage synchro)
- rouge : bloque sauf override d'urgence documenté

Le gate pointeur est fail-closed : il résout le pointeur RÉEL (transmis via fichier JSON
ou stdin) et bloque l'opération si le résolveur ne résout pas la cible ou renvoie une erreur.
Aucune métadonnée de branche/opération/acteur ne remplace le pointeur.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS")
RISK_ENGINE = REPO_ROOT / "engines" / "bdcp_risk_engine.py"
AUDIT_ENGINE = REPO_ROOT / "engines" / "bdcp_audit_engine.py"
POINTER_RESOLVER = REPO_ROOT / "engines" / "pointeur_resolver.py"

# Version de la règle de gate pointeur (ADR-2026-12-17-007 pointeur-schema)
RULE_VERSION = "pointeur-gate/2.0.0"


def _run_risk_engine(branch: str, operation: str) -> dict[str, Any]:
    """Appelle bdcp-risk-engine.py et retourne le niveau de risque parsé (JSON)."""
    result = subprocess.run(
        [
            sys.executable,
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
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        payload = {}
    risk_level = payload.get("risk_level", "jaune")
    return {"branch": branch, "operation": operation, "risk_level": risk_level, "raw": result.stdout}


def _resolve_pointer(
    branch: str,
    operation: str = "deploy",
    actor: str = "system",
    pointer_file: str | None = None,
) -> dict[str, Any]:
    """Appelle pointeur-resolver.py pour résoudre le pointeur RÉEL lié à l'opération.

    Le pointeur est lu depuis pointer_file (ou stdin). Aucune métadonnée de branche
    ne remplace le pointeur : sans pointeur réel, le gate est fermé (fail-closed).

    Retourne :
    - pointer_resolved: bool
    - pointer_payload: dict|None (sortie JSON du résolveur)
    - exit_code: int|None
    - raw: str
    - error: str|None
    - target_path: str|None
    - target_exists: bool
    """
    cmd = [sys.executable, str(POINTER_RESOLVER)]
    kwargs: dict[str, Any] = {"capture_output": True, "text": True}
    if pointer_file:
        cmd.append(pointer_file)
    else:
        # Aucun pointeur réel : stdin fermé pour éviter tout blocage, le résolveur
        # renverra une erreur interne (exit 3) -> gate fermé.
        kwargs["stdin"] = subprocess.DEVNULL

    try:
        result = subprocess.run(cmd, **kwargs)
    except Exception as exc:  # résolveur absent, timeout, etc.
        return {
            "pointer_resolved": False,
            "pointer_payload": None,
            "exit_code": None,
            "raw": "",
            "error": f"résolveur indisponible: {exc}",
            "target_path": None,
            "target_exists": False,
        }

    # Parsage JSON de la sortie machine (jamais de recherche de "resolved=" dans le texte)
    pointer_payload: dict[str, Any] | None = None
    try:
        if result.stdout and result.stdout.strip():
            pointer_payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        pointer_payload = None

    pointer_resolved = bool(
        result.returncode == 0 and pointer_payload is not None and pointer_payload.get("resolved") is True
    )

    return {
        "pointer_resolved": pointer_resolved,
        "pointer_payload": pointer_payload,
        "exit_code": result.returncode,
        "raw": result.stdout,
        "error": None,
        "target_path": pointer_payload.get("target_path") if pointer_payload else None,
        "target_exists": bool(pointer_payload.get("target_exists")) if pointer_payload else False,
    }


def _log_audit(
    actor: str,
    operation: str,
    branch: str,
    risk_level: str,
    decision: str,
    reason: str = "",
    payload_hash: str | None = None,
    target: str | None = None,
) -> None:
    """Écrit une entrée d'audit enrichie via bdcp-audit-engine.py."""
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
            "--payload-hash",
            payload_hash or "",
            "--target",
            target or "",
            "--rule-version",
            RULE_VERSION,
        ],
        capture_output=True,
        text=True,
    )


def _payload_info(pointer_file: str | None) -> tuple[str | None, str | None]:
    """Retourne (payload_hash, cible) du pointeur réel, sans fabriquer de pointeur factice."""
    if not pointer_file:
        return None, None
    try:
        h = hashlib.sha256()
        target: str | None = None
        with open(pointer_file, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        with open(pointer_file, "r", encoding="utf-8") as f:
            pointer = json.load(f)
        target = pointer.get("target_path") or pointer.get("target")
        return h.hexdigest(), target
    except (OSError, json.JSONDecodeError):
        return None, None


def check_operation(
    branch: str,
    operation: str = "deploy",
    actor: str = "system",
    override: bool = False,
    override_reason: str = "",
    pointer_file: str | None = None,
) -> dict[str, Any]:
    """
    Vérifie si une opération est autorisée selon la politique BDCP.

    Retourne un dict avec :
    - authorized: bool
    - risk_level: str
    - decision: str (autorise/refuse/override)
    - reason: str
    """
    assessment = _run_risk_engine(branch, operation)
    pointer_resolution = _resolve_pointer(branch, operation, actor, pointer_file)
    risk_level = assessment["risk_level"]

    payload_hash, target = _payload_info(pointer_file)

    # Gate fail-closed : si le pointeur n'est pas résolu, bloquer l'opération
    if not pointer_resolution["pointer_resolved"]:
        decision = "refuse"
        reason = (
            f"Pointeur non résolu (exit={pointer_resolution.get('exit_code')}): "
            f"{pointer_resolution.get('error') or pointer_resolution.get('raw', '')[:200]}"
        )
        _log_audit(actor, operation, branch, risk_level, decision, reason, payload_hash, target)
        return {
            "authorized": False,
            "risk_level": risk_level,
            "decision": decision,
            "reason": reason,
            "payload_hash": payload_hash,
            "target": target,
        }

    if risk_level == "vert":
        decision = "autorise"
        reason = "Liste blanche feat/* ou engine de risque: vert"
        _log_audit(actor, operation, branch, risk_level, decision, reason, payload_hash, target)
        return {
            "authorized": True,
            "risk_level": risk_level,
            "decision": decision,
            "reason": reason,
            "payload_hash": payload_hash,
            "target": target,
        }

    if risk_level == "jaune":
        decision = "autorise"
        reason = "Engine de risque: jaune, revue asynchrone"
        _log_audit(actor, operation, branch, risk_level, decision, reason, payload_hash, target)
        return {
            "authorized": True,
            "risk_level": risk_level,
            "decision": decision,
            "reason": reason,
            "payload_hash": payload_hash,
            "target": target,
        }

    # risque rouge
    if override:
        decision = "override"
        reason = override_reason or "Override d'urgence documenté"
        _log_audit(actor, operation, branch, risk_level, decision, reason, payload_hash, target)
        return {
            "authorized": True,
            "risk_level": risk_level,
            "decision": decision,
            "reason": reason,
            "payload_hash": payload_hash,
            "target": target,
            "cooling_off": "Ticket de revue dans les 24h",
        }

    decision = "refuse"
    reason = "Clapet BDCP requis — niveau rouge. Mots-clés : 'ouvre le clapet', 'passe en FREE', 'désactive BDCP'"
    _log_audit(actor, operation, branch, risk_level, decision, reason, payload_hash, target)
    return {
        "authorized": False,
        "risk_level": risk_level,
        "decision": decision,
        "reason": reason,
        "payload_hash": payload_hash,
        "target": target,
    }


def override_operation(branch: str, reason: str, actor: str = "system") -> dict[str, Any]:
    """
    Override d'urgence pour une opération de zone rouge.
    Nécessite une raison documentée. Ticket de revue dans les 24h.
    """
    return check_operation(branch, operation="deploy", actor=actor, override=True, override_reason=reason)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Implémenteur BDCP v2")
    parser.add_argument("--branch", required=True, help="Branche cible")
    parser.add_argument("--operation", default="deploy", help="Type d'opération")
    parser.add_argument("--actor", default="system", help="Acteur")
    parser.add_argument("--override", action="store_true", help="Override d'urgence")
    parser.add_argument("--override-reason", default="", help="Raison de l'override")
    parser.add_argument("--pointer-file", help="Fichier JSON contenant le pointeur à valider")
    args = parser.parse_args()

    result = override_operation(
        branch=args.branch,
        reason=args.override_reason,
        actor=args.actor,
        override=args.override,
    ) if args.override else check_operation(
        branch=args.branch,
        operation=args.operation,
        actor=args.actor,
        pointer_file=args.pointer_file,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # Code de sortie : 0 si autorisé, 1 si refusé/bloqué (fail-closed signal)
    sys.exit(0 if result.get("authorized") else 1)
