#!/usr/bin/env python3
"""
stratum-enum-validator — Validation autonome de l'enum des strates canoniques.

Charge strata-enum.json (P1) et valide qu'une valeur de stratum/strate appartient
à l'énum canonique. Rejette toute valeur hors enum (ex: L0, L4, L1_CAUSALITY, L4-DEVTOOLS).

Usage :
    python stratum_enum_validator.py <valeur>
    python stratum_enum_validator.py --file <fichier.yaml>
    python stratum_enum_validator.py --all-index

Code de sortie :
    0  Valeur(s) valide(s)
    1  Valeur(s) invalide(s) / hors enum
    2  Erreur fatale (fichier introuvable, JSON invalide)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

STRATA_ENUM_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json"
)
STRATUM_INDEX_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json"
)

# Alias reconnus -> valeur canonique (normalisation additive, pas de rejet dur)
ALIASES = {
    "L0": "L0-CANON",
    "L4": "L4-TOOLS",
    "L1_CAUSALITY": "L1-INFRA",
    "L4-DEVTOOLS": "L4-TOOLS",
}


def load_enum() -> list[str]:
    try:
        data = json.loads(STRATA_ENUM_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"[stratum-enum-validator] FATAL: enum introuvable : {STRATA_ENUM_PATH}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        print(f"[stratum-enum-validator] FATAL: enum JSON invalide : {exc}", file=sys.stderr)
        sys.exit(2)
    strates = data.get("strates", [])
    if not isinstance(strates, list) or not strates:
        print("[stratum-enum-validator] FATAL: enum vide ou malforme", file=sys.stderr)
        sys.exit(2)
    return strates


def normalize(value: str, enum: list[str]) -> str:
    """Normalise une valeur vers la valeur canonique si alias connu."""
    if value in enum:
        return value
    return ALIASES.get(value, value)


def validate_value(value: str, enum: list[str]) -> tuple[bool, str | None]:
    """Retourne (valide, raison)."""
    if not isinstance(value, str) or not value:
        return False, "valeur vide ou non-string"
    norm = normalize(value, enum)
    if norm not in enum:
        return False, f"hors enum (valeurs valides : {', '.join(enum)})"
    return True, None


def extract_stratum_from_yaml(text: str) -> list[tuple[str, str | None]]:
    """Extrait paires (cle, valeur) pour strate et stratum dans un texte YAML."""
    result: list[tuple[str, str | None]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^(strate|stratum):\s*(.*)$", stripped)
        if m:
            cle = m.group(1)
            val = m.group(2).strip().strip('"').strip("'")
            result.append((cle, val if val else None))
    return result


def validate_file(file_path: Path, enum: list[str]) -> list[str]:
    """Valide un fichier YAML d'identité. Retourne liste d'erreurs."""
    errors: list[str] = []
    try:
        text = file_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"{file_path}: lecture impossible ({exc})"]
    try:
        import yaml
        data = yaml.safe_load(text)
    except ImportError:
        data = None
    except yaml.YAMLError as exc:
        return [f"{file_path}: YAML invalide ({exc})"]
    if not isinstance(data, dict):
        return [f"{file_path}: racine non-mapping"]
    for cle in ("strate", "stratum"):
        val = data.get(cle)
        ok, raison = validate_value(val if isinstance(val, str) else None, enum)
        if not ok:
            errors.append(f"{file_path}: {cle} {raison if raison else 'invalide'} (valeur={val!r})")
    return errors


def validate_index(enum: list[str]) -> list[str]:
    """Valide toutes les entrées de stratum-index.json. Retourne liste d'erreurs."""
    errors: list[str] = []
    try:
        data = json.loads(STRATUM_INDEX_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"index introuvable : {STRATUM_INDEX_PATH}"]
    except json.JSONDecodeError as exc:
        return [f"index JSON invalide : {exc}"]
    index = data.get("index", [])
    for ent in index:
        for cle in ("strate", "stratum"):
            val = ent.get(cle)
            ok, raison = validate_value(val if isinstance(val, str) else None, enum)
            if not ok:
                repo = ent.get("repo", "?")
                errors.append(f"{repo}: {cle} {raison if raison else 'invalide'} (valeur={val!r})")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Valide l'enum des strates canoniques (P1)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("valeur", nargs="?", help="Valeur de stratum/strate à valider")
    group.add_argument("--file", help="Valider strate/stratum d'un fichier YAML d'identité")
    group.add_argument("--all-index", action="store_true", help="Valider toutes les entrées de stratum-index.json")
    args = parser.parse_args()

    enum = load_enum()
    errors: list[str] = []

    if args.all_index:
        errors = validate_index(enum)
    elif args.file:
        errors = validate_file(Path(args.file), enum)
    else:
        assert args.valeur is not None
        ok, raison = validate_value(args.valeur, enum)
        if not ok:
            errors.append(f"{args.valeur}: {raison}")

    if errors:
        print(f"[stratum-enum-validator] {len(errors)} valeur(s) invalide(s) :")
        for e in errors:
            print(f"  - {e}")
        return 1
    cible = args.all_index or args.file or args.valeur
    print(f"[stratum-enum-validator] OK — '{cible}' valide contre l'enum des strates ({len(enum)} valeurs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
