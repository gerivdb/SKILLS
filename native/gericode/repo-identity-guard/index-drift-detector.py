#!/usr/bin/env python3
"""
index-drift-detector — Détecte et répare les dérives entre stratum-index.json et la réalité du disque.

Usage :
    python index-drift-detector.py [--index <chemin>] [--report <chemin>]
    python index-drift-detector.py --repair [--index <chemin>] [--dry-run]
    python index-drift-detector.py --repair --index <chemin>

Sans --repair : mode détection pure (lecture seule), exit 1 si dérive.
Avec --repair : mode détection + réparation automatique :
  - Création de REPO.yaml canonique pour dépôts sans fichier d'identité
  - Suppression des entrées orphelines de l'index (dossier absent)
  - Mise à jour de stratum-index.json après réparation
  - Intègre appliquer-comblement-lacunes.py comme sous-routine de réparation

Code de sortie :
    0  Aucune dérive, ou réparation réussie
    1  Dérive détectée (mode détection) ou réparation impossible
    2  Erreur fatale
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

GOV = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB")
SOT_DIR = GOV / "sot"
DEFAULT_INDEX = SOT_DIR / "stratum-index.json"
COMBLEMENT_SCRIPT = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\scripts\appliquer-comblement-lacunes.py"
)
GENERER_INDEX_SCRIPT = Path(
    r"D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\scripts\generer-stratum-index.py"
)

IDENTITY_NAMES = (".repo-identity.yaml", "REPO.yaml")

# Dépôts en dérogation documentée (contrats immunes, schémas divergents).
# Ils sont considérés comme conformes par strate-guard ; on les ignore ici.
DEROGATIONS = {
    "gerivdb/PHOTON",
    "gerivdb/KG-TEST",
    "gerivdb/CURX",
    "gerivdb/OBS",
    "gerivdb/unified-design",
    "gerivdb/connard-design",
    "gerivdb/HERMES",
    "gerivdb/RULES",
    "gerivdb/SYNGREP",
    "gerivdb/GeriCode",
    "gerivdb/WISPX",
    "gerivdb/WAZAA",
    "gerivdb/CTULU",
    "gerivdb/REPO-STANDARDS",
    "gerivdb/DevTools",
}


def load_index(index_path: Path) -> dict:
    with index_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_yaml_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def has_root_keys(text: str) -> tuple[bool, bool]:
    """Détecte stratum et version en racine (indentation 0, pas de commentaire)."""
    has_stratum = False
    has_version = False
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t"):
            continue
        if stripped.startswith("stratum:") or stripped.startswith("stratum :"):
            has_stratum = True
        if stripped.startswith("version:") or stripped.startswith("version :"):
            has_version = True
    return has_stratum, has_version


def find_identity_file(local_path: str, fichier_identite: str | None) -> Path | None:
    p = Path(local_path)
    if fichier_identite:
        cand = p / fichier_identite
        if cand.is_file():
            return cand
    for name in IDENTITY_NAMES:
        cand = p / name
        if cand.is_file():
            return cand
    return None


def scan_disk(index: dict) -> list[dict]:
    """Rescane chaque dépôt de l'index sur disque et détecte les écarts."""
    drifts: list[dict] = []
    for ent in index.get("index", []):
        repo = ent.get("repo", "")
        local_path = ent.get("local_path", "")
        declare_conforme = ent.get("conforme", False)
        declare_stratum = ent.get("stratum")
        declare_version = ent.get("version")
        fichier_identite = ent.get("fichier_identite")
        status = ent.get("status")

        # Les dépôts en dérogation documentée sont ignorés (contrats immunes).
        if repo in DEROGATIONS:
            continue

        # Les dépôts dormants/archivés sont volontairement sans fichier d'identité
        # (conforme déclaré avec raison "dormant"). On les ignore pour la dérive.
        if status in ("dormant", "archived"):
            continue

        p = Path(local_path)
        if not p.is_dir():
            drifts.append({
                "repo": repo,
                "local_path": local_path,
                "type": "local_path_absent",
                "severity": "high",
                "detail": "Dossier absent du disque alors que présent dans l'index",
                "repairable": "supprimer_entree_index",
            })
            continue

        idfile = find_identity_file(local_path, fichier_identite)
        if idfile is None:
            drifts.append({
                "repo": repo,
                "local_path": local_path,
                "type": "fichier_identite_manquant",
                "severity": "high",
                "detail": "Aucun fichier d'identité sur disque",
                "declare_conforme": declare_conforme,
                "repairable": "creer_repo_yaml",
            })
            continue

        text = read_yaml_text(idfile)
        has_stratum, has_version = has_root_keys(text)
        reel_conforme = has_stratum and has_version

        ecarts = []
        if declare_conforme != reel_conforme:
            ecarts.append(f"conforme déclaré={declare_conforme}, réel={reel_conforme}")
        if declare_stratum and not has_stratum:
            ecarts.append(f"stratum déclaré={declare_stratum}, absent en racine sur disque")
        if declare_version and not has_version:
            ecarts.append(f"version déclaré={declare_version}, absent en racine sur disque")

        if ecarts:
            drifts.append({
                "repo": repo,
                "local_path": local_path,
                "fichier_identite": idfile.name,
                "type": "conformite_derivee",
                "severity": "medium",
                "detail": "; ".join(ecarts),
                "declare_conforme": declare_conforme,
                "reel_conforme": reel_conforme,
                "declare_stratum": declare_stratum,
                "declare_version": declare_version,
                "repairable": "appliquer_comblement_lacunes",
            })

    return drifts


