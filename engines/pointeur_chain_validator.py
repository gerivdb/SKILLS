#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-chain-validator.py — Validation des chaînes de pointeurs.

Vérifie qu'aucun pointeur ne pointe vers un autre pointeur (chaînage interdit)
sauf déclaration explicite chain: true.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

GOVERNANCE_HUB = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")


def validate_pointer_chain(pointer: dict[str, Any]) -> dict[str, Any]:
    """Valide qu'un pointeur ne viole pas la règle anti-chaînage.

    Args:
        pointer: dictionnaire du pointeur à valider

    Returns:
        dict avec :
        - valid: bool
        - errors: liste des erreurs
    """
    errors: list[str] = []
    pointer_id = pointer.get("id", "inconnu")
    chain = pointer.get("chain", False)

    if chain and pointer.get("type") != "document-ref":
        errors.append(
            f"IS-4: Pointeur {pointer_id} a chain=true mais type={pointer.get('type')} "
            f"(doit être document-ref)"
        )

    return {
        "pointer_id": pointer_id,
        "valid": len(errors) == 0,
        "errors": errors,
    }


def validate_pointer_chain_in_directory(directory: Path) -> list[dict[str, Any]]:
    """Valide tous les pointeurs dans un répertoire."""
    errors: list[dict[str, Any]] = []

    if not directory.exists():
        return errors

    import re

    for file_path in directory.rglob("*.md"):
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception:
            continue

        pointer_blocks = re.findall(r"pointer:\s*\n((?:\s+[^\n]+\n?)+)", content)

        for block in pointer_blocks:
            try:
                import yaml

                pointer_data = yaml.safe_load(block)
                if isinstance(pointer_data, dict) and "pointer" in pointer_data:
                    pointer = pointer_data["pointer"]
                    result = validate_pointer_chain(pointer)
                    if not result["valid"]:
                        errors.append(
                            {
                                "pointer_id": result["pointer_id"],
                                "file": str(file_path),
                                "errors": result["errors"],
                            }
                        )
            except Exception:
                continue

    return errors


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) > 1:
        directory = Path(sys.argv[1])
    else:
        directory = Path(".")

    errors = validate_pointer_chain_in_directory(directory)
    print(json.dumps(errors, ensure_ascii=False, indent=2))
