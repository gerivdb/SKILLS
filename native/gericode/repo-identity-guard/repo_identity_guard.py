#!/usr/bin/env python3
"""
repo-identity-guard — Garde-fou préventif sur les fichiers d'identité de dépôt.

Avant toute mutation sur un dépôt, vérifie que son fichier d'identité est conforme
(strate, stratum, version, status, repo string).

Usage :
    python repo_identity_guard.py check <local_path>
    python repo_identity_guard.py validate <fichier>

Sub-commandes :
    check <local_path>   Trouve le fichier d'identité du dépôt et valide sa conformité.
    validate <fichier>   Valide un fichier d'identité donné contre le schéma P2 et l'enum P1.

Code de sortie :
    0  Conforme
    1  Non conforme
    2  Erreur fatale (fichier introuvable, JSON invalide, etc.)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

STRATA_ENUM_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json"
)
SCHEMA_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json"
)

IDENTITY_NAMES = (".repo-identity.yaml", "REPO.yaml")
VALID_STATUSES = ("active", "dormant", "archived")


class RepoIdentityGuardError(Exception):
    pass


def load_strata_enum() -> list[str]:
    try:
        data = json.loads(STRATA_ENUM_PATH.read_text(encoding="utf-8"))
        return data.get("strates", [])
    except FileNotFoundError:
        raise RepoIdentityGuardError(f"Enum introuvable : {STRATA_ENUM_PATH}")
    except json.JSONDecodeError as exc:
        raise RepoIdentityGuardError(f"Enum JSON invalide : {exc}")


def load_schema() -> dict | None:
    if not SCHEMA_PATH.is_file():
        return None
    try:
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


STRATUM_NORMALIZATION = {
    "L0": "L0-CANON",
    "L4": "L4-TOOLS",
    "L1_CAUSALITY": "L1-INFRA",
    "L4-DEVTOOLS": "L4-TOOLS",
}


def normalize_stratum(value: str | None) -> str | None:
    if value is None:
        return None
    if value in STRATUM_NORMALIZATION:
        return STRATUM_NORMALIZATION[value]
    return value


def find_identity_file(local_path: str, fichier_identite: str | None = None) -> Path | None:
    p = Path(local_path)
    if fichier_identite:
        cand = p / fichier_identite
        if cand.is_file():
            return cand
    for name in IDENTITY_NAMES:
        cand = p / name
        if cand.is_file():
            return cand
    return None


def read_yaml_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_value(lines: list[str], key: str) -> str | None:
    pattern = re.compile(rf"^{re.escape(key)}:\s*(.*)$")
    for line in lines:
        m = pattern.match(line)
        if m:
            return m.group(1).strip()
    return None


def has_root_keys(text: str) -> tuple[bool, bool]:
    has_stratum = False
    has_version = False
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            continue
        if stripped.startswith("stratum:") or stripped.startswith("stratum :"):
            has_stratum = True
        if stripped.startswith("version:") or stripped.startswith("version :"):
            has_version = True
    return has_stratum, has_version


def validate_structure(data: Any, enum: list[str], schema: dict | None) -> list[str]:
    """Valide un fichier d'identité chargé (dict). Retourne la liste des erreurs."""
    errors: list[str] = []
    if not isinstance(data, dict):
        errors.append("le fichier d'identité n'est pas un mapping YAML de premier niveau")
        return errors

    # strate
    strate = data.get("strate")
    if strate is None:
        errors.append("strate manquant")
    elif not isinstance(strate, str):
        errors.append(f"strate n'est pas une string (type : {type(strate).__name__})")
    elif strate not in enum:
        errors.append(f"strate '{strate}' hors enum (valeurs valides : {', '.join(enum)})")

    # stratum
    stratum = data.get("stratum")
    if stratum is None:
        errors.append("stratum manquant")
    elif not isinstance(stratum, str):
        errors.append(f"stratum n'est pas une string (type : {type(stratum).__name__})")
    else:
        norm = normalize_stratum(stratum)
        if norm not in enum:
            errors.append(f"stratum '{stratum}' hors enum (valeurs valides : {', '.join(enum)})")

    # version
    version = data.get("version")
    if version is None:
        errors.append("version manquant")
    elif not isinstance(version, str):
        errors.append(f"version n'est pas une string (type : {type(version).__name__})")
    else:
        if not re.match(r"^\d+\.\d+\.\d+", version):
            errors.append(f"version '{version}' n'est pas au format semver")

    # status
    status = data.get("status")
    if status is None:
        errors.append("status manquant")
    elif status not in VALID_STATUSES:
        errors.append(f"status invalide : '{status}' (valeurs valides : {', '.join(VALID_STATUSES)})")

    # repo (string, pas de dict)
    repo = data.get("repo")
    if repo is None:
        errors.append("repo manquant")
    elif not isinstance(repo, str):
        errors.append(f"repo n'est pas une string (type : {type(repo).__name__})")

    # name
    name = data.get("name")
    if name is None:
        errors.append("name manquant")
    elif not isinstance(name, str):
        errors.append(f"name n'est pas une string (type : {type(name).__name__})")

    # type
    typ = data.get("type")
    if typ is None:
        errors.append("type manquant")
    elif not isinstance(typ, str):
        errors.append(f"type n'est pas une string (type : {type(typ).__name__})")

    # Validation JSON Schema optionnelle
    if schema is not None:
        try:
            import jsonschema
            jsonschema.validate(data, schema)
        except ImportError:
            pass
        except Exception as exc:
            errors.append(f"erreur schema JSON : {exc}")

    return errors


def validate_file(file_path: Path, enum: list[str], schema: dict | None) -> list[str]:
    """Valide un fichier d'identité sur disque. Retourne les erreurs."""
    try:
        text = read_yaml_text(file_path)
    except OSError as exc:
        return [f"lecture impossible : {exc}"]
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [f"YAML invalide : {exc}"]
    return validate_structure(data, enum, schema)


def check_local_path(local_path: str, enum: list[str], schema: dict | None) -> list[str]:
    """Trouve le fichier d'identité d'un dépôt et le valide."""
    p = Path(local_path)
    if not p.is_dir():
        return [f"dépôt absent du disque : {local_path}"]
    idfile = find_identity_file(local_path)
    if idfile is None:
        return [f"aucun fichier d'identité ({', '.join(IDENTITY_NAMES)}) dans {local_path}"]
    return validate_file(idfile, enum, schema)


def main() -> int:
    parser = argparse.ArgumentParser(description="Garde-fou préventif sur les fichiers d'identité de dépôt")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Valide le fichier d'identité d'un dépôt par son local_path")
    p_check.add_argument("local_path", help="Chemin local du dépôt")

    p_validate = sub.add_parser("validate", help="Valide un fichier d'identité donné")
    p_validate.add_argument("fichier", help="Chemin vers le fichier d'identité (.yaml)")

    args = parser.parse_args()

    try:
        enum = load_strata_enum()
    except RepoIdentityGuardError as exc:
        print(f"[repo-identity-guard] FATAL: {exc}", file=sys.stderr)
        return 2

    schema = load_schema()

    if args.command == "check":
        errors = check_local_path(args.local_path, enum, schema)
        target = args.local_path
    else:  # validate
        errors = validate_file(Path(args.fichier), enum, schema)
        target = args.fichier

    if errors:
        print(f"[repo-identity-guard] NON CONFORME : {target}")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"[repo-identity-guard] CONFORME : {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
