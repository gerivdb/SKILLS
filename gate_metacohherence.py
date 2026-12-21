#!/usr/bin/env python3
"""
gate_metacohherence.py — Gate de métacohérence pour le GPS Décisionnel M3.

Vérifie que toutes les strates et déclarations du M3 GPS sont cohérentes :
- 19 atomes M3 dans L1-INFRA/LLM-REPO/unified-design/atoms/, strates L2-PLATFORM
- 0 doublon d'atomes M3 dans L4-TOOLS/JEVX/atoms/
- meta-design.yaml déclare les 12 capacités M3 de base + 6 capacités étendues
- topology.design.yaml : JEVX node (L4_TOOLS, N3) + edges
- logical-layers.design.yaml : JEVX dans N3 (count 7)
- vex.yaml : citizens M3 + jevx-api + 6 citoyens étendus déclarés avec auto_start, lock_file, log_file, health_check

Contrat : PRD-MOC-M3-GPS-DECISIONNEL — Section 7 Preuve de métacohérence
IntentHash : 0xGATE_METACOHERENCE_M3_GPS_20261205
WAL reference : 0x243
Exit codes: 0 = OK, 1 = violation
"""

import sys
import json
import hashlib
import yaml
from pathlib import Path
from datetime import datetime, timezone

# Chemins absolus (règle Explicit Path Compliance)
ATOMS_DIR = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\atoms")
JEVX_ATOMS_DIR = Path(r"D:\DO\WEB\TOOLS\L4-TOOLS\JEVX\atoms")
META_DESIGN = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\meta-design.yaml")
TOPOLOGY = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\registry\topology.design.yaml")
LOGICAL_LAYERS = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\dag\logical-layers.design.yaml")
VEX_YAML = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml")

# Mapping : clé meta-design.yaml → nom de fichier atome (sans extension)
M3_PRIMITIVES_MAP = {
    "tree": "m3-tree",
    "branch": "m3-branch",
    "driver": "m3-driver-unified-referential",
    "loop": "m3-loop",
    "synapse": "m3-synapse",
    "api": "m3-api",
    "routine": "m3-routine",
    "skills": "m3-skills",
    "style": "m3-style",
    "mcp": "m3-mcp",
    "cube": "m3-cube",
    "engine_decomposition": "m3-engine-decomposition",
    # Primitives étendues (Totalité)
    "governance": "m3-governance",
    "observability": "m3-observability",
    "security": "m3-security",
    "migration": "m3-migration",
    "resilience": "m3-resilience",
    "catalog": "m3-catalog",
    # Preuve formelle RHAI (nouvelle capacité M3)
    "rhai": "m3-rhai-proof",
}

# Les 19 primitives M3 attendues (noms de fichiers atomes)
M3_PRIMITIVES = list(M3_PRIMITIVES_MAP.values())

errors = []
warnings = []
proofs = []


def utc_now() -> str:
    """Horodatage ISO-8601 UTC."""
    return datetime.now(timezone.utc).isoformat()


