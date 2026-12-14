#!/usr/bin/env python3
"""
strate-stratum-version-corrector — Correction de l'ordre canonique strate/stratum/version.

Lit stratum-index.json, identifie les entites non conformes, et corrige chaque
fichier cible : ajoute les cles manquantes (stratum, version) et reordonne pour
respecter strate -> stratum -> version. Valide yaml.safe_load apres chaque edit.
Mode HOTL : ajout uniquement, pas de suppression sauf reordre de clefs.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

DEFAULT_VERSION = "1.0.0"
CANONICAL_ORDER = ("strate", "stratum", "version")

STRATA_ENUM_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json"
)
STRATUM_NORMALIZATION = {
    "L0": "L0-CANON",
    "L4": "L4-TOOLS",
    "L1_CAUSALITY": "L1-INFRA",
    "L4-DEVTOOLS": "L4-TOOLS",
}
VALID_STATUSES = ("active", "dormant", "archived")


class StratumCorrector:
    """Correcteur de l'ordre canonique strate/stratum/version."""

    def __init__(
        self,
        index_path: Path,
        dry_run: bool = False,
    ) -> None:
        self.index_path = index_path
        self.dry_run = dry_run
        self.index = json.loads(index_path.read_text(encoding="utf-8"))
        self.strata_enum = self._load_strata_enum()
        self.report: list[dict[str, Any]] = []

    def _extract_value(self, lines: list[str], key: str) -> str | None:
        """Extrait la valeur d'une ligne `key: value`."""
        pattern = re.compile(rf"^{re.escape(key)}:\s*(.*)$")
        for line in lines:
            m = pattern.match(line)
            if m:
                return m.group(1).strip()
        return None

    def _line_index(self, lines: list[str], key: str) -> int | None:
        pattern = re.compile(rf"^{re.escape(key)}:\s*")
        for i, line in enumerate(lines):
            if pattern.match(line):
                return i
        return None

    def _remove_key_lines(self, lines: list[str], key: str) -> list[str]:
        pattern = re.compile(rf"^{re.escape(key)}:\s*")
        return [l for l in lines if not pattern.match(l)]

    def _insert_after(self, lines: list[str], anchor_key: str, new_line: str) -> list[str]:
        """Insere new_line juste apres la ligne anchor_key:."""
        pattern = re.compile(rf"^{re.escape(anchor_key)}:\s*")
        for i, line in enumerate(lines):
            if pattern.match(line):
                return lines[: i + 1] + [new_line] + lines[i + 1 :]
        # Ancrage absent : ajouter a la fin
        return lines + [new_line]

    def correct_file(self, file_path: Path, entry: dict[str, Any]) -> dict[str, Any]:
        """Corrige un fichier d'identite. Retourne le rapport de correction."""
        file_report = {
            "file": str(file_path),
            "entry": entry,
            "actions": [],
            "valid": False,
            "error": None,
        }

        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            file_report["error"] = f"Read error: {exc}"
            self.report.append(file_report)
            return file_report

        lines = text.splitlines()

        # Valeurs actuelles
        strate_val = self._extract_value(lines, "strate")
        stratum_val = self._extract_value(lines, "stratum")
        version_val = self._extract_value(lines, "version")

        # Valeurs par defaut si manquantes
        if not strate_val:
            # Pas de strate : on ne peut pas deviner le stratum par defaut
            file_report["error"] = "strate manquante, correction impossible"
            self.report.append(file_report)
            return file_report

        if not stratum_val:
            stratum_val = strate_val
            file_report["actions"].append(f"ajoute stratum: {stratum_val}")

        if not version_val:
            version_val = DEFAULT_VERSION
            file_report["actions"].append(f"ajoute version: {version_val}")

        # Normalisation des valeurs hors enum (strate et stratum)
        normalized_strate = self._normalize_stratum(strate_val)
        normalized_stratum = self._normalize_stratum(stratum_val)
        if normalized_strate != strate_val:
            file_report["actions"].append(
                f"normalise strate: '{strate_val}' -> '{normalized_strate}'"
            )
            strate_val = normalized_strate
        if normalized_stratum != stratum_val:
            file_report["actions"].append(
                f"normalise stratum: '{stratum_val}' -> '{normalized_stratum}'"
            )
            stratum_val = normalized_stratum

        # Validation du statut et du repo
        status_val = self._extract_value(lines, "status")
        repo_val = self._extract_value(lines, "repo")
        status_errors = self._validate_status(status_val)
        repo_errors = self._validate_repo(repo_val)
        if status_errors:
            file_report["actions"].extend(
                [f"status : {e}" for e in status_errors]
            )
        if repo_errors:
            file_report["actions"].extend(
                [f"repo : {e}" for e in repo_errors]
            )

        # Verifier si l'ordre est deja correct et toutes les clees presentes
        order_ok = entry.get("order_ok", False)
        has_all = bool(strate_val and stratum_val and version_val)

        if order_ok and has_all and not self._needs_reorder(lines):
            file_report["valid"] = True
            self.report.append(file_report)
            return file_report

        # Reconstruire les lignes dans l'ordre canonique
        new_lines = []
        for line in lines:
            stripped = line.strip()
            key_match = re.match(r"^(\w+):\s*", stripped)
            if key_match and key_match.group(1) in CANONICAL_ORDER:
                continue  # On reconstruira ces lignes
            new_lines.append(line)

        # Inserer dans l'ordre canonique a l'endroit du premier cle canonique trouve,
        # ou au debut du fichier si aucune.
        canonical_block = [
            f"strate: {strate_val}",
            f"stratum: {stratum_val}",
            f"version: {version_val}",
        ]

        insert_pos = 0
        for i, line in enumerate(new_lines):
            if line.strip() and not line.strip().startswith("#"):
                insert_pos = i
                break
        new_lines = new_lines[:insert_pos] + canonical_block + new_lines[insert_pos:]

        new_text = "\n".join(new_lines)
        # S'assurer que le fichier se termine par un newline
        if not new_text.endswith("\n"):
            new_text += "\n"

        if not self.dry_run:
            backup = file_path.with_suffix(file_path.suffix + ".bak")
            backup.write_text(text, encoding="utf-8")
            file_path.write_text(new_text, encoding="utf-8")

        # Valider le YAML
        try:
            yaml.safe_load(new_text)
            file_report["valid"] = True
        except yaml.YAMLError as exc:
            file_report["error"] = f"YAML invalide apres correction: {exc}"
            file_report["valid"] = False

        self.report.append(file_report)
        return file_report

    def _needs_reorder(self, lines: list[str]) -> bool:
        """Verifie si l'ordre canonique est respecte dans les lignes."""
        positions = {}
        for key in CANONICAL_ORDER:
            idx = self._line_index(lines, key)
            if idx is not None:
                positions[key] = idx
        ordered_keys = [k for k in CANONICAL_ORDER if k in positions]
        return [positions[k] for k in ordered_keys] == sorted(
            positions[k] for k in ordered_keys
        )

    def _load_strata_enum(self) -> set[str]:
        """Charge l'enum des strates depuis strata-enum.json."""
        try:
            data = json.loads(STRATA_ENUM_PATH.read_text(encoding="utf-8"))
            return set(data.get("strates", []))
        except Exception:
            return set()

    def _normalize_stratum(self, value: str | None) -> str | None:
        """Normalise une valeur de stratum/strate vers la valeur canonique."""
        if value is None:
            return None
        if value in self.strata_enum:
            return value
        return STRATUM_NORMALIZATION.get(value, value)

    def _validate_status(self, value: str | None) -> list[str]:
        """Valide le statut d'un depot."""
        errors: list[str] = []
        if value is None:
            errors.append("status manquant")
        elif value not in VALID_STATUSES:
            errors.append(f"status invalide : '{value}' (valeurs valides : {VALID_STATUSES})")
        return errors

    def _validate_repo(self, value: Any) -> list[str]:
        """Valide que repo est une string, jamais un dict."""
        errors: list[str] = []
        if value is None:
            errors.append("repo manquant")
        elif not isinstance(value, str):
            errors.append(f"repo n'est pas une string (type : {type(value).__name__})")
        return errors

    def correct_all(self) -> dict[str, Any]:
        """Corrige toutes les entites non conformes de l'index."""
        strates = self.index.get("strates", {})
        corrected = 0
        valid = 0
        errors = 0

        for stratum, entries in strates.items():
            for entry in entries:
                file_path = Path(entry["path"]) / entry["file"]
                if not file_path.exists():
                    continue
                needs_correction = (
                    not entry.get("order_ok", True)
                    or not entry.get("strate")
                    or not entry.get("stratum")
                    or not entry.get("version")
                )
                if not needs_correction:
                    continue
                self.correct_file(file_path, entry)
                corrected += 1
                last = self.report[-1]
                if last["valid"]:
                    valid += 1
                else:
                    errors += 1

        report = {
            "generated_at_utc": datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),
            "index_path": str(self.index_path),
            "dry_run": self.dry_run,
            "corrected": corrected,
            "valid": valid,
            "errors": errors,
            "details": self.report,
        }
        return report

    def save_report(self, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(self.report, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def main() -> None:
    index_path = Path(
        "D:/DO/WEB/TOOLS/L0-CANON/GOVERNANCE-HUB/sot/stratum-index.json"
    )
    corrector = StratumCorrector(index_path, dry_run=False)
    report = corrector.correct_all()
    print(
        f"strate-stratum-version-corrector: {report['corrected']} corrige, "
        f"{report['valid']} valides, {report['errors']} erreurs"
    )
    report_path = Path(
        "D:/DO/WEB/TOOLS/L0-CANON/GOVERNANCE-HUB/sot/correction-report.json"
    )
    corrector.save_report(report_path)
    print(f"Rapport: {report_path}")


if __name__ == "__main__":
    main()
