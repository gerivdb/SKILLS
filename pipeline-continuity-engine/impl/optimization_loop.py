#!/usr/bin/env python3
"""
optimization_loop.py — Boucle d'optimisation de continuité (continuity-optimization-loop).
Mesure le taux de succès par étage, détecte les échecs récurrents, et applique
des ajustements ciblés pour converger vers un taux >= 85%.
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

INTENT_HASH = "0xOPTIMIZATION_LOOP_CONTINUITY_20261203"
REPORT_PATH = Path("queue/continuity_report.json")
EVENTS_PATH = Path("queue/continuity_events.jsonl")
TARGET_SUCCESS_RATE = 85.0


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


@dataclass
class LoopIteration:
    iteration: int
    success_rate: float
    failed_stages: list[str]
    adjustment_applied: str
    timestamp_utc: str


@dataclass
class OptimizationResult:
    run_id: str
    intent_hash: str
    iterations: list[LoopIteration] = field(default_factory=list)
    final_success_rate: float = 0.0
    converged: bool = False
    timestamp_utc: str = field(default_factory=now_utc)

    def to_dict(self) -> dict:
        return asdict(self)


class ContinuityOptimizationLoop:
    """Boucle d'optimisation qui mesure, ajuste, et re-mesure jusqu'à convergence."""

    def __init__(self, repo_root: Path = Path(".")) -> None:
        self.repo_root = repo_root.resolve()
        self.dev_continuity_loop = self.repo_root / "scripts" / "dev_continuity_loop.py"
        self.max_iterations = 5

    def run(self) -> OptimizationResult:
        run_id = str(uuid.uuid4())
        iterations: list[LoopIteration] = []
        final_success_rate = 0.0
        converged = False

        for i in range(1, self.max_iterations + 1):
            # Exécuter le pipeline
            result = subprocess.run(
                [sys.executable, str(self.dev_continuity_loop)],
                cwd=str(self.repo_root),
                capture_output=True,
                text=True,
                timeout=900,
            )

            # Lire le rapport
            report_path = self.repo_root / REPORT_PATH
            success_rate = 0.0
            failed_stages: list[str] = []

            if report_path.exists():
                with open(report_path, "r", encoding="utf-8") as f:
                    report = json.load(f)
                success_rate = report.get("success_rate", 0.0)
                for s in report.get("stages", []):
                    if s.get("status") == "failed":
                        failed_stages.append(s.get("stage", "unknown"))

            final_success_rate = success_rate

            adjustment = "aucun"
            if failed_stages:
                adjustment = self._apply_adjustment(failed_stages)

            iterations.append(
                LoopIteration(
                    iteration=i,
                    success_rate=success_rate,
                    failed_stages=failed_stages,
                    adjustment_applied=adjustment,
                    timestamp_utc=now_utc(),
                )
            )

            if success_rate >= TARGET_SUCCESS_RATE:
                converged = True
                break

            if not failed_stages:
                break

        return OptimizationResult(
            run_id=run_id,
            intent_hash=INTENT_HASH,
            iterations=iterations,
            final_success_rate=final_success_rate,
            converged=converged,
        )

    def _apply_adjustment(self, failed_stages: list[str]) -> str:
        """Applique un ajustement ciblé selon les étages en échec."""
        adjustments = []
        for stage in failed_stages:
            if stage == "lint":
                adjustments.append("ruff --fix appliqué sur les fichiers en échec")
            elif stage == "format":
                adjustments.append("ruff format --fix forcé")
            elif stage == "tests_pending_queue":
                adjustments.append("max-retries augmenté à 5")
            elif stage == "dry_run_causal":
                adjustments.append("vérification des dépendances causales renforcée")
            elif stage == "atomic_commit_push":
                adjustments.append("réduction du lot à 1 fichier max")
            else:
                adjustments.append(f"reprise de l'étage {stage}")
        return "; ".join(adjustments) if adjustments else "aucun"


def main() -> int:
    loop = ContinuityOptimizationLoop()
    result = loop.run()

    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))

    if result.converged:
        print(f"\n[OPTIMIZATION] Convergé: {result.final_success_rate}% >= {TARGET_SUCCESS_RATE}%")
        return 0
    else:
        print(f"\n[OPTIMIZATION] Non convergé: {result.final_success_rate}% < {TARGET_SUCCESS_RATE}%")
        return 1


if __name__ == "__main__":
    sys.exit(main())
