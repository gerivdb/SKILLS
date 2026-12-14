#!/usr/bin/env python3
"""
stratum-index-engine — Indexation par strate des identites de depot gerivdb.

Parcours D:/DO/WEB/TOOLS/L{0-6}/*, lit chaque REPO.yaml et .repo-identity.yaml,
et produit un stratum-index.json consolide par strate.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

SEARCH_ROOT = Path("D:/DO/WEB/TOOLS")
STRATES = [
    "L0-CANON",
    "L1-INFRA",
    "L2-PLATFORM",
    "L3-CITIZENS",
    "L4-TOOLS",
    "L5-ARCHIVE",
    "L6-WORK",
]
IDENTITY_FILES = ("REPO.yaml", ".repo-identity.yaml")
CANONICAL_ORDER = ("strate", "stratum", "version")


class StratumIndexEngine:
    """Engine d'indexation des identites de depot par strate."""

    def __init__(
        self,
        search_root: Path = SEARCH_ROOT,
        output_path: Path | None = None,
    ) -> None:
        self.search_root = search_root
        self.output_path = output_path or (
            search_root
            / "L0-CANON"
            / "GOVERNANCE-HUB"
            / "sot"
            / "stratum-index.json"
        )

    def _extract_keys(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extrait strate/stratum/version depuis une donnees YAML."""
        return {
            key: data.get(key)
            for key in CANONICAL_ORDER
            if key in data
        }

    def _check_order(self, text: str, keys: dict[str, Any]) -> bool:
        """Verifie que strate apparait avant stratum avant version dans le texte source."""
        positions = []
        for key in CANONICAL_ORDER:
            if key in keys:
                idx = text.find(f"{key}:")
                positions.append(idx if idx != -1 else len(text))
            else:
                positions.append(len(text))
        return positions == sorted(positions)

    def _read_identity_file(self, file_path: Path) -> dict[str, Any] | None:
        """Lit un fichier d'identite et retourne ses metadonnees ou None."""
        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError:
            return None
        if not isinstance(data, dict):
            return None
        # Certains fichiers enveloppent sous une cle repo (ex: INFX)
        if "repos" in data and isinstance(data["repos"], dict):
            # Pas un identite de depot directe : ignorer
            return None
        keys = self._extract_keys(data)
        if not keys:
            return None
        order_ok = self._check_order(text, keys)
        return {
            "strate": keys.get("strate"),
            "stratum": keys.get("stratum"),
            "version": keys.get("version"),
            "order_ok": order_ok,
        }

    def _index_repo(self, repo_dir: Path) -> list[dict[str, Any]]:
        """Indexe tous les fichiers d'identite d'un depot."""
        entries: list[dict[str, Any]] = []
        repo_name = repo_dir.name
        for fname in IDENTITY_FILES:
            file_path = repo_dir / fname
            if not file_path.exists():
                continue
            meta = self._read_identity_file(file_path)
            if meta is None:
                continue
            entries.append(
                {
                    "repo": f"gerivdb/{repo_name}",
                    "path": str(repo_dir).replace("\\", "/"),
                    "file": fname,
                    **meta,
                }
            )
        return entries

    def build(self) -> dict[str, Any]:
        """Construit l'index complet par strate."""
        strates_index: dict[str, list[dict[str, Any]]] = {}
        total_repos = 0
        total_files = 0
        missing_strate = 0
        missing_stratum = 0
        missing_version = 0
        order_ko = 0

        for stratum in STRATES:
            stratum_path = self.search_root / stratum
            entries: list[dict[str, Any]] = []
            if stratum_path.exists() and stratum_path.is_dir():
                for repo_dir in sorted(stratum_path.iterdir()):
                    if not repo_dir.is_dir():
                        continue
                    repo_entries = self._index_repo(repo_dir)
                    if repo_entries:
                        total_repos += 1
                        total_files += len(repo_entries)
                        for e in repo_entries:
                            if not e.get("strate"):
                                missing_strate += 1
                            if not e.get("stratum"):
                                missing_stratum += 1
                            if not e.get("version"):
                                missing_version += 1
                            if not e.get("order_ok"):
                                order_ko += 1
                        entries.extend(repo_entries)
            strates_index[stratum] = entries

        index = {
            "generated_at_utc": datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),
            "search_root": str(self.search_root).replace("\\", "/"),
            "strates": strates_index,
            "summary": {
                "total_repos": total_repos,
                "total_files_indexed": total_files,
                "missing_strate": missing_strate,
                "missing_stratum": missing_stratum,
                "missing_version": missing_version,
                "order_ko": order_ko,
            },
        }
        return index

    def save(self, index: dict[str, Any]) -> None:
        """Sauvegarde l'index en JSON UTF-8."""
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(
            json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def main() -> None:
    engine = StratumIndexEngine()
    index = engine.build()
    engine.save(index)
    print(
        f"stratum-index-engine: {index['summary']['total_repos']} depots, "
        f"{index['summary']['total_files_indexed']} fichiers indexés, "
        f"order_ko={index['summary']['order_ko']}"
    )


if __name__ == "__main__":
    main()
