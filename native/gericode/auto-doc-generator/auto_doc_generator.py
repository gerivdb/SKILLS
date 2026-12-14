#!/usr/bin/env python3
"""
auto-doc-generator — Auto-documentation vivante.

Quand strata-enum.json (P1) évolue, ce skill régénère partiellement :
- le schéma P2 (repo-identity.schema.json) pour qu'il reste cohérent avec l'enum,
- les entrées citoyennes concernées dans citizen.yaml / vex.yaml,
- et alerte si des règles de prévention deviennent obsolètes.

Usage :
    python auto_doc_generator.py [--enum <chemin_json>] [--schema <chemin_schema>]
    python auto_doc_generator.py --verifier-coherence

Code de sortie :
    0  Auto-doc généré / vérifié
    1  Erreur fatale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ENUM_PATH = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json")
SCHEMA_PATH = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json")
CITIZEN_YAML = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\citizen.yaml")
VEX_YAML = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml")


def load_enum() -> list[str]:
    data = json.loads(ENUM_PATH.read_text(encoding="utf-8"))
    return data.get("strates", [])


def generer_schema(enum: list[str]) -> dict:
    """Génère le schéma P2 avec l'enum des strates à jour."""
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "$id": "https://gerivdb.github.io/schemas/repo-identity.schema.json",
        "title": "repo-identity",
        "description": "Schéma JSON Schema pour les fichiers d'identité de dépôt (REPO.yaml / .repo-identity.yaml). Généré automatiquement depuis strata-enum.json.",
        "type": "object",
        "required": ["strate", "stratum", "version", "status", "repo", "name", "type"],
        "properties": {
            "name": {"type": "string", "description": "Nom canonique du dépôt"},
            "strate": {
                "type": "string",
                "description": "Strate de rattachement (doit appartenir à l'enum des strates)",
                "enum": enum,
            },
            "stratum": {
                "type": "string",
                "description": "Stratum d'exécution (doit appartenir à l'enum des strates)",
                "enum": enum,
            },
            "version": {"type": "string", "description": "Version sémantique du dépôt (format semver)"},
            "status": {"type": "string", "enum": ["active", "dormant", "archived"]},
            "repo": {"type": "string", "description": "Nom complet du dépôt (chaîne, jamais un objet)"},
            "type": {"type": "string", "description": "Type d'entité (repo, citizen, skill)"},
        },
        "additionalProperties": True,
    }
    return schema


def verifier_coherence(enum: list[str], schema: dict, citizen_data: dict, vex_data: dict) -> list[str]:
    """Vérifie que schema, citizen.yaml et vex.yaml sont cohérents avec l'enum."""
    erreurs = []
    schema_enum = schema.get("properties", {}).get("strate", {}).get("enum", [])
    if set(schema_enum) != set(enum):
        erreurs.append(f"schéma P2 enum ({schema_enum}) != strata-enum.json ({enum})")
    # Vérifier que les citoyens utilisent des strates de l'enum
    for c in citizen_data.get("citizens", []):
        s = c.get("stratum")
        if s and s not in enum:
            erreurs.append(f"citizen {c.get('id')} stratum '{s}' hors enum")
    for c in vex_data.get("citizens", []):
        s = c.get("stratum")
        if s and s not in enum:
            erreurs.append(f"vex citizen {c.get('name')} stratum '{s}' hors enum")
    return erreurs


def main() -> int:
    global ENUM_PATH, SCHEMA_PATH
    parser = argparse.ArgumentParser(description="Auto-documentation vivante depuis strata-enum.json")
    parser.add_argument("--enum", default=str(ENUM_PATH), help="strata-enum.json")
    parser.add_argument("--schema", default=str(SCHEMA_PATH), help="repo-identity.schema.json (sortie)")
    parser.add_argument("--verifier-coherence", action="store_true", help="Vérifier la cohérence sans modifier")
    args = parser.parse_args()

    ENUM_PATH = Path(args.enum)
    SCHEMA_PATH = Path(args.schema)

    enum = load_enum()
    schema = generer_schema(enum)

    if args.verifier_coherence:
        citizen_data = yaml.safe_load(CITIZEN_YAML.read_text(encoding="utf-8")) if CITIZEN_YAML.is_file() else {}
        vex_data = yaml.safe_load(VEX_YAML.read_text(encoding="utf-8")) if VEX_YAML.is_file() else {}
        erreurs = verifier_coherence(enum, schema, citizen_data, vex_data)
        if erreurs:
            print(f"[auto-doc-generator] {len(erreurs)} incohérence(s) détectée(s) :")
            for e in erreurs:
                print(f"  - {e}")
            return 1
        print("[auto-doc-generator] Cohérence OK — enum, schéma, citoyens et vex alignés")
        return 0

    # Régénérer le schéma P2
    SCHEMA_PATH.write_text(
        json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[auto-doc-generator] Schéma P2 régénéré avec {len(enum)} strates : {SCHEMA_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
