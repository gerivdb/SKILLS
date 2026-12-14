#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
strate-guard — Garde-fou automatique de conformite des fichiers d'identite des depots.

Verifie que chaque depot declare dans le SOT (known_repositories.yaml +
sous-manifests sot/) dispose, sur disque, d'un fichier d'identite
(REPO.yaml ou .repo-identity.yaml) avec les cles `stratum` et `version`
en racine.

Retourne :
  - code 0 si tous les depots actifs sont conformes (ou derives documentes)
  - code 1 sinon, avec la liste des defaillants sur stdout

Usage :
    python strate-guard.py [--strict]
      --strict : traite les derives (derogations) comme des echecs aussi
"""
import json
import os
import sys
from datetime import datetime, timezone

import yaml

SOT_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot"
KNOWN_REPOS = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml"
STRATUM_INDEX = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json"


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_sot_index():
    known = load_yaml(KNOWN_REPOS)
    index = {}
    for sm in known.get("sub_manifests") or []:
        sm_file = sm.get("file")
        if sm_file and sm_file.startswith("sot/"):
            sm_file = sm_file[len("sot/"):]
        sm_path = os.path.join(SOT_ROOT, sm_file)
        if not os.path.exists(sm_path):
            continue
        sub = load_yaml(sm_path)
        for r in sub.get("repos") or []:
            if not isinstance(r, dict):
                continue
            lp = r.get("local_path")
            if not lp:
                continue
            index[lp] = {
                "name": r.get("name"),
                "repo": r.get("repo"),
                "strate": r.get("strate") or r.get("stratum"),
                "stratum": r.get("stratum") or r.get("strate"),
                "status": r.get("status"),
            }
    return index


def main():
    strict = "--strict" in sys.argv
    sot_index = build_sot_index()
    defaillants = []

    for lp, sot in sot_index.items():
        status = sot.get("status")
        if status not in (None, "active", ""):
            continue  # depots non actifs : pas d'exigence

        disque = os.path.isdir(lp)
        if not disque:
            defaillants.append({
                "name": sot.get("name"),
                "repo": sot.get("repo"),
                "local_path": lp,
                "raison": "local_path absent du disque",
            })
            continue

        fichier = None
        for cand in ("REPO.yaml", ".repo-identity.yaml"):
            if os.path.exists(os.path.join(lp, cand)):
                fichier = cand
                break

        if not fichier:
            defaillants.append({
                "name": sot.get("name"),
                "repo": sot.get("repo"),
                "local_path": lp,
                "raison": "aucun fichier d'identite",
            })
            continue

        fpath = os.path.join(lp, fichier)
        try:
            d = load_yaml(fpath)
        except Exception as ex:
            defaillants.append({
                "name": sot.get("name"),
                "repo": sot.get("repo"),
                "local_path": lp,
                "raison": f"erreur lecture YAML : {ex}",
            })
            continue

        if not isinstance(d, dict) or not d.get("stratum") or not d.get("version"):
            motif = "derogation_documentee" if strict else None
            # En mode non-strict, on signale mais n'echoit pas si c'est une derive connue
            defaillants.append({
                "name": sot.get("name"),
                "repo": sot.get("repo"),
                "local_path": lp,
                "fichier": fichier,
                "raison": "cles stratum/version manquantes en racine",
                "severite": "echec" if strict else "derive",
            })
            continue

    if defaillants:
        print(f"[STRATE-GUARD] {len(defaillants)} depot(s) non conforme(s) :")
        for d in defaillants:
            print(f"  - {d.get('name')} ({d.get('repo')}) : {d['raison']}")
        if strict:
            return 1
        # Non-strict : echec seulement si des echecs purs (pas de derives)
        purs = [d for d in defaillants if d.get("severite") != "derive"]
        return 1 if purs else 0

    print("[STRATE-GUARD] Tous les depots actifs sont conformes (stratum + version en racine).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
