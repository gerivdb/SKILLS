#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
T-028 — Tests d'intégration ENV2 complets.

Valide l'intégration de :
- ENV2-UI-KIT (framework UI léger)
- ENV2-CAUSAL-DB (stockage graphes causaux + proofHash)
- ENV2-LLM-LIGHT (moteur inférence LLM léger)
- ENV2-BUILD-TOOLS (chaîne de compilation ENV2)
- Concepts SIDEKEEP-X-2 : proofHash, QUANTX scoring, directives causales,
  CitizenBlueprintConfig, Capsule v2

Enregistre les résultats dans DAX (skills_database.db).
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ============================================================================
# 1. Import des modules des 4 nouveaux repos + concepts SIDEKEEP-X-2
# ============================================================================

# ENV2-CAUSAL-DB
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L2-PLATFORM\ENV2-CAUSAL-DB\src")
from causal_db import CausalDB as Env2CausalDB, compute_node_hash as env2_compute_node_hash  # noqa: E402

# QUANTX scoring
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L2-PLATFORM\QUANTX\scoring")
from quantx_score import compute_quantx_score as quantx_compute_score  # noqa: E402

# WEBX edge directives
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX\src")
from edge_directives import EdgeDirectiveRegistry, VALID_DIRECTIVES as WEBX_DIRECTIVES  # noqa: E402

# ENV2-LLM-LIGHT
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L2-PLATFORM\ENV2-LLM-LIGHT\src")
from gguf_loader import detect_quantization as llm_detect_quant  # noqa: E402

# ENV2-BUILD-TOOLS
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L2-PLATFORM\ENV2-BUILD-TOOLS\src")
from hardware_detector import detect_hardware as build_detect_hardware  # noqa: E402

# DAX capsule v2
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts")
from capsule_v2 import (  # noqa: E402
    build_session_resume_capsule,
    CapsuleNode,
    CapsuleEdge,
    store_capsule,
    ensure_capsule_schema,
    retrieve_capsule,
    list_capsules,
)

