#!/usr/bin/env python3
"""
drift-pattern-analyzer — Analyse des dérives d'identité et extraction de patterns récurrents.

Lit les rapports d'index-drift-detector (et les alertes stratum-guard) pour détecter
les dérives récurrentes, les enregistre dans drift-patterns-registry.yaml avec un
compteur de répétitions, et alimente prevention-rule-generator.

Usage :
    python drift_pattern_analyzer.py [--rapport <chemin_json>] [--registry <chemin_yaml>]
    python drift_pattern_analyzer.py --scan-alertes <repertoire_alertes>

Code de sortie :
    0  Analyse terminée
    1  Erreur fatale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REGISTRY_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\drift-patterns-registry.yaml"
)
ALERT_DIR = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\logs")

# Patterns de dérives connues à détecter dans les rapports
KNOWN_PATTERNS = {
    "status_majuscules": {
        "id": "P-STATUS-UPPERCASE",
        "pattern": r"\bstatus\b.*(ACTIVE|ACTIF|ARCHIVED|DORMANT)",
        "severity": "high",
        "prevention_rule": "status doit appartenir à {active, dormant, archived} en minuscules",
    },
    "stratum_alias": {
        "id": "P-STRATUM-ALIAS",
        "pattern": r"\bstratum\b.*\b(L0|L4|L1_CAUSALITY|L4-DEVTOOLS)\b",
        "severity": "high",
        "prevention_rule": "stratum doit appartenir à l'enum strata-enum.json (L0-CANON, L1-INFRA, ...)",
    },
    "repo_dict": {
        "id": "P-REPO-DICT",
        "pattern": r"\brepo\b.*\{",
        "severity": "critical",
        "prevention_rule": "repo doit être une string, jamais un dict/objet",
    },
    "strate_stratum_mismatch": {
        "id": "P-STRATUM-STRATUM-MISMATCH",
        "pattern": r"désalignement strate/stratum",
        "severity": "medium",
        "prevention_rule": "strate et stratum doivent être alignées (égales après normalisation)",
    },
    "missing_root_keys": {
        "id": "P-MISSING-ROOT-KEYS",
        "pattern": r"(stratum manquant|version manquant|aucun fichier d'identité)",
        "severity": "high",
        "prevention_rule": "stratum et version doivent être présentes en racine (indentation 0)",
    },
    "index_orphan": {
        "id": "P-INDEX-ORPHAN",
        "pattern": r"local_path_absent|entrée orpheline",
        "severity": "medium",
        "prevention_rule": "index-drift-detector --repair supprime les entrées orphelines",
    },
}


def load_registry() -> dict:
    if not REGISTRY_PATH.is_file():
        return {"version": "1.0.0", "generated_at_utc": None, "patterns": [], "total_patterns": 0, "last_analysis_at_utc": None}
    try:
        return yaml.safe_load(REGISTRY_PATH.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {"version": "1.0.0", "generated_at_utc": None, "patterns": [], "total_patterns": 0, "last_analysis_at_utc": None}


def save_registry(data: dict) -> None:
    data["generated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["last_analysis_at_utc"] = data["generated_at_utc"]
    data["total_patterns"] = len(data.get("patterns", []))
    REGISTRY_PATH.write_text(
        yaml.dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )


def analyse_rapport(rapport: dict) -> list[dict]:
    """Extrait les patterns de dérive d'un rapport index-drift-detector."""
    found: list[dict] = []
    texte = json.dumps(rapport, ensure_ascii=False)
    for cle, defn in KNOWN_PATTERNS.items():
        if re.search(defn["pattern"], texte, re.IGNORECASE):
            found.append({
                "id": defn["id"],
                "pattern": defn["pattern"],
                "severity": defn["severity"],
                "prevention_rule": defn["prevention_rule"],
                "source": "rapport_index-drift",
            })
    return found


def analyse_alerte(texte: str) -> list[dict]:
    """Extrait les patterns d'un fichier d'alerte texte."""
    found: list[dict] = []
    for cle, defn in KNOWN_PATTERNS.items():
        if re.search(defn["pattern"], texte, re.IGNORECASE):
            found.append({
                "id": defn["id"],
                "pattern": defn["pattern"],
                "severity": defn["severity"],
                "prevention_rule": defn["prevention_rule"],
                "source": "alerte",
            })
    return found


def enregistrer_patterns(nouveaux: list[dict], data: dict) -> int:
    """Enregistre les patterns dans le registre avec compteur de répétitions. Retourne le nombre de nouveaux."""
    patterns = data.setdefault("patterns", [])
    index_par_id = {p.get("id"): p for p in patterns}
    nouveaux_count = 0
    maintenant = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for p in nouveaux:
        pid = p["id"]
        if pid in index_par_id:
            ent = index_par_id[pid]
            ent["repeat_count"] = ent.get("repeat_count", 0) + 1
            ent["last_seen_at_utc"] = maintenant
        else:
            ent = {
                "id": pid,
                "pattern": p["pattern"],
                "cause": "détecté automatiquement par drift-pattern-analyzer",
                "prevention_rule": p["prevention_rule"],
                "skill_concerned": "pre-mutation-identity-gate",
                "citizen_concerned": "drift-analyzer-citizen",
                "repeat_count": 1,
                "last_seen_at_utc": maintenant,
                "severity": p["severity"],
            }
            patterns.append(ent)
            index_par_id[pid] = ent
            nouveaux_count += 1
    return nouveaux_count


def main() -> int:
    global REGISTRY_PATH
    parser = argparse.ArgumentParser(description="Analyseur de patterns de dérive d'identité")
    parser.add_argument("--rapport", default=None, help="Chemin vers un rapport JSON d'index-drift-detector")
    parser.add_argument("--registry", default=str(REGISTRY_PATH), help="Chemin vers drift-patterns-registry.yaml")
    parser.add_argument("--scan-alertes", default=None, help="Répertoire des fichiers d'alerte à scanner")
    args = parser.parse_args()

    REGISTRY_PATH = Path(args.registry)
    data = load_registry()
    nouveaux: list[dict] = []

    if args.rapport:
        rpath = Path(args.rapport)
        if rpath.is_file():
            try:
                rapport = json.loads(rpath.read_text(encoding="utf-8"))
                nouveaux.extend(analyse_rapport(rapport))
            except (json.JSONDecodeError, OSError):
                pass

    if args.scan_alertes:
        adir = Path(args.scan_alertes)
        if adir.is_dir():
            for f in adir.glob("*.alert"):
                try:
                    texte = f.read_text(encoding="utf-8", errors="ignore")
                    nouveaux.extend(analyse_alerte(texte))
                except OSError:
                    pass

    nb_nouveaux = enregistrer_patterns(nouveaux, data)
    save_registry(data)
    print(f"[drift-pattern-analyzer] {len(nouveaux)} nouveau(x) pattern(s), {nb_nouveaux} enregistrement(s) nouveau(x)")
    print(f"[drift-pattern-analyzer] registre mis à jour : {REGISTRY_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
