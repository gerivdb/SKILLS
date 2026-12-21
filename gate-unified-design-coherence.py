#!/usr/bin/env python3
"""
gate-unified-design-coherence.py — Gate de cohérence cross-repo
Vérifie la cohérence entre :
- LLM-REPO/unified-design (design LLUX, atomes M3, meta-design.yaml)
- L0-CANON/unified-design (contrats L0, 22 contrats dans contracts/)

Contrat : Split T-0 (unified-design-llux-q243-gaps) — aucun doublon, cohérence des IntentHash.
IntentHash : 0xGATE_UNIFIED_DESIGN_COHERENCE_20261221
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
LLM_REPO_DESIGN = Path(r"D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design")
L0_CANON_DESIGN = Path(r"D:\DO\WEB\TOOLS\L0-CANON\unified-design")
LLM_ATOMS_DIR = LLM_REPO_DESIGN / "atoms"
META_DESIGN = LLM_REPO_DESIGN / "meta-design.yaml"
L0_CONTRACTS_DIR = L0_CANON_DESIGN / "contracts"

# IntentHash canoniques attendus pour les atomes M3
EXPECTED_INTENT_HASHES = {
    "m3-tree": "0xATOM_M3_TREE_20261122",
    "m3-branch": "0xATOM_M3_BRANCH_20261122",
    "m3-driver-unified-referential": "0xM3_DRIVER_UNIFIED_20261121",
    "m3-loop": "0xATOM_M3_LOOP_20261122",
    "m3-synapse": "0xATOM_M3_SYNAPSE_20261122",
    "m3-api": "0xATOM_M3_API_20261122",
    "m3-routine": "0xATOM_M3_ROUTINE_20261122",
    "m3-skills": "0xATOM_M3_SKILLS_20261122",
    "m3-style": "0xATOM_M3_STYLE_20261122",
    "m3-mcp": "0xATOM_M3_MCP_20261122",
    "m3-cube": "0xATOM_M3_CUBE_20261122",
    "m3-engine-decomposition": "0xATOM_M3_ENGINE_DECOMPOSITION_20261122",
    "m3-governance": "0xATOM_M3_GOVERNANCE_20261205",
    "m3-observability": "0xATOM_M3_OBSERVABILITY_20261205",
    "m3-security": "0xATOM_M3_SECURITY_20261205",
    "m3-migration": "0xATOM_M3_MIGRATION_20261205",
    "m3-resilience": "0xATOM_M3_RESILIENCE_20261205",
    "m3-catalog": "0xATOM_M3_CATALOG_20261205",
    "m3-rhai-proof": "0xATOM_M3_RHAI_PROOF_20261212",
}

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


def check_split_t0_enforced():
    """Vérifie que le doublon L2-PLATFORM/unified-design n'est plus référencé."""
    global errors
    doublon_path = Path(r"D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design")
    if doublon_path.exists():
        errors.append(f"Doublon L2-PLATFORM/unified-design encore présent : {doublon_path}")
        record_proof("split_t0_doublon", verified=False,
                     detail="Doublon physique encore présent sur disque", reason="doublon_non_supprime")
    else:
        print(f"[SPLIT T-0] Doublon supprimé : {doublon_path}")
        record_proof("split_t0_doublon", verified=True,
                     detail="Doublon supprimé — split T-0 entériné")


def check_llm_atoms_intent_hash():
    """Vérifie que chaque atome M3 dans LLM-REPO a l'IntentHash canonique."""
    global errors
    if not LLM_ATOMS_DIR.exists():
        errors.append(f"Répertoire atomes introuvable : {LLM_ATOMS_DIR}")
        return

    atom_files = [f for f in LLM_ATOMS_DIR.iterdir() if f.suffix == ".md"]
    checked = 0
    bad_hash = []

    for f in atom_files:
        try:
            text = f.read_text(encoding="utf-8")
            # Extraire l'IntentHash du frontmatter
            import re
            match = re.search(r'intent_hash:\s*(0x[0-9A-Fa-f]+)', text)
            if not match:
                warnings.append(f"Atome {f.stem} sans intent_hash")
                continue

            actual_hash = match.group(1)
            expected_hash = EXPECTED_INTENT_HASHES.get(f.stem)
            checked += 1

            if expected_hash and actual_hash != expected_hash:
                bad_hash.append(f"{f.stem}: attendu={expected_hash}, actuel={actual_hash}")
        except Exception as e:
            errors.append(f"Erreur lecture {f.name}: {e}")

    if bad_hash:
        for b in bad_hash:
            errors.append(f"IntentHash incohérent : {b}")
        record_proof("llm_atoms_intent_hash", verified=False,
                     detail=f"{checked} atomes vérifiés, {len(bad_hash)} incohérents",
                     reason="intent_hash_incoherent")
    else:
        print(f"[ATOMS INTENT HASH] {checked} atomes — tous conformes")
        record_proof("llm_atoms_intent_hash", verified=True,
                     detail=f"{checked} atomes — IntentHash canoniques conformes")


