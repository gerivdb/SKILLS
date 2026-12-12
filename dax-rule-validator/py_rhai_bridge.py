#!/usr/bin/env python3
"""
py_rhai_bridge.py — Wrapper Python du validateur dax-rule-validator
Expose les prédicats logiques de std_m3.rhai aux daemons Python de ENV2.

Contrat de preuve :
  - Retourne {passed, decision_log, hash_sha256, timestamp_utc, rule_id, citizen_id}
  - passed=True  → invariante respectée
  - passed=False → invariante violée (décision bloquante)
  - hash_sha256  → empreinte du résultat pour traçabilité DAX
  - timestamp_utc → horodatage ISO-8601 UTC de l'évaluation

IntentHash: 0xPY_RHAI_BRIDGE_20261212
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# Chemins par défaut (ENV2)
DEFAULT_VALIDATOR = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator\target\release\dax-rule-validator.exe"
)
DEFAULT_DAX_DB = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db"
)
DEFAULT_RULES_DIR = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator\src\rules"
)


def utc_now() -> str:
    """Retourne l'horodatage UTC ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


def sha256_of(text: str) -> str:
    """Calcule le hash SHA-256 d'un texte."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class RhaiBridgeError(RuntimeError):
    """Erreur levée par le pont Python/Rhai."""


def validate_invariant(
    rule_id: str,
    citizen_id: str,
    context: dict[str, Any] | None = None,
    validator: Path = DEFAULT_VALIDATOR,
    dax_db: Path = DEFAULT_DAX_DB,
    rules_dir: Path = DEFAULT_RULES_DIR,
    timeout_s: int = 30,
) -> dict[str, Any]:
    """
    Valide une invariante Rhai pour un citizen donné via le binaire Rust.

    Args:
        rule_id: ID de la règle (ex: "RULE-M3-BRANCH-001").
        citizen_id: ID du citizen cible (ex: "M3_DRIVER").
        context: Contexte JSON optionnel injecté dans le scope Rhai (ctx).
        validator: Chemin vers dax-rule-validator.exe.
        dax_db: Chemin vers la base DAX SQLite.
        rules_dir: Dossier contenant les règles .rhai.
        timeout_s: Timeout en secondes pour l'appel au validateur.

    Returns:
        Dict avec les clés :
          - passed (bool): invariante respectée ou non
          - decision_log (list[str]): journaux de décision (explainability)
          - hash_sha256 (str): empreinte du résultat
          - timestamp_utc (str): horodatage de l'évaluation
          - rule_id (str): ID de la règle validée
          - citizen_id (str): ID du citizen

    Raises:
        RhaiBridgeError: si le validateur est introuvable, timeout ou échec système.
    """
    if not validator.exists():
        raise RhaiBridgeError(f"Validateur introuvable : {validator}")
    if not dax_db.exists():
        raise RhaiBridgeError(f"Base DAX introuvable : {dax_db}")

    timestamp = utc_now()
    context = context or {}

    # Construire le contexte JSON pour le validateur
    payload = {
        "rule_id": rule_id,
        "citizen_id": citizen_id,
        "context": context,
        "timestamp_utc": timestamp,
    }

    try:
        result = subprocess.run(
            [
                str(validator),
                "--db",
                str(dax_db),
                "--rules-dir",
                str(rules_dir),
                "--rule",
                rule_id,
                "--citizen",
                citizen_id,
                "--context",
                json.dumps(context, ensure_ascii=False),
                "--format",
                "json",
            ],
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired as exc:
        raise RhaiBridgeError(
            f"Timeout du validateur (> {timeout_s}s) pour la règle {rule_id}"
        ) from exc
    except Exception as exc:  # noqa: BLE001
        raise RhaiBridgeError(
            f"Échec d'exécution du validateur pour {rule_id}: {exc}"
        ) from exc

    # Parser la sortie du validateur
    decision_log: list[str] = []
    passed = False

    if result.returncode == 0:
        passed = True
        decision_log.append(f"[OK] Règle {rule_id} respectée pour citizen {citizen_id}")
    elif result.returncode == 1:
        passed = False
        decision_log.append(
            f"[VIOLATION] Règle {rule_id} violée pour citizen {citizen_id}"
        )
        if result.stdout:
            for line in result.stdout.strip().splitlines():
                decision_log.append(f"  {line}")
    elif result.returncode == 2:
        raise RhaiBridgeError(
            f"Erreur système du validateur pour {rule_id}: "
            f"{result.stderr or result.stdout}"
        )
    else:
        raise RhaiBridgeError(
            f"Code de sortie inattendu du validateur ({result.returncode}) pour {rule_id}"
        )

    # Construire le résultat de preuve
    result_text = json.dumps(
        {
            "passed": passed,
            "rule_id": rule_id,
            "citizen_id": citizen_id,
            "decision_log": decision_log,
            "timestamp_utc": timestamp,
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    hash_sha256 = sha256_of(result_text)

    return {
        "passed": passed,
        "decision_log": decision_log,
        "hash_sha256": hash_sha256,
        "timestamp_utc": timestamp,
        "rule_id": rule_id,
        "citizen_id": citizen_id,
    }


def require_invariant(
    rule_id: str,
    citizen_id: str,
    context: dict[str, Any] | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """
    Valide une invariante et lève une exception si elle est violée.

    Utile pour bloquer une opération daemon quand une règle Rhai n'est pas respectée.

    Raises:
        RhaiBridgeError: si l'invariante est violée ou si le validateur échoue.
    """
    result = validate_invariant(rule_id, citizen_id, context, **kwargs)
    if not result["passed"]:
        log_str = " | ".join(result["decision_log"])
        raise RhaiBridgeError(
            f"Invariante {rule_id} violée pour citizen {citizen_id}: {log_str}"
        )
    return result


if __name__ == "__main__":  # pragma: no cover
    import argparse

    parser = argparse.ArgumentParser(description="Pont Python/Rhai pour dax-rule-validator")
    parser.add_argument("--rule", required=True, help="ID de la règle à valider")
    parser.add_argument("--citizen", required=True, help="ID du citizen cible")
    parser.add_argument(
        "--context", default="{}", help="Contexte JSON injecté dans Rhai"
    )
    parser.add_argument("--validator", default=str(DEFAULT_VALIDATOR))
    parser.add_argument("--dax-db", default=str(DEFAULT_DAX_DB))
    parser.add_argument("--rules-dir", default=str(DEFAULT_RULES_DIR))
    parser.add_argument("--timeout", type=int, default=30, help="Timeout secondes")
    args = parser.parse_args()

    try:
        context = json.loads(args.context)
    except json.JSONDecodeError as exc:
        print(f"ERREUR: contexte JSON invalide : {exc}", file=sys.stderr)
        sys.exit(2)

    try:
        result = validate_invariant(
            rule_id=args.rule,
            citizen_id=args.citizen,
            context=context,
            validator=Path(args.validator),
            dax_db=Path(args.dax_db),
            rules_dir=Path(args.rules_dir),
            timeout_s=args.timeout,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result["passed"] else 1)
    except RhaiBridgeError as exc:
        print(f"ERREUR: {exc}", file=sys.stderr)
        sys.exit(2)
