#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill_loader_safe.py — Wrapper sûr du chargeur dynamique de skills.
Chemin canonique : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill_loader_safe.py
WAL : 0x243
IntentHash : 0xSKILL_LOADER_SAFE_20261129

Expose uniquement load_skill(skill_id) sans dépendance aux managers internes
manquant de skill_loader.py. Définit sa propre classe Skill minimale pour
éviter l'import manquant de managers.skill_registry.Skill.

Usage :
    from skill_loader_safe import load_skill
    instance = load_skill("verbatim-extraction-gate")
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import logging
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# --- Chemin M3_CORE pour validate_contract ---
M3_CORE_PATH = Path(r"D:\DO\WEB\TOOLS\L0-CANON\BRAIN\libs")
if str(M3_CORE_PATH) not in sys.path:
    sys.path.insert(0, str(M3_CORE_PATH))

log = logging.getLogger("skill.safe_loader")

# --- Chemins absolus (Explicit Path Compliance) ---
SKILLS_ROOT = Path("D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS")
REGISTRY_PATH = SKILLS_ROOT / "REGISTRY.yaml"
SKILLS_INDEX_PATH = SKILLS_ROOT / "skills-index.json"

WAL_ID = "0x243"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Skill:
    """Déclaration minimale d'un skill — indépendante de managers.skill_registry."""
    id: str
    name: str
    description: str = ""
    version: str = "1.0.0"
    status: str = "active"
    source: str = "native"
    source_repo: str = "gerivdb/SKILLS"
    path: str = ""
    created: Optional[str] = None
    updated: Optional[str] = None
    author: str = "gerivdb"
    license: str = "MIT"
    type: str = "domain"
    triggers: list = field(default_factory=list)
    domain: str = "general"
    phi_weight: float = 0.005
    assimilation_status: str = "N/A"
    intent_hash: Optional[str] = None
    layer: str = "L4-TOOLS"


@dataclass
class LoadedSkill:
    skill: Skill
    instance: Any
    loaded_at: datetime
    load_count: int = 0