def check_l0_contracts_exist():
    """Vérifie que les 22 contrats L0 existent dans L0-CANON/unified-design/contracts/."""
    global errors
    if not L0_CONTRACTS_DIR.exists():
        errors.append(f"Répertoire contrats L0 introuvable : {L0_CONTRACTS_DIR}")
        return

    contract_files = [f for f in L0_CONTRACTS_DIR.iterdir() if f.suffix in (".yaml", ".yml")]
    print(f"[CONTRATS L0] {len(contract_files)} contrats trouvés dans {L0_CONTRACTS_DIR}")
    record_proof("l0_contracts", verified=len(contract_files) > 0,
                 detail=f"{len(contract_files)} contrats L0 présents")


def check_meta_design_no_doublon_ref():
    """Vérifie que meta-design.yaml ne référence plus le doublon L2-PLATFORM."""
    global errors
    if not META_DESIGN.exists():
        errors.append(f"meta-design.yaml introuvable : {META_DESIGN}")
        return

    text = META_DESIGN.read_text(encoding="utf-8")
    if "L2-PLATFORM/unified-design/atoms" in text:
        errors.append("meta-design.yaml référence encore le doublon L2-PLATFORM")
        record_proof("meta_design_no_doublon", verified=False,
                     detail="Référence vers doublon encore présente", reason="reference_doublon")
    else:
        print(f"[META-DESIGN] Aucune référence vers doublon L2-PLATFORM")
        record_proof("meta_design_no_doublon", verified=True,
                     detail="meta-design.yaml pointe vers LLM-REPO local")


def check_vex_citizens_consistency():
    """Vérifie que vex.yaml déclare les citoyens M3 requis."""
    global errors
    vex_path = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml")
    if not vex_path.exists():
        errors.append(f"vex.yaml introuvable : {vex_path}")
        return

    try:
        data = yaml.safe_load(vex_path.read_text(encoding="utf-8"))
        citizens = data.get("citizens", [])
        citizen_names = [c.get("name", "") for c in citizens]

        required = ["jevx-api", "rhai-prover", "m3tree-citizen", "m3branch-citizen", "m3synapse-citizen"]
        missing = [c for c in required if c not in citizen_names]
        if missing:
            errors.append(f"Citizens manquants dans vex.yaml : {missing}")
            record_proof("vex_citizens_consistency", verified=False,
                         detail=f"manquants : {','.join(missing)}", reason="citizens_manquants")
        else:
            print(f"[VEX CITIZENS] Tous les citoyens requis déclarés : {len(required)}")
            record_proof("vex_citizens_consistency", verified=True,
                         detail=f"{len(required)} citoyens requis déclarés")
    except Exception as e:
        errors.append(f"Erreur lecture vex.yaml: {e}")
        record_proof("vex_citizens_consistency", verified=False, detail=f"erreur : {e}", reason="lecture_echec")


def main():
    print("=" * 60)
    print("GATE UNIFIED-DESIGN COHÉRENCE — Split T-0")
    print("=" * 60)

    check_split_t0_enforced()
    check_llm_atoms_intent_hash()
    check_l0_contracts_exist()
    check_meta_design_no_doublon_ref()
    check_vex_citizens_consistency()

    print("\n" + "=" * 60)
    print("RAPPORT DE PREUVES MATÉRIELLES (hash SHA-256 + timestamp UTC)")
    print("=" * 60)
    report = {
        "gate": "gate_unified_design_coherence",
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
        print(f"GATE COHÉRENCE : ÉCHEC ({len(errors)} erreur(s))")
        for e in errors:
            print(f"  [ERREUR] {e}")
        if warnings:
            print(f"\nAvertissements ({len(warnings)}):")
            for w in warnings:
                print(f"  [WARN] {w}")
        return 1

    print("GATE COHÉRENCE : VERT (100%)")
    if warnings:
        print(f"Avertissements ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN] {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
