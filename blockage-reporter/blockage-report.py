#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
blockage-report.py — Générateur de rapport de blocage (Étape 10-C du plan Phase 2)

Génère un rapport de blocage structuré :
- Inventaire des prérequis manquants
- Alternative directe
- Statut « déduit vs vérifié »

Règles (non négociables) :
  BR-1 : Pas de comblement par estimation — les prérequis manquants sont listés explicitement.
  BR-2 : Critère d'arrêt non négociable — si un prérequis critique manque, arrêt immédiat.
  BR-3 : Statut « deduit » vs « verifie » — jamais ambigu.
  BR-4 : Hash SHA-256 obligatoire pour preuve d'intégrité.

Imports :
  - PRIMUS primitives/core/citizen_base.py (utc_now, sha256_text)
  - stdlib uniquement (argparse, json, sys, hashlib)

Sortie : JSON sur stdout.
Code de sortie : 0 = rapport généré, 1 = blocage (prérequis critique manquant sans alternative).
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

sys.path.insert(0, PRIMUS_PATH)

try:
    from primitives.core.citizen_base import utc_now, sha256_text  # noqa: E402
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"Import manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def sha256_of_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_blockage_report(
    scenario_id: str,
    prerequis_manquants: list[dict[str, Any]],
    alternative_directe: str,
    statut: str = "deduit",
) -> tuple[dict[str, Any], int]:
    """
    Génère un rapport de blocage structuré.
    Retourne (rapport, code_de_sortie).
    """
    timestamp = utc_now()

    # BR-3 : statut doit être 'deduit' ou 'verifie'
    if statut not in ("deduit", "verifie"):
        statut = "deduit"  # Valeur par défaut sécurisée

    # BR-2 : si un prérequis critique manque, le rapport est bloquant
    critical_missing = [p for p in prerequis_manquants if p.get("critique", False)]
    has_critical = len(critical_missing) > 0

    # BR-1 : pas de comblement par estimation — alternative_directe doit être fournie
    # si des prérequis sont manquants
    if prerequis_manquants and not alternative_directe:
        alternative_directe = "Aucune alternative fournie — prérequis manquants, arrêt nécessaire"

    report = {
        "timestamp_utc": timestamp,
        "scenario_id": scenario_id,
        "prerequis_manquants": prerequis_manquants,
        "alternative_directe": alternative_directe,
        "statut": statut,
        "hash_sha256": None,  # À calculer après sérialisation
        "prerequis_critiques_manquants": len(critical_missing),
        "bloquant": has_critical,
    }

    # BR-4 : calculer le hash SHA-256
    report_text = json.dumps(report, ensure_ascii=False, sort_keys=True)
    report_hash = sha256_text(report_text)
    report["hash_sha256"] = report_hash

    # Code de sortie : 1 si prérequis critique manquant, 0 sinon
    exit_code = 1 if has_critical else 0

    return report, exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Blockage Reporter — génère un rapport de blocage structuré (prérequis manquants, alternative, statut)"
    )
    parser.add_argument(
        "--scenario-id",
        type=str,
        required=True,
        help="Identifiant du scénario",
    )
    parser.add_argument(
        "--prerequis",
        type=str,
        default="[]",
        help="JSON des prérequis manquants (liste d'objets avec type, description, critique)",
    )
    parser.add_argument(
        "--alternative",
        type=str,
        default="",
        help="Alternative directe si bloqué",
    )
    parser.add_argument(
        "--statut",
        type=str,
        default="deduit",
        help="Statut : deduit ou verifie (défaut : deduit)",
    )
    args = parser.parse_args(argv)

    # Parsing des prérequis manquants
    try:
        prerequis = json.loads(args.prerequis)
        if not isinstance(prerequis, list):
            print(json.dumps({"status": "error", "reason": "--prerequis doit être une liste JSON"}, ensure_ascii=False), file=sys.stderr)
            sys.exit(1)
    except json.JSONDecodeError as exc:
        print(json.dumps({"status": "error", "reason": f"JSON invalide pour --prerequis : {exc}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    # Génération du rapport
    report, exit_code = generate_blockage_report(
        scenario_id=args.scenario_id,
        prerequis_manquants=prerequis,
        alternative_directe=args.alternative,
        statut=args.statut,
    )

    # Sortie JSON sur stdout
    print(json.dumps(report, ensure_ascii=False, indent=2))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
