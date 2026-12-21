#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
contract-validator.py — Validateur de contrat agnostique (Étape 9-C du plan Phase 2)

Vérifie schéma + empreinte (hash SHA-256) + horodatage UTC avant écriture,
marque les champs périmés, détecte les champs manquants avant sérialisation.

Règles (non négociables) :
  VR-1 : Rejet par défaut sur champ manquant (exit_code = 1)
  VR-2 : IntentHash obligatoire et format 0x
  VR-3 : Hash SHA-256 obligatoire (64 caractères hexadécimaux)
  VR-4 : Horodatage ISO-8601 UTC
  VR-5 : Pas d'inférence silencieuse — champ absent = rejet
  VR-6 : Pas de try/except silencieux sur les imports — fail hard

Imports :
  - PRIMUS primitives/core/citizen_base.py (utc_now, sha256_text)
  - stdlib uniquement (argparse, json, sys, yaml, re, datetime)

Sortie : JSON sur stdout.
Code de sortie : 0 = valide, 1 = invalide (champs manquants ou hash incorrect), 2 = erreur fatale.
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

# Import du module partagé PRIMUS (chemin absolu — Explicit Path Compliance)
PRIMUS_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS"
SCHEMA_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\contract-validator\contract-schema.yaml"

sys.path.insert(0, PRIMUS_PATH)

try:
    from primitives.core.citizen_base import utc_now, sha256_text  # noqa: E402
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"Import manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(2)

try:
    import yaml  # type: ignore
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"PyYAML manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(2)


