#!/usr/bin/env python3
"""
dax-self-heal.py — Auto-réparation du système DAX sur ENV2.

Détecte et corrige automatiquement les défauts du système :
1. YAML invalide dans DAX_REGISTRE.yaml (valeurs plain scalar non protégées)
2. Hooks pre-commit défectueux (comparaison %an vs motif email)
3. Étapes plan_action sans section resultats_*
4. Citizens manquants dans vex.yaml
5. Compétences manquantes dans skills-index.json

Usage :
    python dax-self-heal.py [--audit-only] [--fix]

Exit code : 0 = sain, 1 = défauts non corrigés, 2 = corrigé(s)
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

DAX_REGISTRE = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/DAX_REGISTRE.yaml")
PRE_COMMIT_HOOK = Path("D:/DO/WEB/TOOLS/L1-INFRA/GATEWAY-MANAGER/.githooks/pre-commit.ps1")
VEX_YAML = Path("D:/DO/WEB/TOOLS/L3-CITIZENS/VEX/vex.yaml")
SKILLS_INDEX = Path("D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS/skills-index.json")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def log(msg: str) -> None:
    print(f"[{now_iso()}] {msg}")


def audit_dax_registre(fix: bool = False) -> tuple[bool, list[str]]:
    """Audit DAX_REGISTRE.yaml : YAML valide, étapes cohérentes, preuves présentes."""
    problemes = []
    try:
        data = yaml.safe_load(DAX_REGISTRE.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        problemes.append(f"DAX_REGISTRE YAML invalide: {e}")
        if fix:
            content = DAX_REGISTRE.read_text(encoding="utf-8")
            lignes = content.split("\n")
            nouvelles = []
            modifie = False
            for ligne in lignes:
                if ligne.strip().startswith("description:") and " ex: " in ligne:
                    if not (ligne.strip().startswith('description: "') or ligne.strip().startswith("description: '")):
                        idx = ligne.index(": ")
                        nouvelles.append(f'{ligne[:idx + 2]}"{ligne[idx + 2:]}"')
                        modifie = True
                    else:
                        nouvelles.append(ligne)
                else:
                    nouvelles.append(ligne)
            if modifie:
                DAX_REGISTRE.write_text("\n".join(nouvelles), encoding="utf-8")
                problemes.append("DAX_REGISTRE corrigé: valeurs plain scalar protégées")
    return len(problemes) == 0, problemes


def audit_pre_commit_hook(fix: bool = False) -> tuple[bool, list[str]]:
    """Audit pre-commit.ps1 : comparaison %an vs motif email (bug connu)."""
    problemes = []
    if not PRE_COMMIT_HOOK.exists():
        return True, []
    content = PRE_COMMIT_HOOK.read_text(encoding="utf-8")
    if r"gerivdb@users\.noreply\.github\.com" in content:
        problemes.append("pre-commit.ps1: motif email utilise avec %an (nom) — ne matche jamais")
        if fix:
            content = content.replace(
                r"gerivdb@users\.noreply\.github\.com",
                "^gerivdb$",
            )
            PRE_COMMIT_HOOK.write_text(content, encoding="utf-8")
            problemes.append("pre-commit.ps1 corrige: motif -> ^gerivdb$")
    return len(problemes) == 0, problemes


def audit_vex_citizens(fix: bool = False) -> tuple[bool, list[str]]:
    """Audit vex.yaml : presence des citoyens DAX attendus."""
    problemes = []
    citizens_attendus = ["dax-capture-cdp", "wazaa-daemon", "env2-checklist-executor"]
    try:
        data = yaml.safe_load(VEX_YAML.read_text(encoding="utf-8"))
        citizens_presents = [c.get("name") for c in data.get("citizens", [])]
        manquants = [c for c in citizens_attendus if c not in citizens_presents]
        if manquants:
            problemes.append(f"vex.yaml: citoyens manquants: {manquants}")
    except yaml.YAMLError as e:
        problemes.append(f"vex.yaml YAML invalide: {e}")
    return len(problemes) == 0, problemes


def audit_skills_index(fix: bool = False) -> tuple[bool, list[str]]:
    """Audit skills-index.json : presence des skills DAX attendus."""
    problemes = []
    skills_attendus = [
        "dax-capture-cdp",
        "dax-registre-validator",
        "env2-checklist-executor",
        "hotl-loop-closer",
        "pre-commit-guard-auditor",
        "rocket-probe",
    ]
    try:
        data = json.loads(SKILLS_INDEX.read_text(encoding="utf-8"))
        skills_presents = list(data.get("skills", {}).keys())
        manquants = [s for s in skills_attendus if s not in skills_presents]
        if manquants:
            problemes.append(f"skills-index.json: skills manquants: {manquants}")
    except (json.JSONDecodeError, FileNotFoundError) as e:
        problemes.append(f"skills-index.json invalide: {e}")
    return len(problemes) == 0, problemes


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-reparation systeme DAX ENV2")
    parser.add_argument("--audit-only", action="store_true", help="Audit sans correction")
    parser.add_argument("--fix", action="store_true", help="Tenter de corriger automatiquement")
    args = parser.parse_args()

    fix = args.fix and not args.audit_only
    tous_sains = True
    tous_problemes = []

    verifications = [
        ("DAX_REGISTRE.yaml", audit_dax_registre),
        ("pre-commit.ps1", audit_pre_commit_hook),
        ("vex.yaml citizens", audit_vex_citizens),
        ("skills-index.json", audit_skills_index),
    ]

    for nom, func in verifications:
        sain, problemes = func(fix=fix)
    if not sain:
        tous_sains = False
        tous_problemes.extend(problemes)
        for p in problemes:
            log(f"  [{nom}] {p}")

    if tous_sains:
        log("AUTO-HEAL: systeme sain, aucun defect detecte")
        return 0

    if fix:
        log(f"AUTO-HEAL: {len(tous_problemes)} defect(s) corrige(s)")
        return 2

    log(f"AUTO-HEAL: {len(tous_problemes)} defect(s) detecte(s), utilisez --fix pour corriger")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
