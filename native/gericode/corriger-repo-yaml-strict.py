#!/usr/bin/env python3
"""
corriger-repo-yaml-strict.py — Corrige automatiquement les fichiers d'identité
(REPO.yaml / .repo-identity.yaml) pour les rendre conformes au schéma strict P2.

Ajoute additivement les clés requises manquantes sans écraser les existantes :
  strate, stratum, version, status, repo, name, type

Les valeurs par défaut sont déduites du stratum-index.json.

Usage :
    python corriger-repo-yaml-strict.py [--index <chemin>] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Chemins canoniques (explicites) ---
GOV = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")
SOT_DIR = GOV / "sot"
INDEX_DEFAULT = SOT_DIR / "stratum-index.json"

IDENTITY_NAMES = (".repo-identity.yaml", "REPO.yaml")
REQUIRED_KEYS = ("strate", "stratum", "version", "status", "repo", "name", "type")

DEFAULT_VERSION = "1.0.0"
DEFAULT_STATUS = "active"
DEFAULT_TYPE = "repo"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[corriger-repo-yaml-strict] FATAL: lecture {path} impossible : {exc}", file=sys.stderr)
        sys.exit(2)


def load_index(index_path: Path) -> dict[str, dict[str, Any]]:
    data = load_json(index_path)
    index_by_repo: dict[str, dict[str, Any]] = {}
    for ent in data.get("index", []):
        if not isinstance(ent, dict):
            continue
        repo = ent.get("repo")
        if repo:
            index_by_repo[repo] = ent
    return index_by_repo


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


def load_yaml_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def save_yaml_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def has_key_in_root(text: str, key: str) -> bool:
    """Détecte si une clé est présente en racine (indentation 0, pas commentaire)."""
    prefix = key + ":"
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            continue
        if stripped.startswith(prefix) or stripped.startswith(key + " :"):
            return True
    return False


def derive_missing_values(ent: dict[str, Any], text: str) -> dict[str, str]:
    """Déduit les valeurs par défaut pour les clés requises manquantes."""
    missing: dict[str, str] = {}
    name = ent.get("name") or ""
    repo = ent.get("repo") or ""
    stratum = ent.get("stratum") or ent.get("strate") or ""
    status = ent.get("status") or DEFAULT_STATUS
    entity_type = ent.get("entity_type") or DEFAULT_TYPE

    if not has_key_in_root(text, "name"):
        missing["name"] = name
    if not has_key_in_root(text, "strate"):
        missing["strate"] = stratum
    if not has_key_in_root(text, "stratum"):
        missing["stratum"] = stratum
    if not has_key_in_root(text, "version"):
        missing["version"] = DEFAULT_VERSION
    if not has_key_in_root(text, "status"):
        missing["status"] = status
    if not has_key_in_root(text, "repo"):
        missing["repo"] = repo
    if not has_key_in_root(text, "type"):
        missing["type"] = entity_type
    return missing


def insert_missing_keys(text: str, missing: dict[str, str]) -> str:
    """Insère les clés manquantes en début de fichier (après les commentaires d'en-tête)."""
    lines = text.splitlines()
    insert_at = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and not (line.startswith(" ") or line.startswith("\t")):
            insert_at = i
            break
    new_lines = list(lines)
    offset = 0
    for key in ("name", "strate", "stratum", "version", "status", "repo", "type"):
        if key in missing:
            new_lines.insert(insert_at + offset, f"{key}: {missing[key]}")
            offset += 1
    return "\n".join(new_lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Corrige les fichiers d'identité pour le schéma strict P2")
    parser.add_argument("--index", default=str(INDEX_DEFAULT), help="Chemin vers stratum-index.json")
    parser.add_argument("--dry-run", action="store_true", help="Affiche les corrections sans les appliquer")
    args = parser.parse_args()

    index_path = Path(args.index)
    index_by_repo = load_index(index_path)

    # Parcourir tous les dépôts du stratum-index et corriger leur fichier d'identité
    total = 0
    corrige = 0
    deja_conformes = 0
    sans_fichier = 0

    for repo, ent in index_by_repo.items():
        if not isinstance(ent, dict):
            continue
        status_ent = ent.get("status")
        if status_ent not in ("active", None):
            continue
        local_path = ent.get("local_path", "")
        if not local_path:
            continue
        p = Path(local_path)
        if not p.is_dir():
            sans_fichier += 1
            continue

        idfile = find_identity_file(local_path, ent.get("fichier_identite"))
        if idfile is None:
            sans_fichier += 1
            continue

        total += 1
        try:
            text = load_yaml_text(idfile)
        except OSError as exc:
            print(f"[corriger-repo-yaml-strict] ERREUR lecture {idfile}: {exc}", file=sys.stderr)
            continue

        missing = derive_missing_values(ent, text)
        if not missing:
            deja_conformes += 1
            continue

        if args.dry_run:
            print(f"[DRY-RUN] {repo}: ajout de {list(missing.keys())}")
            corrige += 1
            continue

        new_text = insert_missing_keys(text, missing)
        save_yaml_text(idfile, new_text)
        print(f"[CORRIGE] {repo}: +{list(missing.keys())}")
        corrige += 1

    print(f"\n[corriger-repo-yaml-strict] total={total} corrige={corrige} deja_conformes={deja_conformes} sans_fichier={sans_fichier}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