# VEX CitizenBlueprintConfig
sys.path.insert(0, r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\contracts")
import json as _json


# ============================================================================
# 2. Tests d'intégration
# ============================================================================

results: list[dict[str, Any]] = []


def record_test(name: str, passed: bool, detail: str = "") -> None:
    results.append({"name": name, "passed": passed, "detail": detail, "timestamp_utc": utc_now()})
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {detail}")


def test_t28_01_causal_db_proofhash_chain() -> None:
    """T-028-01 : ENV2-CAUSAL-DB avec chaîne de hachage proofHash."""
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = Env2CausalDB(str(Path(tmp) / "causal.db"))
            n1 = db.add_node(
                ref="REF-001", title="Root invariant", kind="contrainte",
                causal_class="invariant", faits="Pas d'AVX2 sur E5620",
                preuves="SHA-256 CPU", is_private=False,
            )
            n2 = db.add_node(
                ref="REF-002", title="Child note", kind="note",
                causal_class="agilite", parent_id=n1,
                faits="Note enfant", preuves="Lien parent-enfant",
                is_private=False,
            )
            db.add_edge(source_id=n1, target_id=n2, directive="@inherit")
            result = db.verify_hash_chain()
            assert result["valid"] is True, f"Chaîne rompue: {result['broken_refs']}"
            assert result["checked_count"] == 2
            # Vérifier que modifier un proofHash rend la chaîne invalide
            db._conn.execute(
                "UPDATE causal_nodes SET proof_hash = 'tampered' WHERE id = ?", (n1,)
            )
            db._conn.commit()
            result2 = db.verify_hash_chain()
            assert result2["valid"] is False
            assert "REF-001" in result2["broken_refs"]
            db.close()
        record_test("T-028-01 causal_db_proofhash_chain", True,
                    "Chaîne de hachage proofHash valide, détection de rupture OK")
    except Exception as exc:
        record_test("T-028-01 causal_db_proofhash_chain", False, str(exc))


def test_t28_02_quantx_scoring_with_causal_db() -> None:
    """T-028-02 : QUANTX scoring sur nœuds de ENV2-CAUSAL-DB."""
    try:
        tmp_dir = tempfile.mkdtemp()
        db_path = str(Path(tmp_dir) / "causal.db")
        db = Env2CausalDB(db_path)
        try:
            n1 = db.add_node(
                ref="REF-001", title="Nœud mature", kind="concept",
                causal_class="invariant",
                faits="Fait concret vérifiable",
                hypotheses="Hypothèse testable",
                preuves="Preuve matérielle avec hash",
                sources_url="https://example.com",
                is_private=False,
            )
            edges = [
                {"source_id": n1, "target_id": n1, "directive": "@inherit"},
            ]
            node = db.get_node(n1)
            score = quantx_compute_score(node, edges)
            assert score["status"] == "mature", f"Attendu mature, obtenu {score['status']}, score={score['score']}"
            assert score["score"] >= 50, f"Score {score['score']} < 50"
            assert score["structure_pts"] == 40, f"structure_pts={score['structure_pts']}, attendu 40"
            assert score["sources_pts"] == 10, f"sources_pts={score['sources_pts']}, attendu 10"
        finally:
            db.close()
        record_test("T-028-02 quantx_scoring_causal_db", True,
                    f"Score QUANTX={score['score']}/100, statut={score['status']}")
    except Exception as exc:
        record_test("T-028-02 quantx_scoring_causal_db", False, str(exc))


def test_t28_03_webx_edge_directives_with_causal_db() -> None:
    """T-028-03 : WEBX directives causales avec nœuds de ENV2-CAUSAL-DB."""
    try:
        registry = EdgeDirectiveRegistry()
        e1 = registry.add(
            source_id="REF-001", target_id="REF-002",
            directive="@inherit", note="Héritage propriétés",
        )
        e2 = registry.add(
            source_id="REF-002", target_id="REF-003",
            directive="@check", note="Preuve SHA-256 vérifiée",
        )
        e3 = registry.add(
            source_id="REF-001", target_id="REF-003",
            directive="@override", note="Surcharge de règle",
        )
        result = registry.verify_all()
        assert result["valid"] is True
        assert result["total"] == 3
        # Vérifier que toutes les directives sont reconnues
        for e in [e1, e2, e3]:
            assert e.directive in WEBX_DIRECTIVES
            assert e.proof_hash != ""
        record_test("T-028-03 webx_edge_directives_causal_db", True,
                    f"{result['total']} arêtes avec directives causales, preuve OK")
    except Exception as exc:
        record_test("T-028-03 webx_edge_directives_causal_db", False, str(exc))


def test_t28_04_llm_light_quantization_detection() -> None:
    """T-028-04 : ENV2-LLM-LIGHT détection de quantification GGUF."""
    try:
        q1 = llm_detect_quant("model.q4_0.gguf")
        q2 = llm_detect_quant("llama.q8_0.gguf")
        q3 = llm_detect_quant("model.gguf")
        assert q1 == "Q4_0"
        assert q2 == "Q8_0"
        assert q3 == "UNKNOWN"
        record_test("T-028-04 llm_light_quantization", True,
                    f"Détection Q4_0, Q8_0, UNKNOWN OK")
    except Exception as exc:
        record_test("T-028-04 llm_light_quantization", False, str(exc))


def test_t28_05_build_tools_hardware_detection() -> None:
    """T-028-05 : ENV2-BUILD-TOOLS détection matériel ENV2."""
    try:
        hw = build_detect_hardware()
        assert hasattr(hw, 'has_avx2')
        assert hasattr(hw, 'has_sse42')
        assert hasattr(hw, 'is_env2_compatible')
        assert hasattr(hw, 'warnings')
        # Sur le matériel ENV2 réel (Xeon E5620), AVX2 devrait être absent
        if hw.has_avx2:
            assert hw.is_env2_compatible is False
        else:
            assert hw.is_env2_compatible is True
        record_test("T-028-05 build_tools_hardware", True,
                    f"Matériel ENV2 compatible={hw.is_env2_compatible}, AVX2={hw.has_avx2}")
    except Exception as exc:
        record_test("T-028-05 build_tools_hardware", False, str(exc))


def test_t28_06_dax_capsule_v2_storage() -> None:
    """T-028-06 : DAX capsule v2 stockage et récupération."""
    try:
        tmp_dir = tempfile.mkdtemp()
        db_path = str(Path(tmp_dir) / "capsule.db")
        try:
            con = sqlite3.connect(db_path)
            ensure_capsule_schema(con)
            con.close()

            nodes = [
                CapsuleNode(
                    ref="REF-001", title="Invariant", causal_class="invariant", kind="contrainte",
                    parent_id=None, summary="Contrainte ENV2", faits="Pas d'AVX2",
                    hypotheses="SSE4.2 supporté", preuves="Hash CPU", proof_hash="hash1",
                    is_private=False, node_status="mature",
                ),
                CapsuleNode(
                    ref="REF-002", title="Privé", causal_class="agilite", kind="note",
                    parent_id=None, summary="Nœud privé", faits="", hypotheses="",
                    preuves="", proof_hash="hash2", is_private=True,
                ),
            ]
            edges = [
                CapsuleEdge(source_ref="REF-001", target_ref="REF-002", directive="@inherit"),
            ]
            result = build_session_resume_capsule(
                nodes, edges, scope="all", max_chars=5000,
            )
            capsule_id = store_capsule(db_path, result, "integration_test")

            retrieved = retrieve_capsule(db_path, capsule_id)
            assert retrieved is not None, f"Capsule {capsule_id} introuvable dans DAX"
            assert retrieved["graph_hash"] == result.graph_hash, f"Hash mismatch: DB={retrieved['graph_hash']} vs computed={result.graph_hash}"
            assert retrieved["scope"] == "integration_test", f"Scope={retrieved['scope']}, attendu 'integration_test'"
            assert retrieved["included_count"] == 1, f"included_count={retrieved['included_count']}, attendu 1"
            assert retrieved["excluded_private_count"] == 1, f"excluded_private_count={retrieved['excluded_private_count']}, attendu 1"

            all_caps = list_capsules(db_path)
            assert len(all_caps) == 1
        finally:
            Path(db_path).unlink()
        record_test("T-028-06 dax_capsule_v2_storage", True,
                    f"Capsule stockée et récupérée: {capsule_id}")
    except Exception as exc:
        record_test("T-028-06 dax_capsule_v2_storage", False, f"{type(exc).__name__}: {exc}")


def test_t28_07_vex_citizen_blueprint_config() -> None:
    """T-028-07 : VEX CitizenBlueprintConfig avec champs SIDEKEEP-X-2."""
    try:
        schema_path = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\contracts\citizen_blueprint.json")
        schema = _json.loads(schema_path.read_text(encoding="utf-8"))
        assert schema["title"] == "CitizenBlueprintConfig"
        assert "schema" in schema["required"]
        assert "invariants" in schema["required"]
        assert "lluxGuard" in schema["required"]
        assert "clawxAllowedFields" in schema["required"]
        assert "wazaaRoutes" in schema["required"]
        # Vérifier la structure invariants
        inv = schema["properties"]["invariants"]["properties"]
        assert "exclude_private" in inv
        assert "block_divergent" in inv
        assert "require_proof" in inv
        assert "min_quantx_score" in inv
        # Vérifier lluxGuard
        lg = schema["properties"]["lluxGuard"]["properties"]
        assert "required" in lg
        assert "modelPath" in lg
        record_test("T-028-07 vex_citizen_blueprint", True,
                    "Schéma CitizenBlueprintConfig avec champs SIDEKEEP-X-2 OK")
    except Exception as exc:
        record_test("T-028-07 vex_citizen_blueprint", False, str(exc))


def test_t28_08_env2_ui_kit_structure() -> None:
    """T-028-08 : ENV2-UI-KIT structure de fichiers."""
    try:
        ui_kit_path = Path(r"D:\DO\WEB\TOOLS\L2-PLATFORM\ENV2-UI-KIT")
        required_files = [
            "README.md", "SKILL.md", "REPO.yaml", ".gitignore",
            "index.html",
            "styles/base.css", "styles/components.css", "styles/theme.css",
            "src/utils/dom.js", "src/utils/hash.js",
            "src/components/card.js", "src/components/button.js", "src/components/panel.js",
            "src/app.js",
            "scripts/build.sh",
        ]
        for f in required_files:
            assert (ui_kit_path / f).exists(), f"Fichier manquant: {f}"
        record_test("T-028-08 env2_ui_kit_structure", True,
                    f"{len(required_files)} fichiers ENV2-UI-KIT présents")
    except Exception as exc:
        record_test("T-028-08 env2_ui_kit_structure", False, str(exc))


def test_t28_09_sidekeep_x2_concepts_integration() -> None:
    """T-028-09 : Intégration complète des concepts SIDEKEEP-X-2."""
    try:
        tmp_dir = tempfile.mkdtemp()
        db_path = str(Path(tmp_dir) / "causal.db")
        db = Env2CausalDB(db_path)
        try:
            n1 = db.add_node(
                ref="REF-001", title="Intégration test", kind="concept",
                causal_class="invariant",
                faits="Intégration des concepts SIDEKEEP-X-2 dans ENV2",
                hypotheses="Tous les composants fonctionnent ensemble",
                preuves="Tests d'intégration passés",
                sources_url="https://github.com/gerivdb/SIDEKEEP-X-2",
                is_private=False,
            )
            # 2. Calculer QUANTX score
            node = db.get_node(n1)
            edges = [{"source_id": n1, "target_id": n1, "directive": "@inherit"}]
            score = quantx_compute_score(node, edges)
            assert score["status"] == "mature"
            # 3. Créer une arête avec directive (WEBX)
            registry = EdgeDirectiveRegistry()
            edge = registry.add(
                source_id="REF-001", target_id="REF-001",
                directive="@inherit", note="Auto-référence pour test",
            )
            # 4. Générer une capsule v2 (DAX)
            capsule_nodes = [
                CapsuleNode(
                    ref="REF-001", title=node["title"], causal_class=node["causal_class"],
                    kind=node["kind"], parent_id=node["parent_id"],
                    summary=node["summary"], faits=node["faits"],
                    hypotheses=node["hypotheses"], preuves=node["preuves"],
                    proof_hash=node["proof_hash"], is_private=False,
                    node_status="mature",
                ),
            ]
            capsule_edges = [
                CapsuleEdge(
                    source_ref="REF-001", target_ref="REF-001",
                    directive=edge.directive, note=edge.note,
                ),
            ]
            capsule = build_session_resume_capsule(
                capsule_nodes, capsule_edges, scope="all", max_chars=10000,
            )
            assert capsule.graph_hash != ""
            assert capsule.included_count == 1
            # 5. Vérifier que le proofHash du nœud est préservé dans la capsule
            assert node["proof_hash"] in capsule.markdown
        finally:
            db.close()
        record_test("T-028-09 sidekeep_x2_integration", True,
                    "proofHash + QUANTX + directives + capsule v2 intégrés")
    except Exception as exc:
        record_test("T-028-09 sidekeep_x2_integration", False, str(exc))


def test_t28_10_record_results_in_dax() -> None:
    """T-028-10 : Enregistrement des résultats d'intégration dans DAX."""
    try:
        dax_db = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
        if not Path(dax_db).exists():
            record_test("T-028-10 record_results_dax", False, "Base DAX introuvable")
            return

        # Calculer un hash de synthèse des résultats
        results_json = json.dumps(results, ensure_ascii=False, sort_keys=True)
        results_hash = sha256_hex(results_json)

        con = sqlite3.connect(dax_db)
        try:
            cur = con.cursor()
            # Créer une table pour les résultats d'intégration si nécessaire
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS integration_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_name TEXT NOT NULL,
                    passed INTEGER NOT NULL,
                    detail TEXT,
                    timestamp_utc TEXT NOT NULL,
                    results_hash_sha256 TEXT NOT NULL
                )
                """
            )
            for r in results:
                cur.execute(
                    """
                    INSERT INTO integration_results
                    (test_name, passed, detail, timestamp_utc, results_hash_sha256)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (r["name"], 1 if r["passed"] else 0, r["detail"],
                     r["timestamp_utc"], results_hash),
                )
            con.commit()
        finally:
            con.close()

        record_test("T-028-10 record_results_dax", True,
                    f"{len(results)} résultats enregistrés, hash={results_hash[:16]}...")
    except Exception as exc:
        record_test("T-028-10 record_results_dax", False, str(exc))


