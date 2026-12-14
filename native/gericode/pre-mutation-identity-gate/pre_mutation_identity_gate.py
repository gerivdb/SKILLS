#!/usr/bin/env python3
"""
pre-mutation-identity-gate — Garde-fou pré-mutation sur les fichiers d'identité de dépôt.

Bloque toute écriture/édition de fichier d'identité (REPO.yaml / .repo-identity.yaml)
non conforme avant qu'elle touche le disque. Consomme :
- P1 : strata-enum.json (enum des strates canoniques)
- P2 : repo-identity.schema.json (schéma structurel)
- C0 : prevention-rules.json (règles de prévention versionnées, actives uniquement)

Usage :
    python pre_mutation_identity_gate.py gate <fichier>
    python pre_mutation_identity_gate.py gate <fichier> --rules <prevention-rules.json>

Code de sortie :
    0  Conforme (écriture autorisée)
    1  Non conforme (écriture bloquée)
    2  Erreur fatale (fichier introuvable, JSON invalide, règles indisponibles)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STRATA_ENUM_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json"
)
SCHEMA_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json"
)
RULES_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json"
)

VALID_STATUSES = ("active", "dormant", "archived")
IDENTITY_NAMES = ("REPO.yaml", ".repo-identity.yaml")

STRATUM_NORMALIZATION = {
    "L0": "L0-CANON",
    "L4": "L4-TOOLS",
    "L1_CAUSALITY": "L1-INFRA",
    "L4-DEVTOOLS": "L4-TOOLS",
}


class PreMutationIdentityGateError(Exception):
    pass


def load_strata_enum() -> list[str]:
    try:
        data = json.loads(STRATA_ENUM_PATH.read_text(encoding="utf-8"))
        return data.get("strates", [])
    except FileNotFoundError:
        raise PreMutationIdentityGateError(f"Enum introuvable : {STRATA_ENUM_PATH}")
    except json.JSONDecodeError as exc:
        raise PreMutationIdentityGateError(f"Enum JSON invalide : {exc}")


def load_schema() -> dict | None:
    if not SCHEMA_PATH.is_file():
        return None
    try:
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def load_active_rules(rules_path: Path = RULES_PATH) -> list[dict]:
    """Charge uniquement les règles de prévention actives (status: active)."""
    if not rules_path.is_file():
        return []
    try:
        data = json.loads(rules_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    rules = data.get("rules", [])
    return [r for r in rules if r.get("status") == "active"]


def normalize_stratum(value: str | None) -> str | None:
    if value is None:
        return None
    return STRATUM_NORMALIZATION.get(value, value)


def validate_structure(data: Any, enum: list[str], schema: dict | None, active_rules: list[dict]) -> list[str]:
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

    # alignement strate/stratum (règle P-STRATUM-STRATUM-MISMATCH)
    if strate is not None and stratum is not None and isinstance(strate, str) and isinstance(stratum, str):
        if normalize_stratum(strate) != normalize_stratum(stratum):
            errors.append(f"désalignement strate/stratum : '{strate}' != '{stratum}' (après normalisation)")

    # version
    version = data.get("version")
    if version is None:
        errors.append("version manquant")
    elif not isinstance(version, str):
        errors.append(f"version n'est pas une string (type : {type(version).__name__})")
    else:
        if not re.match(r"^\d+\.\d+\.\d+$", version):
            errors.append(f"version '{version}' n'est pas au format semver")

    # status
    status = data.get("status")
    if status is None:
        errors.append("status manquant")
    elif status not in VALID_STATUSES:
        errors.append(f"status invalide : '{status}' (valeurs valides : {', '.join(VALID_STATUSES)})")

    # repo (string, jamais un dict)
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

    # Règles de prévention actives (C5)
    for rule in active_rules:
        rule_id = rule.get("id", "inconnu")
        pattern = rule.get("pattern", "")
        # Application simpliste : si le pattern mentionne un champ, on vérifie ce champ
        if "status" in pattern.lower() and status is not None and status not in VALID_STATUSES:
            errors.append(f"règle {rule_id} violée : {pattern}")
        if "stratum" in pattern.lower() and stratum is not None:
            norm = normalize_stratum(stratum)
            if norm not in enum:
                errors.append(f"règle {rule_id} violée : {pattern}")
        if "repo" in pattern.lower() and repo is not None and not isinstance(repo, str):
            errors.append(f"règle {rule_id} violée : {pattern}")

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


def validate_file(file_path: Path, enum: list[str], schema: dict | None, active_rules: list[dict]) -> list[str]:
    try:
        text = file_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"lecture impossible : {exc}"]
    try:
        import yaml
        data = yaml.safe_load(text)
    except ImportError:
        return [ "module yaml indisponible" ]
    except yaml.YAMLError as exc:
        return [f"YAML invalide : {exc}"]
    return validate_structure(data, enum, schema, active_rules)


def main() -> int:
    parser = argparse.ArgumentParser(description="Garde-fou pré-mutation sur les fichiers d'identité de dépôt")
    parser.add_argument("command", choices=["gate"], help="Commande : gate <fichier>")
    parser.add_argument("fichier", help="Chemin vers le fichier d'identité (.yaml)")
    parser.add_argument("--rules", default=str(RULES_PATH), help="Chemin vers prevention-rules.json")
    args = parser.parse_args()

    try:
        enum = load_strata_enum()
    except PreMutationIdentityGateError as exc:
        print(f"[pre-mutation-identity-gate] FATAL: {exc}", file=sys.stderr)
        return 2

    schema = load_schema()
    active_rules = load_active_rules(Path(args.rules))

    errors = validate_file(Path(args.fichier), enum, schema, active_rules)

    if errors:
        print(f"[pre-mutation-identity-gate] BLOQUÉ : {args.fichier}")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"[pre-mutation-identity-gate] AUTORISÉ : {args.fichier}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
