#!/usr/bin/env python3
"""
rule-version-manager — Gestionnaire de versions et rollback des règles de prévention.

Consulte prevention-rules.json, permet d'activer, de rejeter, de rollbacker une
règle vers une version précédente, et conserve un historique des changements de
statut dans versioning.history.

Usage :
    python rule_version_manager.py --lister
    python rule_version_manager.py --activer <id>
    python rule_version_manager.py --rejeter <id>
    python rule_version_manager.py --rollback <id> [--version <n>]

Code de sortie :
    0  Opération terminée
    1  Erreur fatale / règle introuvable
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RULES_PATH = Path(
    r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json"
)


def load_rules() -> dict:
    if not RULES_PATH.is_file():
        return {"rules": [], "versioning": {"current_version": "1.0.0", "history": []}}
    try:
        return json.loads(RULES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"rules": [], "versioning": {"current_version": "1.0.0", "history": []}}


def save_rules(data: dict) -> None:
    data["generated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hist = data.setdefault("versioning", {}).setdefault("history", [])
    hist.append({
        "at_utc": data["generated_at_utc"],
        "action": data.get("_last_action", "inconnu"),
        "rules_count": len(data.get("rules", [])),
    })
    # Garder les 100 dernières entrées
    data["versioning"]["history"] = hist[-100:]
    RULES_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def lister(data: dict) -> None:
    print(f"Version : {data.get('versioning', {}).get('current_version', '?')}")
    print(f"Règles : {len(data.get('rules', []))}")
    for r in data.get("rules", []):
        print(f"  - {r.get('id')} : {r.get('status')} (sévérité={r.get('severity')})")


def changer_statut(data: dict, rule_id: str, nouveau_statut: str, action_libelle: str) -> bool:
    for r in data.get("rules", []):
        if r.get("id") == rule_id:
            ancien = r.get("status")
            if ancien == nouveau_statut:
                print(f"[rule-version-manager] Règle {rule_id} déjà en {nouveau_statut}")
                return True
            r["status"] = nouveau_statut
            data["_last_action"] = action_libelle
            save_rules(data)
            print(f"[rule-version-manager] Règle {rule_id} : {ancien} → {nouveau_statut}")
            return True
    print(f"[rule-version-manager] Règle {rule_id} introuvable", file=sys.stderr)
    return False


def rollback(data: dict, rule_id: str, version: int | None) -> bool:
    # Rollback simpliste : remettre la règle en candidate (annuler l'activation)
    for r in data.get("rules", []):
        if r.get("id") == rule_id:
            if r.get("status") == "active":
                r["status"] = "candidate"
                r["activated_at_utc"] = None
                data["_last_action"] = "rollback"
                save_rules(data)
                print(f"[rule-version-manager] Règle {rule_id} rollbackée vers candidate")
                return True
            print(f"[rule-version-manager] Règle {rule_id} n'est pas active (status={r.get('status')})")
            return True
    print(f"[rule-version-manager] Règle {rule_id} introuvable", file=sys.stderr)
    return False


def main() -> int:
    global RULES_PATH
    parser = argparse.ArgumentParser(description="Gestionnaire de versions des règles de prévention")
    parser.add_argument("--lister", action="store_true", help="Lister les règles et leurs statuts")
    parser.add_argument("--activer", default=None, help="ID d'une règle à activer")
    parser.add_argument("--rejeter", default=None, help="ID d'une règle à rejeter")
    parser.add_argument("--rollback", default=None, help="ID d'une règle à rollbacker vers candidate")
    parser.add_argument("--version", type=int, default=None, help="Version cible (réservé)")
    parser.add_argument("--regles", default=str(RULES_PATH), help="prevention-rules.json")
    args = parser.parse_args()

    RULES_PATH = Path(args.regles)
    data = load_rules()

    if args.lister:
        lister(data)
        return 0

    if args.activer:
        return 0 if changer_statut(data, args.activer, "active", "activer") else 1

    if args.rejeter:
        return 0 if changer_statut(data, args.rejeter, "rejected", "rejeter") else 1

    if args.rollback is not None:
        return 0 if rollback(data, args.rollback, args.version) else 1

    print("[rule-version-manager] Aucune opération spécifiée (--lister, --activer, --rejeter, --rollback)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