# ============================================================================
# 3. Exécution
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("T-028 — Tests d'intégration ENV2 complets")
    print("=" * 70)
    print(f"Démarré : {utc_now()}")
    print()

    test_t28_01_causal_db_proofhash_chain()
    test_t28_02_quantx_scoring_with_causal_db()
    test_t28_03_webx_edge_directives_with_causal_db()
    test_t28_04_llm_light_quantization_detection()
    test_t28_05_build_tools_hardware_detection()
    test_t28_06_dax_capsule_v2_storage()
    test_t28_07_vex_citizen_blueprint_config()
    test_t28_08_env2_ui_kit_structure()
    test_t28_09_sidekeep_x2_concepts_integration()

    # Enregistrer les résultats dans DAX
    test_t28_10_record_results_in_dax()

    print()
    print("=" * 70)
    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    print(f"Résultat : {passed}/{total} tests passés")
    if passed == total:
        print("TOUS LES TESTS D'INTÉGRATION ENV2 SONT PASSÉS")
    else:
        print("CERTAINS TESTS ONT ÉCHOUÉ")
        for r in results:
            if not r["passed"]:
                print(f"  ÉCHEC: {r['name']} - {r['detail']}")
    print(f"Terminé : {utc_now()}")
    print("=" * 70)

    sys.exit(0 if passed == total else 1)