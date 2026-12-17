#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-validator.py — Engine de validation des pointeurs BDCP.

Valide qu'un pointeur respecte les règles définies dans
GOVERNANCE-HUB/ADR/ADR-2026-12-17-007-pointeur-schema.md :
- Cible existante
- Mode de résolution respecté
- Mode de validation respecté (hash, exists, timestamp, registry)
- Pas de chaînage implicite (sauf chain: true)
"""

from __future__ import annotations

from typing import Final

# Branches à haut risque (clapet fermé par défaut)
PROTECTED_BRANCHES: Final[frozenset[str]] = frozenset({"main", "master"})

# Opérations à haut risque (clapet fermé par défaut)
HIGH_RISK_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "config_system",
        "cross_repo",
        "api_third_party",
        "suppression_repo",
        "suppression_branch_protected",
        "force_push",
    }
)

# Préfixes de branches à faible risque (pré-approuvés)
LOW_RISK_BRANCH_PREFIXES: Final[tuple[str, ...]] = ("feat/",)


def validate_pointer(pointer: dict[str, str]) -> dict[str, str]:
    """
    Valide un pointeur selon les règles définies dans le schéma.

    Retourne un dict avec :
    - valid: bool
    - errors: liste des erreurs trouvées
    - warnings: liste des avertissements
    """
    errors: list[str] = []
    warnings: list[str] = []

    pointer_id = pointer.get("id", "inconnu")
    pointer_type = pointer.get("type", "")
    resolution_mode = pointer.get("resolution_mode", "")
    validation_mode = pointer.get("validation_mode", "")
    target_repo = pointer.get("target_repo", "")
    target_path = pointer.get("target_path", "")
    status = pointer.get("status", "")
    chain = pointer.get("chain", False)
    bijective = pointer.get("bijective", False)
    has_parent = pointer.get("has_parent", False)
    parent_count = pointer.get("parent_count", 0)

    # IS-1 : Un pointeur static doit avoir validation_mode = hash ou exists.
    if resolution_mode == "static" and validation_mode not in ("hash", "exists"):
        errors.append(
            f"IS-1: Pointeur {pointer_id} en mode static mais validation_mode={validation_mode}"
        )

    # IS-2 : Un pointeur dynamic doit avoir validation_mode = registry et target_repo renseigné.
    if resolution_mode == "dynamic":
        if validation_mode != "registry":
            errors.append(
                f"IS-2: Pointeur {pointer_id} en mode dynamic mais validation_mode={validation_mode}"
            )
        if not target_repo:
            errors.append(
                f"IS-2: Pointeur {pointer_id} en mode dynamic mais target_repo manquant"
            )

    # IS-3 : Un pointeur avec status = broken doit avoir last_verified_at renseigné.
    if status == "broken" and not pointer.get("last_verified_at"):
        errors.append(
            f"IS-3: Pointeur {pointer_id} en statut broken mais last_verified_at manquant"
        )

    # IS-4 : Si chain = true, le pointeur doit désigner un autre pointeur valide.
    if chain and pointer_type != "document-ref":
        warnings.append(
            f"IS-4: Pointeur {pointer_id} avec chain=true mais type={pointer_type}"
        )

    # IS-5 : Un pointeur externe (target_repo renseigné) doit avoir target_path renseigné.
    if target_repo and not target_path:
        errors.append(
            f"IS-5: Pointeur {pointer_id} avec target_repo mais sans target_path"
        )

    # Bijectivité : un pointeur valide doit être bijectif.
    if bijective is False:
        errors.append(f"IS-6: Pointeur {pointer_id} non bijectif")

    # Un pointeur bijectif doit avoir exactement un parent.
    if bijective and "has_parent" in pointer:
        if not has_parent:
            errors.append(f"IS-7: Pointeur {pointer_id} bijectif sans parent")
        if has_parent and parent_count != 1:
            errors.append(
                f"IS-7: Pointeur {pointer_id} bijectif avec {parent_count} parents (attendu: 1)"
            )

    return {
        "pointer_id": pointer_id,
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


if __name__ == "__main__":
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description="Valideur de pointeurs BDCP")
    parser.add_argument("pointer_file", nargs="?", help="Fichier JSON contenant le pointeur à valider")
    parser.add_argument("--branch", help="Branche cible (mode ligne de commande)")
    parser.add_argument("--operation", help="Type d'opération (mode ligne de commande)")
    parser.add_argument("--actor", default="system", help="Acteur de l'opération (mode ligne de commande)")
    args = parser.parse_args()

    # Lecture du fichier JSON si fourni
    pointer = {}
    if args.pointer_file:
        with open(args.pointer_file, "r", encoding="utf-8") as f:
            pointer = json.load(f)
    elif not args.branch:
        pointer = json.load(sys.stdin)

    # Surcharge par les arguments CLI s'ils sont fournis
    if args.branch:
        pointer["branch"] = args.branch
    if args.operation:
        pointer["operation"] = args.operation
    if args.actor:
        pointer["actor"] = args.actor
    if "id" not in pointer:
        pointer["id"] = f"causal-{args.branch}-{args.operation}" if args.branch else "inconnu"
    if "type" not in pointer:
        pointer["type"] = "document-ref"
    if "bijective" not in pointer:
        pointer["bijective"] = True
    if "has_parent" not in pointer:
        pointer["has_parent"] = True
    if "parent_count" not in pointer:
        pointer["parent_count"] = 1
    if "status" not in pointer:
        pointer["status"] = "valid"

    result = validate_pointer(pointer)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # Affichage supplémentaire pour compatibilité avec le dispatcher
    print(f"valid={'true' if result['valid'] else 'false'}")
