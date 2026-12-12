# tests/test_swarm_lease_manager_citizen_skill.py - Tests unitaires du skill swarm-lease-manager-citizen (ENV2)

import json
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CITIZEN_MD = SKILL_DIR / "SKILL.md"
RUN_PS1 = SKILL_DIR / "swarm-lease-manager-citizen-skill.ps1"


def test_skill_md_exists():
    assert CITIZEN_MD.exists(), "SKILL.md doit exister"


def test_skill_md_contains_citizen_info():
    content = CITIZEN_MD.read_text(encoding="utf-8")
    assert "SWARM_LEASE_MANAGER" in content
    assert "lease_take" in content
    assert "lease_release" in content


def test_run_ps1_exists():
    assert RUN_PS1.exists(), "swarm-lease-manager-citizen-skill.ps1 doit exister"


def test_run_ps1_contains_invocation():
    content = RUN_PS1.read_text(encoding="utf-8")
    assert "CITIZEN.md" in content
    assert "run.ps1" in content
    assert "pwsh" in content
