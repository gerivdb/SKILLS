#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
intent-parser.py — Parseur d'intention déclarative (Étape 7-C du plan Phase 2)

Prend un prompt brut en entrée et produit un contrat d'entrée/sortie structuré
explicit / implicit / prérequis de preuve / critères d'arrêt.

Règles (non négociables) :
  R1 : Pas d'invention d'IDs (intent_hash, wallet_reference, lock_file, etc.)
  R2 : Pas d'invention de chemins. Tout chemin doit être explicite ou marqué manquant.
  R3 : Pas de comblement par estimation. Les lacunes implicites sont listées, jamais comblées.
  R4 : Séparation explicite / implicite. Chaque élément est classé dans l'un ou l'autre, jamais les deux.
  R5 : Critère d'arrêt non négociable. Si une lacune critique bloque, arrêt immédiat avec code 1.

Imports :
  - PRIMUS primitives/core/citizen_base.py (utc_now, sha256_text, sha256_file)
  - stdlib uniquement (argparse, json, sys, hashlib, pathlib, yaml)

Sortie : JSON sur stdout.
Code de sortie : 0 = succès, 1 = blocage (lacunes critiques non résolues).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Import du module partagé PRIMUS (règle Explicit Path Compliance : chemin absolu)
PRIMUS_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS"
SCHEMA_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\intent-decomposer\intent-schema.yaml"

sys.path.insert(0, PRIMUS_PATH)

try:
    from primitives.core.citizen_base import utc_now, sha256_text  # noqa: E402
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"Import manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)

try:
    import yaml  # type: ignore
except ImportError as exc:  # No Silent Import Masking — fail hard
    print(json.dumps({"status": "error", "reason": f"PyYAML manquant : {exc}"}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def load_schema(schema_path: str) -> dict[str, Any]:
    """Charge le schéma d'intention. Fail hard si absent ou invalide."""
    p = Path(schema_path)
    if not p.exists():
        print(json.dumps({"status": "error", "reason": f"Schéma introuvable : {schema_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    with open(p, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        print(json.dumps({"status": "error", "reason": f"Schéma invalide (pas un mapping) : {schema_path}"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    return data


def sha256_of_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def decompose_prompt(raw_prompt: str, schema: dict[str, Any]) -> dict[str, Any]:
    """
    Décompose un prompt brut en contrat structuré.
    Ne invente aucun ID, aucun chemin, ne comble aucune lacune par estimation.
    """
    timestamp = utc_now()

    # --- Explicite : ce qui est directement dans le prompt ---
    explicit: dict[str, Any] = {
        "objectif": raw_prompt.strip() if raw_prompt.strip() else None,
        "livrable_precise": None,       # À remplir si le prompt nomme un livrable
        "perimetre": None,               # À remplir si le prompt nomme un périmètre
        "fichiers_cibles": [],            # À remplir si le prompt nomme des fichiers
    }

    # --- Implicite : ce qui est déduit mais non dit ---
    implicit: dict[str, Any] = {
        "dependances_non_dites": [],
        "prerequis_environnement": [],
        "invariants_applicables": [],
    }

    # --- Prérequis de preuve : ce qui doit être prouvé ---
    prerequis_de_preuve: list[dict[str, Any]] = []

    # --- Lacunes autorisées : ce qui est déduit mais NON vérifié ---
    lacunes_autorisees: list[str] = []

    # --- Critère d'arrêt ---
    critere_arret: dict[str, Any] = {
        "condition_bloquante": None,
        "alternative_directe": None,
    }

    # Analyse heuristique minimale (sans invention) :
    # - Si le prompt contient des noms de fichiers avec extension, les ajouter à fichiers_cibles
    import re
    file_matches = re.findall(r'[A-Za-z0-9_\-./\\]+\.[a-zA-Z0-9]+', raw_prompt)
    if file_matches:
        explicit["fichiers_cibles"] = list(set(file_matches))

    # - Si le prompt mentionne un environnement, l'ajouter aux prérequis
    env_keywords = ["ENV2", "ENV3", "ENV6", "CPU", "GPU", "shell", "disque", "registre"]
    for kw in env_keywords:
        if kw.lower() in raw_prompt.lower():
            implicit["prerequis_environnement"].append(kw)

    # - Si aucun objectif clair n'est détecté, marquer comme lacune
    if not explicit["objectif"] or len(explicit["objectif"]) < 10:
        lacunes_autorisees.append("objectif_insuffisamment_defini")
        critere_arret["condition_bloquante"] = "objectif_manquant"
        critere_arret["alternative_directe"] = "reformuler_le_prompt_avec_objectif_clair"

    # - Si des fichiers cibles sont nommés mais qu'aucun chemin absolu n'est fourni, marquer comme lacune
    for f in explicit["fichiers_cibles"]:
        if not (f.startswith("C:") or f.startswith("D:") or f.startswith("/")):
            lacunes_autorisees.append(f"chemin_non_absolu:{f}")
            prerequis_de_preuve.append({
                "type_de_preuve": "chemin_absolu_requis",
                "chemin_cible": f,
                "methode_de_verification": "Test-Path sur chemin absolu",
            })

    return {
        "intent_id": None,  # R1 : pas d'invention d'ID
        "timestamp_utc": timestamp,
        "explicit": explicit,
        "implicit": implicit,
        "prerequis_de_preuve": prerequis_de_preuve,
        "lacunes_autorisees": lacunes_autorisees,
        "critere_arret": critere_arret,
        "proof_format": {
            "hash_sha256": None,  # À calculer après sérialisation
            "timestamp_utc": timestamp,
            "files_modified": [],
            "exit_code": 0,
        },
    }


def build_contract(raw_prompt: str, schema: dict[str, Any]) -> dict[str, Any]:
    """Construit le contrat complet et calcule le hash SHA-256."""
    contract = decompose_prompt(raw_prompt, schema)

    # Déterminer le code de sortie
    has_critical_gap = any(
        lacune.startswith("objectif_") or lacune.startswith("chemin_non_absolu")
        for lacune in contract["lacunes_autorisees"]
    )
    exit_code = 1 if has_critical_gap else 0

    # Sérialiser pour calculer le hash
    contract_text = json.dumps(contract, ensure_ascii=False, sort_keys=True)
    contract_hash = sha256_text(contract_text)

    contract["proof_format"]["hash_sha256"] = contract_hash
    contract["proof_format"]["exit_code"] = exit_code

    return contract, exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Intent Decomposer — parse un prompt brut en contrat structuré (explicite / implicite / preuves / lacunes)"
    )
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="Prompt brut à décomposer",
    )
    parser.add_argument(
        "--schema",
        type=str,
        default=SCHEMA_PATH,
        help="Chemin vers le schéma d'intention (défaut : intent-schema.yaml)",
    )
    args = parser.parse_args(argv)

    # Chargement du schéma
    schema = load_schema(args.schema)

    # Décomposition
    contract, exit_code = build_contract(args.prompt, schema)

    # Sortie JSON sur stdout
    print(json.dumps(contract, ensure_ascii=False, indent=2))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
