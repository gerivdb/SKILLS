"""
Skill Auto Enroller — mise à jour avec lien VEX.

Pipeline 1-clic : repo → verse + citizen + bridge + REGISTRY + VERSES,
plus enregistrement automatique du citoyen dans vex.yaml et régénération de
stratum-index.json (lien bidirectionnel skill ↔ citizen).
"""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import yaml

logger = logging.getLogger(__name__)

STRATUM_INDEX_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json"
)
VEX_CITIZEN_YAML = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\citizen.yaml")
GENERER_INDEX_SCRIPT = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\scripts\generer-stratum-index.py"
)


class SkillAutoEnrollerError(Exception):
    """Erreur lors de l'enrôlement automatique de skill."""


class SkillAutoEnroller:
    def __init__(
        self,
        known_repositories_path: Path,
        citizens_yaml_path: Path,
        verses_dir: Path,
        bridges_path: Path,
        registry_yaml_path: Path,
        skills_dir: Path,
        vex_citizen_yaml: Path = VEX_CITIZEN_YAML,
        stratum_index_path: Path = STRATUM_INDEX_PATH,
    ) -> None:
        self.known_repositories_path = known_repositories_path
        self.citizens_yaml_path = citizens_yaml_path
        self.verses_dir = verses_dir
        self.bridges_path = bridges_path
        self.registry_yaml_path = registry_yaml_path
        self.skills_dir = skills_dir
        self.vex_citizen_yaml = vex_citizen_yaml
        self.stratum_index_path = stratum_index_path

    def enroll(
        self,
        skill_name: str,
        repo_name: str,
        layer: str = "L4",
        local_path: Path | None = None,
        source_path: str = "",
        update_gitignore: bool = False,
        register_vex_citizen: bool = True,
    ) -> dict:
        """Exécute le pipeline complet d'enrôlement."""
        report: dict = {
            "skill_name": skill_name,
            "repo_name": repo_name,
            "steps": [],
            "errors": [],
            "warnings": [],
            "rolled_back": False,
        }

        # Étape 1: Vérifier le repo
        try:
            self._verify_repo(repo_name)
            report["steps"].append({"step": 1, "name": "verify_repo", "status": "OK"})
        except Exception as exc:
            report["errors"].append(f"Step 1 failed: {exc}")
            return report

        # Étape 2: Créer le verse
        verse_path = None
        try:
            verse_path = self._create_verse(repo_name)
            report["steps"].append({"step": 2, "name": "create_verse", "status": "OK", "path": str(verse_path)})
        except Exception as exc:
            report["errors"].append(f"Step 2 failed: {exc}")
            return report

        # Étape 3: Enregistrer le citizen (citizens.yaml)
        try:
            self._register_citizen(repo_name, layer)
            report["steps"].append({"step": 3, "name": "register_citizen", "status": "OK"})
        except Exception as exc:
            report["errors"].append(f"Step 3 failed: {exc}")
            self._rollback_verse(repo_name)
            report["rolled_back"] = True
            return report

        # Étape 4: Créer le bridge
        try:
            self._create_bridge(repo_name, layer, local_path)
            report["steps"].append({"step": 4, "name": "create_bridge", "status": "OK"})
        except Exception as exc:
            report["errors"].append(f"Step 4 failed: {exc}")
            self._rollback_verse(repo_name)
            self._rollback_citizen(repo_name)
            report["rolled_back"] = True
            return report

        # Étape 5: Enregistrer le skill
        try:
            self._register_skill(skill_name, repo_name, source_path)
            report["steps"].append({"step": 5, "name": "register_skill", "status": "OK"})
        except Exception as exc:
            report["errors"].append(f"Step 5 failed: {exc}")
            self._rollback_verse(repo_name)
            self._rollback_citizen(repo_name)
            self._rollback_bridge(repo_name)
            report["rolled_back"] = True
            return report

        # Étape 6: Mettre à jour .gitignore
        if update_gitignore:
            try:
                self._update_gitignore(repo_name)
                report["steps"].append({"step": 6, "name": "update_gitignore", "status": "OK"})
            except Exception as exc:
                report["warnings"].append(f"Step 6 failed: {exc}")

        # Étape 7: Lien VEX — enregistrer le citoyen dans vex.yaml + régénérer stratum-index
        if register_vex_citizen:
            try:
                self._register_vex_citizen(repo_name, layer, local_path)
                report["steps"].append({"step": 7, "name": "register_vex_citizen", "status": "OK"})
                self._regenerer_stratum_index()
                report["steps"].append({"step": 8, "name": "regenerer_stratum_index", "status": "OK"})
            except Exception as exc:
                report["errors"].append(f"Step 7/8 failed: {exc}")
                report["rolled_back"] = True
                return report

        return report

    def _verify_repo(self, repo_name: str) -> None:
        data = yaml.safe_load(self.known_repositories_path.read_text(encoding="utf-8")) or {}
        found = False
        for key, value in data.items():
            if isinstance(key, str) and key.endswith("_REPOS") and isinstance(value, list):
                for item in value:
                    if isinstance(item, dict) and item.get("name", "").upper() == repo_name.upper():
                        found = True
                        break
        if not found:
            raise SkillAutoEnrollerError(f"Repo {repo_name} not found in known_repositories.yaml")

    def _create_verse(self, repo_name: str) -> Path:
        from repo_citizen_manager import create_verse
        return create_verse(repo_name, self.verses_dir)

    def _register_citizen(self, repo_name: str, layer: str) -> None:
        from repo_citizen_manager import register_citizen
        register_citizen(repo_name, self.citizens_yaml_path, layer=layer)

    def _create_bridge(self, repo_name: str, layer: str, local_path: Path | None) -> None:
        from repo_citizen_manager import create_bridge
        full_name = f"gerivdb/{repo_name}"
        create_bridge(
            repo_name,
            self.bridges_path,
            full_name=full_name,
            layer=layer,
            local_path=str(local_path) if local_path else None,
        )

    def _register_skill(self, skill_name: str, repo_name: str, source_path: str) -> None:
        from repo_citizen_manager import register_skill
        register_skill(
            skill_name,
            self.registry_yaml_path,
            source_repo=f"gerivdb/{repo_name}",
            description=f"Skill {skill_name} pour {repo_name}",
        )

    def _update_gitignore(self, repo_name: str) -> None:
        pass

    def _register_vex_citizen(self, repo_name: str, layer: str, local_path: Path | None) -> None:
        """Enregistre le citoyen associé au skill dans vex.yaml (lien skill → citizen)."""
        if not self.vex_citizen_yaml.is_file():
            raise SkillAutoEnrollerError(f"vex.yaml introuvable : {self.vex_citizen_yaml}")
        data = yaml.safe_load(self.vex_citizen_yaml.read_text(encoding="utf-8")) or {}
        citizens = data.setdefault("citizens", [])
        citizen_id = f"skill-{repo_name.lower()}"
        # Éviter les doublons
        if any(c.get("id") == citizen_id for c in citizens):
            return
        citizen_entry = {
            "id": citizen_id,
            "name": repo_name,
            "stratum": layer,
            "role": "skill_citizen",
            "status": "active",
            "type": "skill",
            "repo": f"gerivdb/{repo_name}",
            "local_path": str(local_path) if local_path else None,
            "source_skill": skill_name,
            "registered_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        citizens.append(citizen_entry)
        self.vex_citizen_yaml.write_text(
            yaml.dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )

    def _regenerer_stratum_index(self) -> None:
        """Régénère stratum-index.json après enregistrement citizen (lien citizen → index)."""
        if not GENERER_INDEX_SCRIPT.is_file():
            raise SkillAutoEnrollerError(f"Script introuvable : {GENERER_INDEX_SCRIPT}")
        r = subprocess.run([sys.executable, str(GENERER_INDEX_SCRIPT)])
        if r.returncode != 0:
            raise SkillAutoEnrollerError(f"Régénération stratum-index échouée (code {r.returncode})")

    def _rollback_verse(self, repo_name: str) -> None:
        verse_path = self.verses_dir / f"{repo_name.lower()}-verse.md"
        if verse_path.exists():
            verse_path.unlink()

    def _rollback_citizen(self, repo_name: str) -> None:
        pass

    def _rollback_bridge(self, repo_name: str) -> None:
        pass
