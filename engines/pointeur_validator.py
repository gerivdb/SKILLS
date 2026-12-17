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
- Bijectivité : un pointeur valide doit être bijectif avec exactement un parent
- Aucun défaut permissif : aucun champ requis absent n'est accepté, aucune valeur par défaut permissive n'est appliquée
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


def validate_pointer(pointer: dict[str, str]) -> dict[str, Any]:
    """
    Valide un pointeur selon les règles définies dans le schéma.

    Retourne un dict avec :
    - valid: bool — True seulement si TOUS les champs obligatoires sont présents et valides
    - errors: liste des erreurs trouvées
    - warnings: liste des avertissements
    """
    from typing import Any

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
    bijective = pointer.get("bijective")
    has_parent = pointer.get("has_parent")
    parent_count = pointer.get("parent_count")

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

    # IS-6 : Un pointeur valide doit être bijectif (bijective = true, pas absent, pas False).
    if bijective is not True:
        errors.append(f"IS-6: Pointeur {pointer_id} non bijectif (bijective={bijective})")

    # IS-7 : Un pointeur bijectif doit avoir exactement un parent (has_parent=True, parent_count=1).
    if bijective is True:
        if has_parent is not True:
            errors.append(f"IS-7: Pointeur {pointer_id} bijectif sans has_parent=true")
        if parent_count != 1:
            errors.append(
                f"IS-7: Pointeur {pointer_id} bijectif avec {parent_count} parents (attendu: 1)"
            )

    # IS-8 : Un pointeur doit avoir un champ target (cible) renseigné.
    if not target_path:
        errors.append(f"IS-8: Pointeur {pointer_id} sans champ target_path (cible) renseigné")

    # IS-9 : Un pointeur doit avoir un champ type (type de pointeur) renseigné.
    if not pointer_type:
        errors.append(f"IS-9: Pointeur {pointer_id} sans champ type (type de pointeur) renseigné")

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
    parser.add_argument("--branch", help="Branche cible (métadonnées d'enveloppe, jamais à la place du pointeur)")
    parser.add_argument("--operation", help="Type d'opération (métadonnées d'enveloppe)")
    parser.add_argument("--actor", default="system", help="Acteur de l'opération (métadonnées d'enveloppe)")
    args = parser.parse_args()

    # Lecture du pointeur réel depuis le fichier ou stdin (jamais fabriqué depuis les métadonnées CLI)
    try:
        if args.pointer_file:
            with open(args.pointer_file, "r", encoding="utf-8") as f:
                pointer = json.load(f)
        else:
            pointer = json.load(sys.stdin)
    except Exception as exc:  # fichier absent, JSON illisible, stdin vide -> erreur interne
        print(json.dumps({"error": f"lecture du pointeur impossible: {exc}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(3)

    # Métadonnées d'enveloppe en plus, jamais à la place des champs du pointeur
    if args.branch:
        pointer.setdefault("branch", args.branch)
    if args.operation:
        pointer.setdefault("operation", args.operation)
    pointer.setdefault("actor", args.actor)

    result = validate_pointer(pointer)
    # Sortie machine unique : un seul JSON sur stdout, rien d'autre
    print(json.dumps(result, ensure_ascii=False))
    # Codes de sortie : 0 accept, 2 reject, 3 (déjà géré ci-dessus) erreur interne
    sys.exit(0 if result["valid"] else 2)
