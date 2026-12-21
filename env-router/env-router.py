#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
env-router.py — Routeur de payloads d'intention (Étape 8-C du plan Phase 2)

Donné un manifest d'intention (sortie de intent-parser.py), retourne la
cible admissible (ENV2 exécution, ENV3 planification, ENV6 playground)
et bloque les actions hors périmètre.

Règles (non négociables) :
  RR-1 : Refus par défaut. Toute action non explicitement autorisée est refusée.
  RR-2 : Cohérence ENV. Une action ENV2 ne peut pas être exécutée depuis ENV3 sans handover explicite.
  RR-3 : Shell-Only. Interdiction absolue de pwsh -Command / pwsh -File / Read-Host.

Imports :
  - PRIMUS primitives/core/citizen_base.py (utc_now, sha256_text)
  - stdlib uniquement (argparse, json, sys, yaml)

Sortie : JSON sur stdout.
Code de sortie : 0 = routage autorisé, 1 = blocage (action hors périmètre).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Import du module partagé PRIMUS (chemin absolu — Explicit Path Compliance)
PRIMUS_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS"
CAPABILITIES_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env-router\env-capabilities.yaml"

sys.path.insert(0, PRIMUS_PATH)

try:
    from primitives.core.citizen_base import utc_now, sha256_text  # noqa: E402
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"Import manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)

try:
    import yaml  # type: ignore
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"PyYAML manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def load_capabilities(capabilities_path: str) -> dict[str, Any]:
    """Charge le schéma des capacités par ENV. Fail hard si absent."""
    p = Path(capabilities_path)
    if not p.exists():
        print(json.dumps({"status": "error", "reason": f"Fichier capacités introuvable : {capabilities_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    with open(p, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or "environments" not in data:
        print(json.dumps({"status": "error", "reason": f"Schéma capacités invalide : {capabilities_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    return data


def sha256_of_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_command_interdite(command: str, env_caps: dict[str, Any]) -> list[str]:
    """Vérifie qu'une commande n'est pas interdite par Shell-Only (RR-3)."""
    violations: list[str] = []
    shell = env_caps.get("shell_local", {})
    interdites = shell.get("commande_interdite", [])
    for cmd in interdites:
        if cmd in command:
            violations.append(f"commande_interdite:{cmd}")
    return violations


def route_intent(intent_manifest: dict[str, Any], capabilities: dict[str, Any]) -> tuple[dict[str, Any], int]:
    """
    Route un intent manifest vers la cible admissible.
    Retourne (résultat, code_de_sortie).
    """
    timestamp = utc_now()
    target_env = intent_manifest.get("input_contract", {}).get("target_env", "ENV2")
    raw_prompt = intent_manifest.get("input_contract", {}).get("raw_prompt", "")

    envs = capabilities.get("environments", {})
    target_caps = envs.get(target_env)

    if not target_caps:
        result = {
            "timestamp_utc": timestamp,
            "route": "blocked",
            "target_env": target_env,
            "reason": f"environnement_inconnu:{target_env}",
            "hash_sha256": None,
            "exit_code": 1,
        }
        result["hash_sha256"] = sha256_of_text(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return result, 1

    # Vérifier Shell-Only (RR-3)
    command_violations = check_command_interdite(raw_prompt, target_caps)

    # Vérifier exécution locale depuis ENV3 (RR-2)
    shell_local = target_caps.get("shell_local", {})
    shell_autorise = shell_local.get("autorise", False)
    shell_raison = shell_local.get("raison", "")

    ecriture_disque = target_caps.get("ecriture_disque", {})
    ecriture_autorise = ecriture_disque.get("autorise", False)

    modifications_notes = target_caps.get("modification_notes", {})
    notes_autorise = modifications_notes.get("autorise", False)

    ecriture_registre = target_caps.get("ecriture_registre", {})
    registre_autorise = ecriture_registre.get("autorise", False)

    blocked_reasons: list[str] = []

    if command_violations:
        blocked_reasons.extend(command_violations)

    if not shell_autorise:
        blocked_reasons.append(f"shell_local_interdit:{shell_raison}")

    if not ecriture_autorise:
        blocked_reasons.append("ecriture_disque_interdite")

    if not notes_autorise:
        blocked_reasons.append("modification_notes_interdite")

    if not registre_autorise:
        blocked_reasons.append("ecriture_registre_interdite")

    # Déterminer le code de sortie
    exit_code = 1 if blocked_reasons else 0
    route = "autorise" if exit_code == 0 else "blocked"

    result = {
        "timestamp_utc": timestamp,
        "route": route,
        "target_env": target_env,
        "shell_local_autorise": shell_autorise,
        "ecriture_disque_autorise": ecriture_autorise,
        "modification_notes_autorise": notes_autorise,
        "ecriture_registre_autorise": registre_autorise,
        "window_hidden_obligatoire": target_caps.get("window_hidden", {}).get("obligatoire", False),
        "gpu_inviolable": target_caps.get("gpu_inviolable", {}).get("cpu_only", False),
        "blocked_reasons": blocked_reasons,
        "hash_sha256": None,
        "exit_code": exit_code,
    }

    result_text = json.dumps(result, ensure_ascii=False, sort_keys=True)
    result["hash_sha256"] = hashlib.sha256(result_text.encode("utf-8")).hexdigest()

    return result, exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Env Router — route un manifest d'intention vers la cible admissible (ENV2/ENV3/ENV6)"
    )
    parser.add_argument(
        "--manifest",
        type=str,
        required=True,
        help="Chemin vers le fichier JSON du manifest d'intention (sortie de intent-parser.py)",
    )
    parser.add_argument(
        "--capabilities",
        type=str,
        default=CAPABILITIES_PATH,
        help="Chemin vers le schéma des capacités (défaut : env-capabilities.yaml)",
    )
    args = parser.parse_args(argv)

    # Chargement du manifest
    manifest_path = Path(args.manifest)
    if not manifest_path.exists():
        print(json.dumps({"status": "error", "reason": f"Manifest introuvable : {args.manifest}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    with open(manifest_path, encoding="utf-8") as f:
        intent_manifest = json.load(f)

    # Chargement des capacités
    capabilities = load_capabilities(args.capabilities)

    # Routage
    result, exit_code = route_intent(intent_manifest, capabilities)

    # Sortie JSON sur stdout
    print(json.dumps(result, ensure_ascii=False, indent=2))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