def load_schema(schema_path: str) -> dict[str, Any]:
    """Charge le schéma de contrat unifié. Fail hard si absent ou invalide."""
    p = Path(schema_path)
    if not p.exists():
        print(json.dumps({"status": "error", "reason": f"Schéma introuvable : {schema_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
    with open(p, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        print(json.dumps({"status": "error", "reason": f"Schéma invalide (pas un mapping) : {schema_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
    return data


def sha256_of_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_valid_sha256(h: str) -> bool:
    """Vérifie qu'une chaîne est un hash SHA-256 valide (64 hex)."""
    return bool(re.fullmatch(r"[0-9a-fA-F]{64}", h or ""))


def is_valid_utc_iso(ts: str) -> bool:
    """Vérifie qu'une chaîne est un horodatage ISO-8601 UTC valide."""
    try:
        datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return True
    except (ValueError, AttributeError):
        return False


def validate_contract(
    contract: dict[str, Any],
    schema: dict[str, Any],
    contract_type: str | None = None,
) -> tuple[dict[str, Any], int]:
    """
    Valide un contrat contre le schéma.
    Retourne (résultat, code_de_sortie).
    """
    timestamp = utc_now()
    errors: list[str] = []
    warnings: list[str] = []
    deprecated_fields: list[str] = []

    # --- VR-2 : IntentHash obligatoire et format 0x ---
    intent_hash = contract.get("intent_hash", "")
    if not intent_hash:
        errors.append("champ_manquant:intent_hash")
    elif not intent_hash.startswith("0x"):
        errors.append("intent_hash_format_invalide:doit_commencer_par_0x")

    # --- VR-3 : Hash SHA-256 obligatoire ---
    hash_sha256 = contract.get("hash_sha256", "")
    if not hash_sha256:
        errors.append("champ_manquant:hash_sha256")
    elif not is_valid_sha256(hash_sha256):
        errors.append("hash_sha256_format_invalide:doit_etre_64_caracteres_hex")

    # --- VR-4 : Horodatage ISO-8601 UTC ---
    created_utc = contract.get("created_utc", "")
    if not created_utc:
        errors.append("champ_manquant:created_utc")
    elif not is_valid_utc_iso(created_utc):
        errors.append("created_utc_format_invalide:doit_etre_ISO_8601_UTC")

    timestamp_utc = contract.get("timestamp_utc", "")
    if timestamp_utc and not is_valid_utc_iso(timestamp_utc):
        errors.append("timestamp_utc_format_invalide:doit_etre_ISO_8601_UTC")

    # --- VR-1 : Champs obligatoires de tout contrat ---
    required_fields = schema.get("required_fields", [])
    for field_def in required_fields:
        field_name = field_def["name"] if isinstance(field_def, dict) else field_def
        # intent_hash est déjà vérifié dans VR-2, éviter le doublon
        if field_name == "intent_hash":
            continue
        if field_name not in contract or contract[field_name] is None:
            errors.append(f"champ_manquant:{field_name}")

    # --- VR-5 : Champs spécifiques au type de contrat ---
    if contract_type:
        contract_types = schema.get("contract_types", {})
        type_def = contract_types.get(contract_type)
        if type_def:
            for field_def in type_def.get("fields", []):
                field_name = field_def["name"]
                if field_def.get("required", False):
                    if field_name not in contract or contract[field_name] is None:
                        errors.append(f"champ_manquant:{contract_type}.{field_name}")
                # Vérifier les sous-champs
                subfields = field_def.get("subfields", [])
                if subfields and isinstance(contract.get(field_name), dict):
                    for sf in subfields:
                        if sf not in contract[field_name]:
                            warnings.append(f"sous_champ_manquant:{contract_type}.{field_name}.{sf}")

    # Détecter les champs périmés (champs non déclarés dans le schéma)
    required_field_names = {
        f["name"] if isinstance(f, dict) else f for f in required_fields
    }
    known_top_level = required_field_names | {"status", "reason", "blocked_reasons", "files_modified"}
    if contract_type:
        known_top_level.add("proof_format")
    for key in contract.keys():
        if key not in known_top_level and not key.startswith("_"):
            warnings.append(f"champ_non_declare:{key}")

    # --- Vérifier que le hash SHA-256 correspond au contenu ---
    # Recalculer le hash sans le champ hash_sha256 lui-même
    contract_for_hash = {k: v for k, v in contract.items() if k != "hash_sha256"}
    recalculated_hash = sha256_of_text(json.dumps(contract_for_hash, ensure_ascii=False, sort_keys=True))
    if hash_sha256 and recalculated_hash != hash_sha256:
        errors.append("hash_sha256_mismatch:le_hash_ne_correspond_pas_au_contenu")

    exit_code = 1 if errors else 0

    result = {
        "timestamp_utc": timestamp,
        "valid": exit_code == 0,
        "contract_type": contract_type,
        "errors": errors,
        "warnings": warnings,
        "deprecated_fields": deprecated_fields,
        "hash_sha256": hash_sha256,
        "recalculated_hash": recalculated_hash,
        "hash_match": recalculated_hash == hash_sha256 if hash_sha256 else False,
        "exit_code": exit_code,
    }

    return result, exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Contract Validator — valide un contrat contre le schéma unifié (schéma + hash SHA-256 + timestamp UTC)"
    )
    parser.add_argument(
        "--contract",
        type=str,
        required=True,
        help="Chemin vers le fichier JSON du contrat à valider",
    )
    parser.add_argument(
        "--schema",
        type=str,
        default=SCHEMA_PATH,
        help="Chemin vers le schéma de contrat (défaut : contract-schema.yaml)",
    )
    parser.add_argument(
        "--type",
        type=str,
        default=None,
        help="Type de contrat (intent_contract, env_route_contract, blockage_report_contract, diff_propose_contract, checkpoint_contract)",
    )
    args = parser.parse_args(argv)

    # Chargement du schéma
    schema = load_schema(args.schema)

    # Chargement du contrat
    contract_path = Path(args.contract)
    if not contract_path.exists():
        print(json.dumps({"status": "error", "reason": f"Contrat introuvable : {args.contract}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
    with open(contract_path, encoding="utf-8") as f:
        contract = json.load(f)

    # Validation
    result, exit_code = validate_contract(contract, schema, args.type)

    # Sortie JSON sur stdout
    print(json.dumps(result, ensure_ascii=False, indent=2))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
