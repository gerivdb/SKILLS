# tests/test_kilo_config_guardian_citizen_skill.py - Tests unitaires du skill kilo-config-guardian-citizen (ENV2)

import json
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CITIZEN_MD = SKILL_DIR / "SKILL.md"
RUN_PS1 = SKILL_DIR / "kilo-config-guardian-citizen-skill.ps1"


def test_skill_md_exists():
    assert CITIZEN_MD.exists(), "SKILL.md doit exister"


def test_skill_md_contains_citizen_info():
    content = CITIZEN_MD.read_text(encoding="utf-8")
    assert "KILO_CONFIG_GUARDIAN" in content
    assert "config_validate" in content
    assert "config_drift_detect" in content


def test_run_ps1_exists():
    assert RUN_PS1.exists(), "kilo-config-guardian-citizen-skill.ps1 doit exister"


def test_run_ps1_contains_invocation():
    content = RUN_PS1.read_text(encoding="utf-8")
    assert "CITIZEN.md" in content
    assert "run.ps1" in content
    assert "pwsh" in content
