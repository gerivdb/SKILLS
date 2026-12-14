#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 2 du plan de comblement des lacunes :
- Corrige les fichiers REPO.yaml existants mais non conformes (ajoute stratum + version de façon additive)
- Génère des REPO.yaml plats canoniques pour les depots sur disque sans fichier d'identité (donnees SOT)
- Met a jour corrections-appliquees.yaml avec toutes les actions
- Regénere stratum-index.json
"""
import json
import os
import sys
from datetime import datetime, timezone

import yaml

SOT_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot"
KNOWN_REPOS = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml"
CORRECTIONS_FILE = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\corrections-appliquees.yaml"
SCAN_JSON = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\rapports\scan-identite-depots.json"
STRATUM_INDEX = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json"


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_sot_index():
    """Index par local_path depuis le SOT (remote, name, stratum, strate, status)."""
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
                "remote": r.get("remote"),
                "strate": r.get("strate") or r.get("stratum"),
                "stratum": r.get("stratum") or r.get("strate"),
                "status": r.get("status"),
            }
    return index


def canonical_repo_yaml(entry, sot):
    """Construit le contenu d'un REPO.yaml plat canonique a partir des donnees SOT."""
    name = entry.get("name") or (sot.get("repo").split("/")[-1] if sot.get("repo") else "")
    stratum = entry.get("stratum") or sot.get("strate") or ""
    remote = sot.get("remote") or f"https://github.com/gerivdb/{name}.git" if name else None
    lines = [
        f"name: {name}",
        f"stratum: {stratum}",
        'version: "1.0.0"',
        f"status: {(sot.get('status') or 'active')}",
        "type: repo",
    ]
    if entry.get("local_path"):
        lines.append(f"path: {entry['local_path']}")
    if remote:
        lines.append(f"remote: {remote}")
    lines.append("archived: false")
    lines.append("description: Depot genere automatiquement depuis le SOT known_repositories.yaml")
    return "\n".join(lines) + "\n"