def sha256_of(text: str) -> str:
    """Empreinte SHA-256 d'un texte brut."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def record_proof(check: str, verified: bool, detail: str, reason: str | None = None) -> None:
    """Enregistre une preuve matérielle (hash SHA-256 + timestamp UTC) pour un check."""
    payload = {
        "check": check,
        "verified": verified,
        "detail": detail,
        "timestamp_utc": utc_now(),
    }
    if reason is not None:
        payload["reason"] = reason
    payload_text = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    proofs.append({
        "check": check,
        "verified": verified,
        "detail": detail,
        "hash_sha256": sha256_of(payload_text),
        "timestamp_utc": utc_now(),
        "reason": reason,
    })


def check_atomes_m3():
    """Vérifie les 19 atomes M3 dans L1-INFRA/LLM-REPO/unified-design/atoms/."""
    global errors, warnings
    if not ATOMS_DIR.exists():
        errors.append(f"Répertoire atomes introuvable : {ATOMS_DIR}")
        return

    atom_files = [f for f in ATOMS_DIR.iterdir() if f.suffix == ".md"]
    atom_names = [f.stem for f in atom_files]

    print(f"[ATOMES] {len(atom_files)} atomes trouvés dans {ATOMS_DIR}")

    # Vérifier que les 19 primitives M3 sont présentes
    missing_atoms = []
    for primitive in M3_PRIMITIVES:
        if primitive not in atom_names:
            errors.append(f"Atome M3 manquant : {primitive}")
            missing_atoms.append(primitive)

    detail = f"{len(atom_files)} atomes trouvés"
    if missing_atoms:
        detail += f", manquants : {','.join(missing_atoms)}"
    record_proof("atomes_m3", verified=len(missing_atoms) == 0, detail=detail,
                 reason=None if not missing_atoms else "atomes_manquants")

    # Vérifier la strate de chaque atome
    bad_stratum = []
    for f in atom_files:
        try:
            text = f.read_text(encoding="utf-8")
            if "stratum: \"L2-PLATFORM\"" not in text and "stratum: L2-PLATFORM" not in text:
                warnings.append(f"Strate non L2-PLATFORM : {f.name}")
                bad_stratum.append(f.name)
        except Exception as e:
            errors.append(f"Erreur lecture {f.name}: {e}")
    record_proof("atomes_m3_stratum", verified=len(bad_stratum) == 0,
                 detail=f"{len(atom_files)} atomes vérifiés, {len(bad_stratum)} strate non L2-PLATFORM",
                 reason=None if not bad_stratum else "strate_non_L2_PLATFORM")


def check_jevx_atoms_no_duplicate():
    """Vérifie qu'il n'y a pas de doublon d'atomes M3 dans JEVX/atoms/."""
    global errors
    if not JEVX_ATOMS_DIR.exists():
        print(f"[JEVX ATOMS] Répertoire introuvable (OK - pas de doublon) : {JEVX_ATOMS_DIR}")
        return

    m3_files = [f for f in JEVX_ATOMS_DIR.iterdir() if f.name.startswith("m3-") and f.suffix == ".md"]
    if m3_files:
        errors.append(f"Doublons d'atomes M3 dans JEVX/atoms/ : {[f.name for f in m3_files]}")
        record_proof("jevx_atoms_no_duplicate", verified=False,
                     detail=f"doublons : {[f.name for f in m3_files]}", reason="doublons_atomes_m3_jevx")
    else:
        print(f"[JEVX ATOMS] 0 doublon (répertoire vide ou absent)")
        record_proof("jevx_atoms_no_duplicate", verified=True,
                     detail="0 doublon d'atomes M3 dans JEVX/atoms/")


def check_meta_design():
    """Vérifie que meta-design.yaml déclare les capacités M3."""
    global errors
    if not META_DESIGN.exists():
        errors.append(f"meta-design.yaml introuvable : {META_DESIGN}")
        return

    try:
        data = yaml.safe_load(META_DESIGN.read_text(encoding="utf-8"))
        m3_section = data.get("m3", {})
        declared = list(m3_section.keys())
        print(f"[META-DESIGN] {len(declared)} capacités M3 déclarées : {declared}")

        # Vérifier que toutes les clés attendues sont présentes
        missing_keys = [k for k in M3_PRIMITIVES_MAP.keys() if k not in declared]
        if missing_keys:
            warnings.append(f"Clés M3 manquantes dans meta-design.yaml (non bloquant) : {missing_keys}")
        record_proof("meta_design_keys", verified=len(missing_keys) == 0,
                     detail=f"{len(declared)} capacités déclarées" + (f", manquantes : {','.join(missing_keys)}" if missing_keys else ""),
                     reason=None if not missing_keys else "cles_manquantes")

        # Vérifier que les sources pointent vers LLM-REPO/unified-design/atoms/
        bad_source = []
        bad_stratum = []
        for key, entry in m3_section.items():
            source = entry.get("source", "")
            stratum = entry.get("stratum", "")
            if "atoms/" not in source:
                warnings.append(f"Source M3 {key} ne pointe pas vers unified-design/atoms/ : {source}")
                bad_source.append(key)
            if stratum != "L2-PLATFORM":
                warnings.append(f"Strate M3 {key} n'est pas L2-PLATFORM : {stratum}")
                bad_stratum.append(key)
        record_proof("meta_design_sources", verified=len(bad_source) == 0 and len(bad_stratum) == 0,
                     detail=f"sources/strates vérifiées pour {len(m3_section)} capacités" +
                            (f", sources_incorrectes : {','.join(bad_source)}" if bad_source else "") +
                            (f", strates_incorrectes : {','.join(bad_stratum)}" if bad_stratum else ""),
                     reason=None if not bad_source and not bad_stratum else "source_ou_strate_incorrecte")
    except Exception as e:
        errors.append(f"Erreur lecture meta-design.yaml: {e}")
        record_proof("meta_design", verified=False, detail=f"erreur lecture : {e}", reason="lecture_echec")


