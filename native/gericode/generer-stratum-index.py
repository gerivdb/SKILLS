#!/usr/bin/env python3
"""
generer-stratum-index.py — Génère stratum-index.json depuis le SOT (known_repositories.yaml + sous-manifests sot/*.yaml).

Pour chaque dépôt référencé, résout le chemin du fichier d'identité (fichier_identite ou REPO.yaml / .repo-identity.yaml),
vérifie la présence de stratum et version en racine, et produit un index cohérent.

Usage :
    python generer-stratum-index.py
    python generer-stratum-index.py --output <chemin>
    python generer-stratum-index.py --known-repos <chemin>

    Sortie :
        D:/DO/WEB/TOOLS/L0-CANON/GOVERNANCE-HUB/sot/stratum-index.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Chemins canoniques (explicites) ---
GOV = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")
KNOWN_REPOS_DEFAULT = GOV / "known_repositories.yaml"
SOT_DIR = GOV / "sot"
OUTPUT_DEFAULT = SOT_DIR / "stratum-index.json"

IDENTITY_NAMES = (".repo-identity.yaml", "REPO.yaml")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_yaml(path: Path) -> Any:
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        print(f"[generer-stratum-index] FATAL: module yaml indisponible : {exc}", file=sys.stderr)
        sys.exit(2)
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        print(f"[generer-stratum-index] FATAL: fichier introuvable : {path}", file=sys.stderr)
        sys.exit(2)
    except Exception as exc:
        print(f"[generer-stratum-index] FATAL: YAML invalide {path} : {exc}", file=sys.stderr)
        sys.exit(2)


def load_known_repos(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    sub_manifests = data.get("sub_manifests", [])
    if not isinstance(sub_manifests, list):
        sub_manifests = []
    return {
        "known_repos": data.get("repos", []) or [],
        "sub_manifests": sub_manifests,
    }


def load_submanifest(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    return {
        "strate": data.get("strate"),
        "stratum": data.get("stratum"),
        "repos": data.get("repos", []) or [],
    }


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


def has_root_keys(text: str) -> tuple[bool, bool]:
    """Détecte stratum et version en racine (indentation 0, pas de commentaire)."""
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


def derive_stratum_from_path(local_path: str) -> str:
    """Déduit la strate depuis le répertoire parent (ex: .../L3-CITIZENS/LLUX -> L3-CITIZENS)."""
    p = Path(local_path)
    parts = p.parts
    for part in parts:
        if part in ("L0-CANON", "L1-INFRA", "L2-PLATFORM", "L3-CITIZENS", "L4-TOOLS", "L5-ARCHIVE", "L6-WORK", "exceptions", "external", "forks"):
            return part
    return "L0-CANON"


def build_index(known: dict[str, Any]) -> dict[str, Any]:
    index: list[dict[str, Any]] = []

    for ent in known.get("sub_manifests", []):
        sub_path = ent.get("file")
        if not sub_path:
            continue
        sub_full = GOV / sub_path
        if not sub_full.is_file():
            continue
        sub = load_submanifest(sub_full)
        sub_strate = sub.get("strate") or ent.get("strate")

        for repo_ent in sub.get("repos", []):
            if not isinstance(repo_ent, dict):
                continue
            repo = repo_ent.get("repo", "")
            name = repo_ent.get("name", "")
            local_path = repo_ent.get("local_path", "")
            status = repo_ent.get("status", "active")
            entity_type = repo_ent.get("entity_type", "REPO")
            strate = repo_ent.get("strate") or repo_ent.get("stratum") or sub_strate
            stratum = repo_ent.get("stratum") or strate
            fichier_identite = repo_ent.get("fichier_identite")

            entry: dict[str, Any] = {
                "name": name,
                "repo": repo,
                "local_path": local_path,
                "strate": strate,
                "stratum": stratum,
                "version": None,
                "status": status,
                "entity_type": entity_type,
                "source_file": sub_path,
                "fichier_identite": fichier_identite,
                "conforme": False,
                "raison": None,
            }

            # Vérifier la présence de stratum/version en racine du fichier d'identité
            if local_path:
                p = Path(local_path)
                if p.is_dir():
                    idfile = find_identity_file(local_path, fichier_identite)
                    if idfile is None:
                        entry["conforme"] = False
                        entry["raison"] = "aucun fichier d'identité (.repo-identity.yaml / REPO.yaml)"
                    else:
                        try:
                            text = idfile.read_text(encoding="utf-8")
                            has_stratum, has_version = has_root_keys(text)
                            entry["conforme"] = has_stratum and has_version
                            entry["fichier_identite"] = idfile.name
                            if not has_stratum:
                                entry["raison"] = "clé stratum manquante en racine"
                            if not has_version:
                                entry["raison"] = (entry["raison"] + "; " if entry["raison"] else "") + "clé version manquante en racine"
                            entry["version"] = None  # sera lu si présent
                        except OSError as exc:
                            entry["conforme"] = False
                            entry["raison"] = f"lecture impossible : {exc}"
                else:
                    entry["conforme"] = False
                    entry["raison"] = "local_path absent du disque"
            else:
                entry["conforme"] = False
                entry["raison"] = "local_path manquant"

            index.append(entry)

    total = len(index)
    conformes = sum(1 for e in index if e.get("conforme"))
    non_conformes = total - conformes

    return {
        "generated_at_utc": now_utc(),
        "source": "known_repositories.yaml + sous-manifests sot/ (via generer-stratum-index.py)",
        "total_depots": total,
        "conformes": conformes,
        "non_conformes": non_conformes,
        "index": index,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Génère stratum-index.json depuis le SOT")
    parser.add_argument("--known-repos", default=str(KNOWN_REPOS_DEFAULT), help="Chemin vers known_repositories.yaml")
    parser.add_argument("--output", default=str(OUTPUT_DEFAULT), help="Chemin du fichier de sortie stratum-index.json")
    args = parser.parse_args()

    known_repos_path = Path(args.known_repos)
    output_path = Path(args.output)

    known = load_known_repos(known_repos_path)
    index_data = build_index(known)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(index_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(
        f"[generer-stratum-index] index généré : {output_path} "
        f"({index_data['total_depots']} dépôts, {index_data['conformes']} conformes, {index_data['non_conformes']} non conformes)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
