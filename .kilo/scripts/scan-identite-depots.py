#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scan du SOT known_repositories.yaml + sous-manifests sot/ pour recenser
les dépôts sans fichier d'identité (REPO.yaml ou .repo-identity.yaml).
Produit un rapport JSON exhaustif.
"""
import json
import os
import sys
from datetime import datetime, timezone

import yaml

SOT_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot"
KNOWN_REPOS = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml"
OUT_JSON = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\rapports\scan-identite-depots.json"


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def extract_entries(submanifest):
    """Extrait la liste des entrées repos d'un sous-manifest."""
    repos = submanifest.get("repos") or []
    entries = []
    for r in repos:
        if not isinstance(r, dict):
            continue
        entries.append({
            "name": r.get("name"),
            "repo": r.get("repo"),
            "local_path": r.get("local_path"),
            "strate": r.get("strate") or r.get("stratum"),
            "stratum": r.get("stratum") or r.get("strate"),
            "status": r.get("status"),
            "version": r.get("version"),
            "entity_type": r.get("entity_type"),
            "source_file": submanifest.get("file") or submanifest.get("_source"),
        })
    return entries


def scan():
    known = load_yaml(KNOWN_REPOS)
    sub_manifests = known.get("sub_manifests") or []

    all_entries = []
    for sm in sub_manifests:
        sm_file = sm.get("file")
        if not sm_file:
            continue
        # Le champ file est déjà sous la forme "sot/L0-CANON.yaml" ; SOT_ROOT
        # pointe deja sur .../sot/, donc on retire l'eventuel prefixe "sot/".
        if sm_file.startswith("sot/"):
            sm_file = sm_file[len("sot/"):]
        sm_path = os.path.join(SOT_ROOT, sm_file)
        if not os.path.exists(sm_path):
            print(f"[WARN] sous-manifest introuvable : {sm_path}", file=sys.stderr)
            continue
        sub = load_yaml(sm_path)
        sub["_source"] = sm_file
        all_entries.extend(extract_entries(sub))

    print(f"[SCAN-SOT] total entrées SOT : {len(all_entries)}", file=sys.stderr)

    resultats = []
    compteurs = {"conforme": 0, "manquant_sur_disque": 0, "absent_disque": 0, "non_actif": 0}

    for e in all_entries:
        local_path = e.get("local_path")
        status = e.get("status")
        name = e.get("name")
        repo = e.get("repo")

        ent = {
            "name": name,
            "repo": repo,
            "local_path": local_path,
            "strate": e.get("strate"),
            "stratum": e.get("stratum"),
            "status": status,
            "version": e.get("version"),
            "entity_type": e.get("entity_type"),
            "source_file": e.get("source_file"),
            "fichier_identite": None,
            "fichier_trouve": None,
            "conforme": False,
            "raison": None,
        }

        # Dépôt non actif -> on le note mais on n'exige pas de fichier d'identité
        if status and status.lower() not in ("active", None, ""):
            ent["raison"] = f"depot non actif ({status})"
            ent["conforme"] = True  # pas d'exigence pour non-actif
            compteurs["non_actif"] += 1
            resultats.append(ent)
            continue

        # Vérifier existence du dossier sur disque
        disque = local_path and os.path.isdir(local_path)
        if not disque:
            ent["fichier_identite"] = "absent"
            ent["raison"] = "local_path absent du disque"
            ent["conforme"] = False
            compteurs["absent_disque"] += 1
            resultats.append(ent)
            continue

        # Chercher fichier d'identité
        repo_yaml = os.path.join(local_path, "REPO.yaml")
        repo_identity = os.path.join(local_path, ".repo-identity.yaml")

        found = None
        if os.path.exists(repo_yaml):
            found = "REPO.yaml"
        elif os.path.exists(repo_identity):
            found = ".repo-identity.yaml"

        ent["fichier_trouve"] = found
        ent["fichier_identite"] = found or "absent"

        if not found:
            ent["raison"] = "aucun fichier d'identité sur le disque"
            ent["conforme"] = False
            compteurs["manquant_sur_disque"] += 1
            resultats.append(ent)
            continue

        # Valider conformité : clés stratum + version en racine
        try:
            d = load_yaml(os.path.join(local_path, found))
            if not isinstance(d, dict):
                raise ValueError("contenu non-dict")
            has_stratum = bool(d.get("stratum"))
            has_version = bool(d.get("version"))
            if has_stratum and has_version:
                ent["conforme"] = True
                ent["raison"] = None
                compteurs["conforme"] += 1
            else:
                ent["raison"] = f"clés manquantes en racine (stratum={has_stratum}, version={has_version})"
                ent["conforme"] = False
                compteurs["manquant_sur_disque"] += 1
        except Exception as ex:
            ent["raison"] = f"erreur lecture YAML : {ex}"
            ent["conforme"] = False
            compteurs["manquant_sur_disque"] += 1

        resultats.append(ent)

    rapport = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "known_repositories.yaml + sous-manifests sot/",
        "total_depots": len(all_entries),
        "compteurs": {
            "conforme": compteurs["conforme"],
            "manquant_sur_disque": compteurs["manquant_sur_disque"],
            "absent_disque": compteurs["absent_disque"],
            "non_actif": compteurs["non_actif"],
        },
        "index": resultats,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)

    print(f"[SCAN-SOT] conforme={compteurs['conforme']} manquant_sur_disque={compteurs['manquant_sur_disque']} absent_disque={compteurs['absent_disque']} non_actif={compteurs['non_actif']}", file=sys.stderr)
    print(f"[SCAN-SOT] rapport écrit : {OUT_JSON}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(scan())