def main():
    sot_index = build_sot_index()
    print(f"[SOT] {len(sot_index)} entrees indexees par local_path")

    scan = load_yaml if False else None
    with open(SCAN_JSON, "r", encoding="utf-8") as f:
        scan = json.load(f)

    corrections = load_yaml(CORRECTIONS_FILE)
    existing_entries = corrections.get("entrees") or []
    next_date = datetime.now(timezone.utc).isoformat()

    nb_corrige = 0
    nb_genere = 0
    nb_derogation = 0

    # 1. Corriger les fichiers existants non conformes (ajout additif stratum + version)
    for e in scan.get("index", []):
        if not e.get("fichier_trouve") or e.get("conforme"):
            continue
        status = e.get("status")
        if status not in (None, "active", ""):
            continue
        local_path = e.get("local_path")
        fichier = e.get("fichier_trouve")
        fpath = os.path.join(local_path, fichier)
        if not local_path or not os.path.exists(fpath):
            continue
        sot = sot_index.get(local_path, {})
        try:
            d = load_yaml(fpath)
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        has_stratum = bool(d.get("stratum"))
        has_version = bool(d.get("version"))
        if has_stratum and has_version:
            continue

        # Derogation pour fichiers "immune" contrats (PHOTON, KG-TEST) : pas de modification
        if fichier == ".repo-identity.yaml" and ("immutable_paths" in d or "integrity" in d):
            nb_derogation += 1
            existing_entries.append({
                "depot": e.get("repo") or e.get("name"),
                "fichier": fichier,
                "chemin": fpath,
                "actions": [
                    f"derogation_schema_divergent: fichier contrat immune (stratum/version absent par conception)",
                ],
                "valide": False,
                "erreur": "schema divergent non standard (contrat immune)",
                "date_utc": next_date,
            })
            print(f"[DEROGATION] {e.get('name')} ({fichier})")
            continue

        # Ajout additif de stratum + version
        stratum_val = d.get("strate") or sot.get("strate") or sot.get("stratum") or ""
        version_val = d.get("version") or "1.0.0"
        if not stratum_val:
            # deduire depuis le repertoire parent (strate du dossier contenant)
            parts = local_path.replace("\\", "/").split("/")
            stratum_val = parts[-2] if len(parts) >= 2 else ""
        if not stratum_val:
            continue  # impossible de deduire, on saute

        # Construire nouveau contenu : cles canoniques en premier, puis le reste
        new_order = ["name", "stratum", "version", "status", "type", "path", "remote"]
        new_lines = []
        seen = set()
        for key in new_order:
            if key in d:
                new_lines.append(f"{key}: {d[key]}")
                seen.add(key)
        # ajouter stratum/version si absents
        if "stratum" not in seen:
            new_lines.insert(1, f"stratum: {stratum_val}")
        if "version" not in seen:
            idx = next((i for i, l in enumerate(new_lines) if l.startswith("stratum:")), 0) + 1
            new_lines.insert(idx, f'version: "{version_val}"')
        # ajouter le reste des cles existantes (sauf celles deja placees)
        for k, v in d.items():
            if k in seen:
                continue
            new_lines.append(f"{k}: {v}")
        new_content = "\n".join(new_lines) + "\n"

        # Sauvegarde
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        bak = fpath + f".bak.{ts}"
        with open(fpath, "r", encoding="utf-8") as sf:
            original = sf.read()
        with open(bak, "w", encoding="utf-8") as sf:
            sf.write(original)

        with open(fpath, "w", encoding="utf-8") as sf:
            sf.write(new_content)

        nb_corrige += 1
        existing_entries.append({
            "depot": e.get("repo") or e.get("name"),
            "fichier": fichier,
            "chemin": fpath,
            "actions": [
                f"ajoute stratum: {stratum_val}",
                f"ajoute version: {version_val}",
            ],
            "valide": True,
            "erreur": None,
            "date_utc": next_date,
        })
        print(f"[CORRIGE] {e.get('name')} ({fichier}) stratum={stratum_val} version={version_val}")

    # 2. Generer des REPO.yaml pour les depots sur disque sans fichier d'identité
    for e in scan.get("index", []):
        if e.get("fichier_trouve"):
            continue
        status = e.get("status")
        if status not in (None, "active", ""):
            continue
        local_path = e.get("local_path")
        if not local_path or not os.path.isdir(local_path):
            continue
        sot = sot_index.get(local_path, {})
        if not sot:
            continue
        fpath = os.path.join(local_path, "REPO.yaml")
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        contenu = canonical_repo_yaml(e, sot)
        with open(fpath, "w", encoding="utf-8") as sf:
            sf.write(contenu)
        nb_genere += 1
        existing_entries.append({
            "depot": e.get("repo") or e.get("name"),
            "fichier": "REPO.yaml",
            "chemin": fpath,
            "actions": [
                "creation REPO.yaml plat canonique depuis SOT",
                f"ajoute stratum: {sot.get('strate')}",
                'ajoute version: "1.0.0"',
            ],
            "valide": True,
            "erreur": None,
            "date_utc": next_date,
        })
        print(f"[GENERE] {e.get('name')} -> {fpath}")

    # Ecrire corrections-appliquees.yaml (recharger pour ecrire proprement)
    corrections["entrees"] = existing_entries
    corrections["total_corrige"] = len(existing_entries)
    corrections["generated_at_utc"] = next_date
    with open(CORRECTIONS_FILE, "w", encoding="utf-8") as f:
        yaml.dump(corrections, f, allow_unicode=True, sort_keys=False)

    print(f"\n[RESUME] corrige={nb_corrige} genere={nb_genere} derogation={nb_derogation}")
    print(f"[RESUME] corrections-appliquees.yaml mis a jour ({len(existing_entries)} entrees)")

    # 3. Regenerer stratum-index.json
    import subprocess
    r = subprocess.run([sys.executable, r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\scripts\generer-stratum-index.py"])
    if r.returncode != 0:
        print("[ERREUR] regeneration stratum-index.json echouee", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
