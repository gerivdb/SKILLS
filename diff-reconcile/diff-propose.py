#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
diff-propose.py — Générateur de diff proposé (Étape 11-C du plan Phase 2)

Génère un diff proposé (sans écriture sur le fichier cible)
soumis à validation explicite avant commit.

Règles (non négociables) :
  RP-1 : Zéro écriture implicite — aucune écriture sans validation explicite.
  RP-2 : Diff avant écriture — un diff doit être généré et présenté avant toute modification.
  RP-3 : Sauvegarde avant écrasement — sauvegarde avec hash SHA-256 avant écrasement.
  RP-4 : Pas de réconciliation silencieuse — confirmation explicite requise.

Imports :
  - PRIMUS primitives/core/citizen_base.py (utc_now, sha256_file, sha256_text)
  - stdlib uniquement (argparse, json, sys, hashlib, pathlib, difflib)

Sortie : JSON sur stdout (diff proposé, sans écriture sur le fichier cible).
Code de sortie : 0 = diff généré, 1 = erreur (fichier introuvable, etc.).
"""

from __future__ import annotations

import argparse
import difflib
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
    from primitives.core.citizen_base import utc_now, sha256_file, sha256_text  # noqa: E402
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"Import manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def sha256_of_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_diff(
    fichier_cible: str,
    nouveau_contenu: str,
) -> dict[str, Any]:
    """
    Génère un diff proposé entre le contenu actuel du fichier et le nouveau contenu.
    N'écrit rien sur le fichier cible.
    """
    timestamp = utc_now()
    cible_path = Path(fichier_cible)

    # Lire le contenu actuel (si le fichier existe)
    contenu_actuel = ""
    fichier_existe = cible_path.exists()
    hash_actuel = None

    if fichier_existe:
        try:
            contenu_actuel = cible_path.read_text(encoding="utf-8")
            hash_actuel = sha256_file(cible_path)
        except Exception as exc:  # noqa: BLE001
            print(json.dumps({"status": "error", "reason": f"Impossible de lire {fichier_cible}: {exc}"}, ensure_ascii=False), file=sys.stderr)
            sys.exit(1)

    # Calculer le hash du nouveau contenu
    hash_nouveau = sha256_text(nouveau_contenu)

    # Générer le diff unifié
    lignes_actuel = contenu_actuel.splitlines(keepends=True)
    lignes_nouveau = nouveau_contenu.splitlines(keepends=True)

    diff_lignes = list(
        difflib.unified_diff(
            lignes_actuel,
            lignes_nouveau,
            fromfile=f"{fichier_cible} (actuel)",
            tofile=f"{fichier_cible} (propose)",
            lineterm="",
        )
    )

    diff_texte = "".join(diff_lignes)
    hash_diff = sha256_text(diff_texte)

    # Vérifier s'il y a des changements
    a_changes = bool(diff_lignes)

    return {
        "timestamp_utc": timestamp,
        "fichier_cible": str(cible_path),
        "fichier_existe": fichier_existe,
        "hash_actuel": hash_actuel,
        "hash_nouveau": hash_nouveau,
        "hash_diff": hash_diff,
        "a_changes": a_changes,
        "diff_texte": diff_texte,
        "lignes_ajoutees": sum(1 for l in diff_lignes if l.startswith("+") and not l.startswith("+++")),
        "lignes_supprimees": sum(1 for l in diff_lignes if l.startswith("-") and not l.startswith("---")),
        "ecriture_reelle": False,  # RP-1 : pas d'écriture sans validation
        "validation_requise": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Diff Propose — génère un diff proposé sans écriture sur le fichier cible"
    )
    parser.add_argument(
        "--fichier",
        type=str,
        required=True,
        help="Chemin du fichier cible",
    )
    parser.add_argument(
        "--nouveau-contenu",
        type=str,
        required=True,
        help="Nouveau contenu proposé pour le fichier",
    )
    args = parser.parse_args(argv)

    # Vérifier que le fichier cible existe (ou sera créé)
    cible_path = Path(args.fichier)
    if not cible_path.exists() and not args.nouveau_contenu:
        print(json.dumps({"status": "error", "reason": "Fichier cible introuvable et aucun nouveau contenu fourni"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    # Générer le diff
    result = generate_diff(args.fichier, args.nouveau_contenu)

    # Sortie JSON sur stdout
    print(json.dumps(result, ensure_ascii=False, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
