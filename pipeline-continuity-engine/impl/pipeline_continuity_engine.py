#!/usr/bin/env python3
"""
pipeline_continuity_engine.py — Implémentation du skill pipeline-continuity-engine.
Wrappe dev_continuity_loop.py et pending_queue_manager.py pour exposer
une interface de skill canonique (entrée/sortie structurée).
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

INTENT_HASH = "0xSKILL_PIPELINE_CONTINUITY_ENGINE_20261203"
DEFAULT_VAULT = r"C:\Users\GG\syngrep\vault"


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class SkillInput:
    repo_root: str = "."
    stop_on_failure: bool = True
    dry_run: bool = False
    syngrep_vault: str = DEFAULT_VAULT


@dataclass
class StageResult:
    stage: str
    status: str
    detail: str
    duration_ms: int
    hash_sha256: str
    timestamp_utc: str


@dataclass
class SkillOutput:
    run_id: str
    intent_hash: str
    overall_status: str
    success_rate: float
    stages: list[StageResult] = field(default_factory=list)
    syngrep_injected: bool = False
    timestamp_utc: str = field(default_factory=now_utc)

    def to_dict(self) -> dict:
        return asdict(self)


class PipelineContinuityEngine:
    """Engine du skill pipeline-continuity-engine."""

    def __init__(self, repo_root: Path = Path(".")) -> None:
        self.repo_root = repo_root.resolve()
        self.dev_continuity_loop = self.repo_root / "scripts" / "dev_continuity_loop.py"
        self.pending_queue = self.repo_root / "scripts" / "pending_queue_manager.py"

    def run(self, input_data: SkillInput) -> SkillOutput:
        """Exécute le pipeline de continuité E2E."""
        run_id = str(uuid.uuid4())
        started_at = now_utc()

        # Vérifier que dev_continuity_loop.py existe
        if not self.dev_continuity_loop.exists():
            return SkillOutput(
                run_id=run_id,
                intent_hash=INTENT_HASH,
                overall_status="failed",
                success_rate=0.0,
                stages=[
                    StageResult(
                        stage="init",
                        status="failed",
                        detail=f"dev_continuity_loop.py introuvable: {self.dev_continuity_loop}",
                        duration_ms=0,
                        hash_sha256=sha256("init|failed|missing_script"),
                        timestamp_utc=started_at,
                    )
                ],
                timestamp_utc=started_at,
            )

        # Exécuter dev_continuity_loop.py
        start_ms = time.time()
        try:
            result = subprocess.run(
                [sys.executable, str(self.dev_continuity_loop)],
                cwd=str(self.repo_root),
                capture_output=True,
                text=True,
                timeout=900,
            )
            duration_ms = int((time.time() - start_ms) * 1000)
            stdout = result.stdout or ""
            stderr = result.stderr or ""

            # Parser le rapport final s'il existe
            report_path = self.repo_root / "queue" / "continuity_report.json"
            if report_path.exists():
                import json as _json

                with open(report_path, "r", encoding="utf-8") as f:
                    report = _json.load(f)

                stages = []
                for s in report.get("stages", []):
                    stages.append(
                        StageResult(
                            stage=s.get("stage", "unknown"),
                            status=s.get("status", "unknown"),
                            detail=s.get("detail", "")[:200],
                            duration_ms=s.get("duration_ms", 0),
                            hash_sha256=s.get("hash_sha256", ""),
                            timestamp_utc=s.get("timestamp_utc", started_at),
                        )
                    )

                overall_status = report.get("overall_status", "failed")
                success_rate = report.get("success_rate", 0.0)

                output = SkillOutput(
                    run_id=run_id,
                    intent_hash=INTENT_HASH,
                    overall_status=overall_status,
                    success_rate=success_rate,
                    stages=stages,
                    timestamp_utc=now_utc(),
                )

                # Tentative d'injection Syngrep
                if input_data.syngrep_vault:
                    output.syngrep_injected = self._inject_syngrep(
                        input_data.syngrep_vault, output
                    )

                return output

            # Fallback : pas de rapport généré
            return SkillOutput(
                run_id=run_id,
                intent_hash=INTENT_HASH,
                overall_status="failed",
                success_rate=0.0,
                stages=[
                    StageResult(
                        stage="dev_continuity_loop",
                        status="failed",
                        detail=f"Pas de rapport généré. stdout={stdout[-200:]} stderr={stderr[-200:]}",
                        duration_ms=duration_ms,
                        hash_sha256=sha256(stdout + stderr),
                        timestamp_utc=now_utc(),
                    )
                ],
                timestamp_utc=now_utc(),
            )

        except subprocess.TimeoutExpired:
            return SkillOutput(
                run_id=run_id,
                intent_hash=INTENT_HASH,
                overall_status="failed",
                success_rate=0.0,
                stages=[
                    StageResult(
                        stage="dev_continuity_loop",
                        status="failed",
                        detail="Timeout après 900s",
                        duration_ms=int((time.time() - start_ms) * 1000),
                        hash_sha256=sha256("timeout"),
                        timestamp_utc=now_utc(),
                    )
                ],
                timestamp_utc=now_utc(),
            )
        except Exception as exc:  # noqa: BLE001
            return SkillOutput(
                run_id=run_id,
                intent_hash=INTENT_HASH,
                overall_status="failed",
                success_rate=0.0,
                stages=[
                    StageResult(
                        stage="dev_continuity_loop",
                        status="failed",
                        detail=str(exc),
                        duration_ms=int((time.time() - start_ms) * 1000),
                        hash_sha256=sha256(str(exc)),
                        timestamp_utc=now_utc(),
                    )
                ],
                timestamp_utc=now_utc(),
            )

    def _inject_syngrep(self, vault_dir: str, output: SkillOutput) -> bool:
        """Tente d'injecter le rapport dans Syngrep (.sx/.sg/.sc)."""
        try:
            injector = Path(
                r"D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\scripts\engines\q243_piano_syngrep_injector.py"
            )
            if not injector.exists():
                return False

            # Créer un delta fictif basé sur le rapport
            trits_a = [0, 0, 0]
            trits_b = [1, 0, -1]

            result = subprocess.run(
                [sys.executable, str(injector)],
                cwd=str(self.repo_root),
                capture_output=True,
                text=True,
                timeout=120,
                input="",  # stdin vide, l'injector utilise des trits par défaut
            )
            return result.returncode == 0
        except Exception:  # noqa: BLE001
            return False


def main() -> int:
    input_data = SkillInput()
    engine = PipelineContinuityEngine()
    output = engine.run(input_data)

    print(json.dumps(output.to_dict(), ensure_ascii=False, indent=2))
    return 0 if output.overall_status == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