class SafeSkillLoader:
    """
    Chargeur dynamique de skills sans dépendance interne.
    Lit REGISTRY.yaml pour résoudre les métadonnées, charge le module à la demande.
    """

    def __init__(self, registry_path: Path = REGISTRY_PATH, max_loaded: int = 5):
        self.registry_path = registry_path
        self.max_loaded = max_loaded
        self._registry: dict[str, dict] = {}
        self._loaded: dict[str, LoadedSkill] = {}
        self._load_registry()

    def _load_registry(self) -> None:
        """Charge REGISTRY.yaml en mémoire."""
        try:
            import yaml  # type: ignore
        except ImportError:
            log.warning("PyYAML non disponible, utilisation du fallback JSON")
            self._load_registry_json()
            return

        if not self.registry_path.exists():
            log.warning("REGISTRY.yaml introuvable : %s", self.registry_path)
            return

        raw = self.registry_path.read_text(encoding="utf-8", errors="replace")

        # Pre-processing : inserer des separateurs --- avant les sections
        # de premier niveau (- id:, - name:, metadata: a la colonne 0)
        processed_lines = []
        for line in raw.splitlines():
            if line.startswith("- id:") or line.startswith("- name:") or line.startswith("metadata:"):
                processed_lines.append("---")
            processed_lines.append(line)
        processed_raw = "\n".join(processed_lines)

        try:
            docs = list(yaml.safe_load_all(processed_raw))
        except yaml.YAMLError:
            log.error("Impossible de parser REGISTRY.yaml meme avec pre-processing, bascule sur le fallback JSON skills-index.json")
            self._load_registry_json()
            return

        skills_list = []
        for doc in docs:
            if isinstance(doc, dict):
                registry = doc.get("registry", {})
                if isinstance(registry, dict):
                    skills_list.extend(registry.get("skills", []))
                skills_list.extend(doc.get("skills", []))
                skills_list.extend(doc.get("items", []))
            elif isinstance(doc, list):
                skills_list.extend(doc)

        for entry in skills_list:
            if not isinstance(entry, dict):
                continue
            sid = entry.get("id") or entry.get("name", "")
            if sid:
                self._registry[sid] = entry

        log.info("[SAFE_LOADER] %d skills enregistres dans le registre", len(self._registry))

    def _load_registry_json(self) -> None:
        """Fallback : lit skills-index.json si REGISTRY.yaml indisponible."""
        if SKILLS_INDEX_PATH.exists():
            with SKILLS_INDEX_PATH.open("r", encoding="utf-8") as f:
                data = json.load(f)
            skills = data.get("skills", {})
            for sid, entry in skills.items():
                self._registry[sid] = entry if isinstance(entry, dict) else {"name": sid}
            log.info("[SAFE_LOADER] %d skills indexés (fallback JSON)", len(self._registry))

    def list_skills(self) -> list[str]:
        """Retourne la liste des IDs de skills connus."""
        return sorted(self._registry.keys())

    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """Résout un skill depuis le registre."""
        entry = self._registry.get(skill_id)
        if entry is None:
            return None

        path = entry.get("path", "")
        # Normalisation du chemin relatif vers absolu
        p = Path(path)
        if not p.is_absolute():
            p = SKILLS_ROOT / p

        triggers = entry.get("triggers", [])
        if isinstance(triggers, str):
            triggers = [triggers]

        return Skill(
            id=entry.get("id", skill_id),
            name=entry.get("name", skill_id),
            description=entry.get("description", ""),
            version=entry.get("version", "1.0.0"),
            status=entry.get("status", "active"),
            source=entry.get("source", "native"),
            source_repo=entry.get("source_repo", "gerivdb/SKILLS"),
            path=str(p),
            created=entry.get("created"),
            updated=entry.get("updated"),
            author=entry.get("author", "gerivdb"),
            license=entry.get("license", "MIT"),
            type=entry.get("type", "domain"),
            triggers=triggers,
            domain=entry.get("domain", "general"),
            phi_weight=float(entry.get("phi_weight", 0.005)),
            assimilation_status=entry.get("assimilation_status", "N/A"),
            intent_hash=entry.get("intent_hash"),
            layer=entry.get("layer", "L4-TOOLS"),
        )

    def load(self, skill_id: str) -> Any:
        """Charge un skill à la demande. Retourne l'instance/module."""
        if skill_id in self._loaded:
            self._loaded[skill_id].load_count += 1
            return self._loaded[skill_id].instance

        if len(self._loaded) >= self.max_loaded:
            self._evict_least_used()

        skill = self.get_skill(skill_id)
        if skill is None:
            raise KeyError(f"Skill inconnu dans le registre : {skill_id}")

        # --- Validation M3-TREE avant exécution (Q3) ---
        from m3_core import validate_contract
        skill_repo_path = str(Path(skill.path).parent)
        contract_result = validate_contract(skill_repo_path)
        if not contract_result["valid"]:
            raise ValueError(
                f"Skill {skill_id} viole le contrat M3-TREE: "
                f"{'; '.join(contract_result['errors'])}"
            )
        log.debug(
            "[SAFE_LOADER] M3-TREE validé pour %s: valid=%s, errors=%d, warnings=%d",
            skill_id, contract_result["valid"],
            len(contract_result["errors"]), len(contract_result["warnings"]),
        )

        instance = self._load_skill_module(skill)

        self._loaded[skill_id] = LoadedSkill(
            skill=skill,
            instance=instance,
            loaded_at=datetime.now(),
            load_count=1,
        )

        log.info("[SAFE_LOADER] Skill chargé : %s (path=%s)", skill_id, skill.path)
        return instance

    def _load_skill_module(self, skill: Skill) -> Any:
        """Charge dynamiquement le module d'un skill depuis son fichier .py."""
        skill_path = Path(skill.path)

        # Si le path pointe vers un .md, chercher le .py associé
        if skill_path.suffix == ".md":
            candidate = skill_path.parent / f"{skill.name.replace('-', '_')}.py"
            if candidate.exists():
                skill_path = candidate
            else:
                # Skill sans code : retourne un proxy déclaratif
                return type(skill.name, (), {
                    "skill": skill,
                    "capabilities": skill.triggers,
                    "declare_only": True,
                })()

        if not skill_path.exists():
            # Tenter de trouver le module dans le dossier du skill
            skill_dir = skill_path.parent
            if skill_dir.is_dir():
                for py_file in skill_dir.glob("*.py"):
                    if skill.name.replace("-", "_") in py_file.stem:
                        skill_path = py_file
                        break

        if not skill_path.exists():
            return type(skill.name, (), {
                "skill": skill,
                "capabilities": skill.triggers,
                "declare_only": True,
            })()

        spec = importlib.util.spec_from_file_location(skill.name, skill_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Impossible de créer le spec pour {skill_path}")

        module = importlib.util.module_from_spec(spec)
        module_name = skill.name.replace("-", "_")
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        return module

    def _evict_least_used(self) -> None:
        """Décharge le skill le moins utilisé."""
        if not self._loaded:
            return
        sorted_skills = sorted(
            self._loaded.values(),
            key=lambda x: x.load_count,
        )
        victim = sorted_skills[0]
        del self._loaded[victim.skill.id]
        log.debug("[SAFE_LOADER] Éviction : %s", victim.skill.id)

    def unload(self, skill_id: str) -> None:
        """Décharge un skill de la mémoire."""
        self._loaded.pop(skill_id, None)

    def is_loaded(self, skill_id: str) -> bool:
        return skill_id in self._loaded

    def status(self) -> dict:
        return {
            "loaded": len(self._loaded),
            "max": self.max_loaded,
            "registry_size": len(self._registry),
            "skills": [
                {
                    "name": ls.skill.name,
                    "id": ls.skill.id,
                    "loaded_at": ls.loaded_at.isoformat(),
                    "load_count": ls.load_count,
                }
                for ls in self._loaded.values()
            ],
        }


# Instance globale pour usage rapide
SAFE_LOADER = SafeSkillLoader()


def load_skill(skill_id: str) -> Any:
    """Point d'entrée unique : charge un skill par son ID."""
    return SAFE_LOADER.load(skill_id)


def get_skill(skill_id: str) -> Optional[Skill]:
    """Retourne la déclaration d'un skill sans le charger."""
    return SAFE_LOADER.get_skill(skill_id)


def list_skills() -> list[str]:
    """Liste tous les IDs de skills enregistrés."""
    return SAFE_LOADER.list_skills()


def seal_result(skill_id: str, result: Any, ok: bool = True) -> dict:
    """Scelle un résultat d'exécution avec WAL 0x243 et hash SHA-256."""
    payload = json.dumps(result, sort_keys=True, ensure_ascii=False).encode("utf-8")
    result_hash = hashlib.sha256(payload).hexdigest()
    return {
        "ok": ok,
        "wal": WAL_ID,
        "seal": f"WAL-{WAL_ID}",
        "timestamp_utc": utc_now_iso(),
        "skill_id": skill_id,
        "result": result,
        "hash_sha256": result_hash,
    }


if __name__ == "__main__":
    import argparse

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    )

    parser = argparse.ArgumentParser(description="Safe Skill Loader")
    parser.add_argument("skill_id", help="ID du skill à charger")
    parser.add_argument("--list", action="store_true", help="Lister tous les skills")
    args = parser.parse_args()

    if args.list:
        for sid in list_skills():
            print(sid)
    else:
        try:
            instance = load_skill(args.skill_id)
            print(json.dumps(seal_result(args.skill_id, {"loaded": True}), indent=2, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            print(json.dumps(seal_result(args.skill_id, {"error": str(exc)}, ok=False), indent=2, ensure_ascii=False))