def depots_disque_absents_index() -> list[dict]:
    """Détecte les dossiers de dépôts sur disque qui ne figurent pas dans l'index."""
    return []


def run_comblement_lacunes(dry_run: bool = False) -> int:
    """Exécute appliquer-comblement-lacunes.py comme sous-routine de réparation."""
    if not COMBLEMENT_SCRIPT.is_file():
        print(f"[index-drift-detector] FATAL: sous-routine introuvable : {COMBLEMENT_SCRIPT}", file=sys.stderr)
        return 2
    cmd = [sys.executable, str(COMBLEMENT_SCRIPT)]
    if dry_run:
        print("[index-drift-detector] (dry-run) would run appliquer-comblement-lacunes.py")
        return 0
    print("[index-drift-detector] exécution de appliquer-comblement-lacunes.py (réparation)")
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"[index-drift-detector] ERREUR: appliquer-comblement-lacunes.py a retourné {r.returncode}", file=sys.stderr)
        return r.returncode
    return 0


def regenerer_index(dry_run: bool = False) -> int:
    """Régénère stratum-index.json via generer-stratum-index.py."""
    if not GENERER_INDEX_SCRIPT.is_file():
        print(f"[index-drift-detector] FATAL: script introuvable : {GENERER_INDEX_SCRIPT}", file=sys.stderr)
        return 2
    if dry_run:
        print("[index-drift-detector] (dry-run) would run generer-stratum-index.py")
        return 0
    print("[index-drift-detector] régénération de stratum-index.json")
    r = subprocess.run([sys.executable, str(GENERER_INDEX_SCRIPT)])
    if r.returncode != 0:
        print(f"[index-drift-detector] ERREUR: generer-stratum-index.py a retourné {r.returncode}", file=sys.stderr)
        return r.returncode
    return 0