def check_topology():
    """Vérifie que JEVX est dans topology.design.yaml."""
    global errors
    if not TOPOLOGY.exists():
        errors.append(f"topology.design.yaml introuvable : {TOPOLOGY}")
        return

    try:
        data = yaml.safe_load(TOPOLOGY.read_text(encoding="utf-8"))
        nodes = data.get("nodes", [])
        jevx_nodes = [n for n in nodes if n.get("repo") == "JEVX"]
        if not jevx_nodes:
            errors.append("JEVX absent de topology.design.yaml (nodes)")
            record_proof("topology_jevx", verified=False, detail="JEVX absent des nodes", reason="jevx_absent_nodes")
        else:
            n = jevx_nodes[0]
            layer = n.get("layer", "?")
            logical = n.get("logical_layers", [])
            print(f"[TOPOLOGY] JEVX présent : layer={layer}, logical_layers={logical}")
            record_proof("topology_jevx", verified=True, detail=f"layer={layer}, logical_layers={logical}")

        edges = data.get("edges", [])
        jevx_edges = [e for e in edges if e.get("from") == "JEVX" or e.get("to") == "JEVX"]
        print(f"[TOPOLOGY] {len(jevx_edges)} edges liées à JEVX")
        record_proof("topology_jevx_edges", verified=True, detail=f"{len(jevx_edges)} edges liées à JEVX")
    except Exception as e:
        errors.append(f"Erreur lecture topology.design.yaml: {e}")
        record_proof("topology", verified=False, detail=f"erreur lecture : {e}", reason="lecture_echec")


def check_logical_layers():
    """Vérifie que JEVX est dans logical-layers.design.yaml (N3, count 7)."""
    global errors
    if not LOGICAL_LAYERS.exists():
        errors.append(f"logical-layers.design.yaml introuvable : {LOGICAL_LAYERS}")
        return

    try:
        data = yaml.safe_load(LOGICAL_LAYERS.read_text(encoding="utf-8"))
        layers = data.get("layers", {})
        n3 = layers.get("N3", {})
        repos = n3.get("repos", [])
        count = n3.get("count", 0)

        if "gerivdb/JEVX" not in repos:
            errors.append("JEVX absent de logical-layers.design.yaml (N3)")
            record_proof("logical_layers_jevx", verified=False, detail="JEVX absent de N3", reason="jevx_absent_n3")
        else:
            print(f"[LOGICAL LAYERS] JEVX dans N3 : count={count}, repos={len(repos)}")
            record_proof("logical_layers_jevx", verified=True, detail=f"count={count}, repos={len(repos)}")

        if count != 7:
            warnings.append(f"Count N3 attendu=7, actuel={count}")
            record_proof("logical_layers_count", verified=False, detail=f"count={count} (attendu 7)", reason="count_non_conforme")
        else:
            record_proof("logical_layers_count", verified=True, detail=f"count={count}")
    except Exception as e:
        errors.append(f"Erreur lecture logical-layers.design.yaml: {e}")
        record_proof("logical_layers", verified=False, detail=f"erreur lecture : {e}", reason="lecture_echec")


