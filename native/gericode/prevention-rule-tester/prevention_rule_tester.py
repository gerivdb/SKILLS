#!/usr/bin/env python3
"""
prevention-rule-tester — Teste une règle de prévention dans une sandbox.

Avant activation d'une règle candidate (prevention-rules.json), ce skill la teste
sur un échantillon de fichiers d'identité connus conformes. Si un fichier conforme
est rejeté par la règle, celle-ci est marquée `rejected` (faux positif).
Sinon, elle peut être activée.

Usage :
    python prevention_rule_tester.py --regle <id> [--regles <chemin_json>] [--echantillon <repertoire>]
    python prevention_rule_tester.py --tester-toutes [--regles <chemin_json>] [--echantillon <repertoire>]

Code de sortie :
    0  Test terminé (règle valide ou rejetée)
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

RULES_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json"
)

# Échantillon de fichiers d'identité connus conformes (pour la sandbox)
ECHANTILLON_PAR_DEFAUT = [
    {
        "path": "sot/coherence-tripartite.json",
        "contenu": None,  # non un fichier d'identité, ignoré
    },
]


def load_rules() -> dict:
    if not RULES_PATH.is_file():
        return {"rules": []}
    try:
        return json.loads(RULES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"rules": []}


def save_rules(data: dict) -> None:
    RULES_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def regle_appliquee(regle: dict, donnees: dict) -> bool:
    """Détermine si une règle rejetterait les données données.
    Retourne True si la règle rejette (faux positif potentiel si donnees est conforme)."""
    prevention = regle.get("prevention_rule", "").lower()
    pattern = regle.get("pattern", "").lower()

    # Vérification simpliste basée sur le pattern de prévention
    donnees_json = json.dumps(donnees, ensure_ascii=False).lower()

    # Si le pattern de dérive est présent dans les données, la règle les rejette
    if pattern and re.search(pattern, donnees_json):
        return True

    # Vérifications spécifiques selon le type de règle
    if "repo" in prevention and "string" in prevention:
        repo = donnees.get("repo")
        if repo is not None and not isinstance(repo, str):
            return True
    if "status" in prevention:
        status = donnees.get("status")
        if status is not None and status not in ("active", "dormant", "archived"):
            return True
    if "stratum" in prevention:
        stratum = donnees.get("stratum")
        if stratum is not None and not isinstance(stratum, str):
            return True

    return False


def tester_regle(regle_id: str, rules: dict, echantillon: list[dict]) -> str:
    """Teste une règle. Retourne 'active' ou 'rejected'."""
    for r in rules.get("rules", []):
        if r.get("id") == regle_id:
            if r.get("status") != "candidate":
                return r.get("status", "candidate")
            # Tester sur l'échantillon
            faux_positif = False
            for e in echantillon:
                if regle_appliquee(r, e):
                    faux_positif = True
                    break
            if faux_positif:
                r["status"] = "rejected"
                return "rejected"
            r["status"] = "active"
            r["activated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            return "active"
    return "introuvable"


def main() -> int:
    global RULES_PATH
    parser = argparse.ArgumentParser(description="Testeur de règles de prévention (sandbox)")
    parser.add_argument("--regle", default=None, help="ID d'une règle candidate à tester")
    parser.add_argument("--regles", default=str(RULES_PATH), help="prevention-rules.json")
    parser.add_argument("--tester-toutes", action="store_true", help="Tester toutes les règles candidates")
    parser.add_argument("--echantillon", default=None, help="Répertoire d'échantillons de fichiers d'identité conformes")
    args = parser.parse_args()

    RULES_PATH = Path(args.regles)
    rules = load_rules()

    echantillon: list[dict] = []
    if args.echantillon:
        edir = Path(args.echantillon)
        if edir.is_dir():
            import os
            for f in edir.iterdir():
                if f.is_file() and f.suffix in (".yaml", ".json"):
                    try:
                        import yaml as yl
                        echantillon.append(yl.safe_load(f.read_text(encoding="utf-8")) or {})
                    except Exception:
                        pass

    if args.tester_toutes:
        cibles = []
        for r in list(rules.get("rules", [])):
            if r.get("status") == "candidate":
                cibles.append(r)
        index = rules.get("rule_index_by_id", {})
        for pid, r in list(index.items()):
            if r.get("status") == "candidate" and r not in cibles:
                cibles.append(r)
        for r in cibles:
            statut = tester_regle(r.get("id"), rules, echantillon)
            print(f"  {r.get('id')} -> {statut}")
        save_rules(rules)
        print(f"[prevention-rule-tester] toutes les règles candidates testées")
        return 0

    if args.regle:
        statut = tester_regle(args.regle, rules, echantillon)
        if statut == "introuvable":
            print(f"[prevention-rule-tester] Règle {args.regle} introuvable", file=sys.stderr)
            return 1
        save_rules(rules)
        print(f"[prevention-rule-tester] Règle {args.regle} -> {statut}")
        return 0

    print("[prevention-rule-tester] Aucun cible spécifiée (--regle ou --tester-toutes)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