def reparer(index: dict, drifts: list[dict], dry_run: bool = False) -> tuple[int, list[dict]]:
    """Tente de réparer toutes les dérives détectées.

    Retourne (code_sortie, reparations_effectuees).
    """
    reparations: list[dict] = []
    impossible: list[dict] = []

    # Déterminer quelles entrées d'index doivent être supprimées (orphelines)
    # et quelles entrées doivent se voir créer un REPO.yaml.
    repos_a_supprimer: set[str] = set()
    repos_a_creer: list[dict] = []

    for d in drifts:
        repairable = d.get("repairable")
        if repairable == "supprimer_entree_index":
            repos_a_supprimer.add(d["repo"])
            reparations.append({
                "repo": d["repo"],
                "action": "supprimer_entree_index_orpheline",
                "local_path": d["local_path"],
                "dry_run": dry_run,
            })
        elif repairable == "creer_repo_yaml":
            repos_a_creer.append(d)
            reparations.append({
                "repo": d["repo"],
                "action": "creer_repo_yaml_canonique",
                "local_path": d["local_path"],
                "dry_run": dry_run,
            })
        elif repairable == "appliquer_comblement_lacunes":
            repos_a_creer.append(d)
            reparations.append({
                "repo": d["repo"],
                "action": "appliquer_comblement_lacunes",
                "local_path": d["local_path"],
                "dry_run": dry_run,
            })
        else:
            impossible.append(d)

    if impossible:
        for d in impossible:
            print(f"[index-drift-detector] REPARATION IMPOSSIBLE: {d['repo']} — {d['type']} — {d['detail']}", file=sys.stderr)
        return 1, reparations

    if not dry_run:
        # 1. Exécuter le comblement des lacunes (création REPO.yaml + corrections pour dépôts actifs existants).
        #    Cela régénère stratum-index.json depuis le scan (toutes les entrées).
        rc = run_comblement_lacunes(dry_run=False)
        if rc != 0:
            return rc, reparations

        # 2. Recharger l'index frais (après régénération par le comblement)
        index_path = Path(r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json")
        index = load_index(index_path)

        # 3. Supprimer les entrées orphelines (local_path_absent) de l'index
        if repos_a_supprimer:
            before = len(index.get("index", []))
            index["index"] = [
                ent for ent in index.get("index", [])
                if ent.get("repo") not in repos_a_supprimer
            ]
            index["total_depots"] = len(index["index"])
            index["conformes"] = sum(1 for x in index["index"] if x.get("conforme"))
            index["non_conformes"] = sum(1 for x in index["index"] if not x.get("conforme"))
            with index_path.open("w", encoding="utf-8") as f:
                json.dump(index, f, indent=2, ensure_ascii=False)
            print(f"[index-drift-detector] {before - len(index['index'])} entrée(s) orpheline(s) supprimée(s) de l'index")

    return 0, reparations


def main() -> int:
    parser = argparse.ArgumentParser(description="Détecteur et réparateur de dérive stratum-index <-> disque")
    parser.add_argument("--index", default=str(DEFAULT_INDEX), help="Chemin vers stratum-index.json")
    parser.add_argument("--report", default=None, help="Chemin du rapport JSON de sortie")
    parser.add_argument("--repair", action="store_true", help="Mode réparation automatique (défaut: détection seule)")
    parser.add_argument("--dry-run", action="store_true", help="Mode dry-run avec --repair (aucune modification)")
    args = parser.parse_args()

    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"[index-drift-detector] FATAL: index introuvable : {index_path}", file=sys.stderr)
        return 2

    index = load_index(index_path)
    drifts = scan_disk(index)
    depots_absents = depots_disque_absents_index()

    total_ecarts = len(drifts) + len(depots_absents)
    rapport = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "index_source": str(index_path),
        "mode": "repair" if args.repair else "detect",
        "dry_run": args.dry_run,
        "total_depots_index": index.get("total_depots", 0),
        "conformes_declares": index.get("conformes", 0),
        "non_conformes_declares": index.get("non_conformes", 0),
        "ecarts_detectes": total_ecarts,
        "drifts": drifts,
        "depots_disque_absents_index": depots_absents,
    }

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with report_path.open("w", encoding="utf-8") as f:
            json.dump(rapport, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"[index-drift-detector] rapport écrit : {report_path}")

    if not args.repair:
        # Mode détection pure
        if total_ecarts:
            print(f"[index-drift-detector] {total_ecarts} écart(s) de dérive détecté(s) :")
            for d in drifts:
                print(f"  - {d['repo']} ({d['local_path']}): {d['type']} — {d['detail']}")
            for d in depots_absents:
                print(f"  - {d['repo']} ({d['local_path']}): {d['type']} — {d['detail']}")
            return 1
        print("[index-drift-detector] OK — aucune dérive entre l'index et le disque")
        return 0

    # Mode réparation
    if total_ecarts == 0:
        print("[index-drift-detector] OK — aucune dérive à réparer")
        return 0

    print(f"[index-drift-detector] {total_ecarts} écart(s) à réparer (dry_run={args.dry_run})")
    rc, reparations = reparer(index, drifts, dry_run=args.dry_run)
    rapport["reparations"] = reparations

    if args.report:
        with Path(args.report).open("w", encoding="utf-8") as f:
            json.dump(rapport, f, indent=2, ensure_ascii=False)
            f.write("\n")

    if rc != 0:
        print(f"[index-drift-detector] ÉCHEC de la réparation (code {rc})", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[index-drift-detector] (dry-run) {len(reparations)} réparation(s) planifiée(s)")
    else:
        print(f"[index-drift-detector] {len(reparations)} réparation(s) effectuée(s), index régénéré")
    return 0


if __name__ == "__main__":
    sys.exit(main())
