#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pointeur-resolver.py — Résolution des pointeurs BDCP.

Résout un pointeur vers sa cible, selon le mode de résolution :
- static  : retourne directement la cible (chemin, hash, identifiant)
- dynamic : consulte le registre (TOPOS/topology.yaml, known_repositories.yaml)

Appelé par le chemin doré et le validateur de pointeurs.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

GOVERNANCE_HUB = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")
TOPOS_TOPOLOGY = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\TOPOS\topology.yaml")


def _compute_sha256(file_path: Path) -> str:
    """Calcule le hash SHA-256 d'un fichier."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_pointer(pointer: dict[str, Any]) -> dict[str, Any]:
    """
    Résout un pointeur vers sa cible.

    Args:
        pointer: dictionnaire contenant au minimum :
            - type (document-ref, file-path, git-commit, registry-entry, etc.)
            - target (identifiant de la cible)
            - target_repo (repo contenant la cible, si externe)
            - target_path (chemin de la cible)
            - resolution_mode (static ou dynamic)
            - validation_hash (optionnel, hash SHA-256 attendu de la cible)
            - branch, operation, actor (optionnel, enveloppe d'appel)

    Returns:
        dict avec :
        - resolved: bool
        - target_path: chemin résolu (si résolu)
        - target_exists: bool (si le fichier cible existe)
        - error: message d'erreur (si non résolu)
    """
    # Accepter aussi un objet enveloppe avec clé "pointer"
    if "pointer" in pointer and isinstance(pointer.get("pointer"), dict):
        pointer = pointer["pointer"]
    pointer_id = pointer.get("id", "inconnu")
    resolution_mode = pointer.get("resolution_mode", "static")
    target = pointer.get("target", "")
    target_repo = pointer.get("target_repo", "")
    target_path = pointer.get("target_path", "")
    validation_hash = pointer.get("validation_hash", "")

    if resolution_mode == "static":
        return _resolve_static(pointer_id, target, target_repo, target_path, validation_hash)

    if resolution_mode == "dynamic":
        return _resolve_dynamic(pointer_id, target, target_repo, target_path, validation_hash)

    return {
        "resolved": False,
        "pointer_id": pointer_id,
        "target": target,
        "error": f"Mode de résolution inconnu : {resolution_mode}",
        "target_path": None,
        "target_exists": False,
    }


def _resolve_static(
    pointer_id: str, target: str, target_repo: str, target_path: str, validation_hash: str = ""
) -> dict[str, Any]:
    """Résout un pointeur statique : retourne directement la cible."""
    if target_repo and target_path:
        full_path = Path(target_repo) / target_path
    elif target_path:
        full_path = Path(target_path)
    else:
        return {
            "resolved": False,
            "pointer_id": pointer_id,
            "target": target,
            "error": "Pas de target_path pour résolution statique",
            "target_path": None,
            "target_exists": False,
        }

    exists = full_path.exists()
    if not exists:
        return {
            "resolved": False,
            "pointer_id": pointer_id,
            "target": target,
            "error": f"Cible introuvable : {full_path}",
            "target_path": str(full_path),
            "target_exists": False,
        }

    # Vérifier le hash si fourni
    if validation_hash:
        actual_hash = _compute_sha256(full_path)
        if actual_hash != validation_hash:
            return {
                "resolved": False,
                "pointer_id": pointer_id,
                "target": target,
                "error": f"Hash mismatch: attendu {validation_hash}, obtenu {actual_hash}",
                "target_path": str(full_path),
                "target_exists": True,
            }

    return {
        "resolved": True,
        "pointer_id": pointer_id,
        "target": target,
        "error": None,
        "target_path": str(full_path),
        "target_exists": True,
    }


def _resolve_dynamic(
    pointer_id: str, target: str, target_repo: str, target_path: str, validation_hash: str = ""
) -> dict[str, Any]:
    """Résout un pointeur dynamique via un registre (TOPOS/topology.yaml)."""
    if not TOPOS_TOPOLOGY.exists():
        return {
            "resolved": False,
            "pointer_id": pointer_id,
            "target": target,
            "error": f"Registre TOPOS introuvable : {TOPOS_TOPOLOGY}",
            "target_path": None,
            "target_exists": False,
        }

    try:
        import yaml

        with TOPOS_TOPOLOGY.open("r", encoding="utf-8") as f:
            topo = yaml.safe_load(f)

        # Recherche du nœud par ID ou nom
        nodes = topo.get("nodes", {}) if isinstance(topo, dict) else {}
        for node_id, node_data in nodes.items():
            if isinstance(node_data, dict):
                if (
                    node_data.get("name") == target
                    or node_data.get("id") == target
                    or node_id == target
                ):
                    resolved_path = node_data.get("local_path", "")
                    if resolved_path:
                        full_path = Path(resolved_path)
                        if not full_path.exists():
                            return {
                                "resolved": False,
                                "pointer_id": pointer_id,
                                "target": target,
                                "error": f"Cible introuvable : {full_path}",
                                "target_path": str(full_path),
                                "target_exists": False,
                            }
                        # Vérifier le hash si fourni
                        if validation_hash:
                            actual_hash = _compute_sha256(full_path)
                            if actual_hash != validation_hash:
                                return {
                                    "resolved": False,
                                    "pointer_id": pointer_id,
                                    "target": target,
                                    "error": f"Hash mismatch: attendu {validation_hash}, obtenu {actual_hash}",
                                    "target_path": str(full_path),
                                    "target_exists": True,
                                }
                        return {
                            "resolved": True,
                            "pointer_id": pointer_id,
                            "target": target,
                            "error": None,
                            "target_path": str(full_path),
                            "target_exists": True,
                        }

        return {
            "resolved": False,
            "pointer_id": pointer_id,
            "target": target,
            "error": f"Cible non trouvée dans le registre TOPOS : {target}",
            "target_path": None,
            "target_exists": False,
        }

    except Exception as e:
        return {
            "resolved": False,
            "pointer_id": pointer_id,
            "target": target,
            "error": f"Erreur lors de la résolution dynamique : {e}",
            "target_path": None,
            "target_exists": False,
        }


if __name__ == "__main__":
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description="Résolveur de pointeurs BDCP")
    parser.add_argument("pointer_file", nargs="?", help="Fichier JSON contenant le pointeur à résoudre")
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

    result = resolve_pointer(pointer)
    # Sortie machine unique : un seul JSON sur stdout, rien d'autre
    print(json.dumps(result, ensure_ascii=False))
    # Codes de sortie : 0 résolu, 2 non résolu, 3 (déjà géré ci-dessus) erreur interne
    sys.exit(0 if result.get("resolved") else 2)