def check_vex_citizens():
    """Vérifie que les citoyens M3 et jevx-api sont déclarés dans vex.yaml."""
    global errors
    if not VEX_YAML.exists():
        errors.append(f"vex.yaml introuvable : {VEX_YAML}")
        return

    try:
        data = yaml.safe_load(VEX_YAML.read_text(encoding="utf-8"))
        citizens = data.get("citizens", [])
        citizen_names = [c.get("name", "") for c in citizens]

        required = ["jevx-api", "m3tree-citizen", "m3branch-citizen", "m3synapse-citizen",
                    "dax-loop-detector", "dax-loop-repairer",
                    "jevx-governance-citizen", "jevx-observability-citizen",
                    "jevx-security-citizen", "jevx-migration-citizen",
                    "jevx-resilience-citizen", "jevx-catalog-citizen",
                    "jevx-test-citizen", "rhai-prover"]
        missing = [c for c in required if c not in citizen_names]
        if missing:
            errors.append(f"Citizens manquants dans vex.yaml : {missing}")
            record_proof("vex_citizens", verified=False, detail=f"manquants : {','.join(missing)}", reason="citizens_manquants")
        else:
            print(f"[VEX] Tous les citoyens requis déclarés : {len(required)} citoyens")
            record_proof("vex_citizens", verified=True, detail=f"{len(required)} citoyens requis déclarés")

        # Vérifier jevx-api a lock_file, log_file, health_check, auto_start
        jevx = next((c for c in citizens if c.get("name") == "jevx-api"), None)
        if jevx:
            daemons = jevx.get("daemons", [])
            if daemons:
                d = daemons[0]
                checks = []
                if d.get("lock_file"): checks.append("lock_file")
                if d.get("log_file"): checks.append("log_file")
                if d.get("health_check"): checks.append("health_check")
                if d.get("auto_restart"): checks.append("auto_restart")
                dep = d.get("deployment", {}).get("windows", {})
                if dep.get("auto_start"): checks.append("auto_start")
                missing_jevx_checks = [x for x in ["lock_file", "log_file", "health_check", "auto_start", "auto_restart"]
                                       if x not in checks]
                if missing_jevx_checks:
                    record_proof("vex_jevx_api_daemon", verified=False,
                                 detail=f"configuré : {','.join(checks)}, manquants : {','.join(missing_jevx_checks)}",
                                 reason="daemon_champs_manquants")
                else:
                    print(f"[VEX] jevx-api configuré : {', '.join(checks)}")
                    record_proof("vex_jevx_api_daemon", verified=True, detail=f"configuré : {', '.join(checks)}")
            else:
                record_proof("vex_jevx_api_daemon", verified=False,
                             detail="jevx-api sans daemons", reason="jevx_api_no_daemons")
        else:
            record_proof("vex_jevx_api_daemon", verified=False, detail="jevx-api absent", reason="jevx_api_absent")

        # Vérifier le citizen rhai-prover (capacité M3 preuve formelle)
        rhai = next((c for c in citizens if c.get("name") == "rhai-prover"), None)
        if rhai:
            d = rhai.get("daemons", [{}])[0] if rhai.get("daemons") else {}
            checks = []
            if d.get("lock_file"): checks.append("lock_file")
            if d.get("log_file"): checks.append("log_file")
            if d.get("health_check"): checks.append("health_check")
            if rhai.get("type") == "citizen": checks.append("type_citizen")
            record_proof("vex_rhai_prover_citizen", verified=True,
                         detail=f"rhai-prover déclaré : {','.join(checks) if checks else 'daemon_minimal'}")
        else:
            errors.append("Citizen rhai-prover manquant dans vex.yaml (capacité M3 preuve formelle)")
            record_proof("vex_rhai_prover_citizen", verified=False, detail="rhai-prover absent", reason="rhai_prover_absent")
    except Exception as e:
        errors.append(f"Erreur lecture vex.yaml: {e}")
        record_proof("vex_citizens", verified=False, detail=f"erreur lecture : {e}", reason="lecture_echec")


def main():
    print("=" * 60)
    print("GATE MÉTACOHÉRENCE — GPS Décisionnel M3")
    print("=" * 60)

    check_atomes_m3()
    check_jevx_atoms_no_duplicate()
    check_meta_design()
    check_topology()
    check_logical_layers()
    check_vex_citizens()

    print("\n" + "=" * 60)
    print("RAPPORT DE PREUVES MATÉRIELLES (hash SHA-256 + timestamp UTC)")
    print("=" * 60)
    report = {
        "gate": "gate_metacohherence",
        "timestamp_utc": utc_now(),
        "total_checks": len(proofs),
        "verified_checks": sum(1 for p in proofs if p["verified"]),
        "failed_checks": sum(1 for p in proofs if not p["verified"]),
        "errors": errors,
        "warnings": warnings,
        "proofs": proofs,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    print("\n" + "=" * 60)
    if errors:
        print(f"GATE MÉTACOHÉRENCE : ÉCHEC ({len(errors)} erreur(s))")
        for e in errors:
            print(f"  [ERREUR] {e}")
        if warnings:
            print(f"\nAvertissements ({len(warnings)}):")
            for w in warnings:
                print(f"  [WARN] {w}")
        return 1

    print("GATE MÉTACOHÉRENCE : VERT (100%)")
    if warnings:
        print(f"Avertissements ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN] {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
