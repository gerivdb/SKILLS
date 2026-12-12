# tests/test_cline_cdp_navigator_citizen_skill.py - Tests unitaires du skill cline-citizen-cdp-navigator (ENV2)

import json
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CITIZEN_MD = SKILL_DIR / "SKILL.md"
RUN_PS1 = SKILL_DIR / "cline-cdp-navigator-citizen-skill.ps1"


def test_skill_md_exists():
    assert CITIZEN_MD.exists(), "SKILL.md doit exister"


def test_skill_md_contains_citizen_info():
    content = CITIZEN_MD.read_text(encoding="utf-8")
    assert "CLINE_CDP_NAVIGATOR" in content
    assert "cdp_intent" in content
    assert "cdp_navigate" in content


def test_run_ps1_exists():
    assert RUN_PS1.exists(), "cline-cdp-navigator-citizen-skill.ps1 doit exister"


def test_run_ps1_contains_invocation():
    content = RUN_PS1.read_text(encoding="utf-8")
    assert "CITIZEN.md" in content
    assert "run.ps1" in content
    assert "pwsh" in content
