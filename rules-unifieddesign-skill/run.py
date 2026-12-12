import sys
from pathlib import Path


def run(rules_path: str, unified_design_path: str) -> dict:
    result = {
        "skill": "rules-unifieddesign-skill",
        "rules_path": rules_path,
        "unified_design_path": unified_design_path,
        "rules_exists": Path(rules_path).is_dir(),
        "unified_design_exists": Path(unified_design_path).is_dir(),
        "coherent": False,
        "details": {},
    }

    rules = Path(rules_path)
    ud = Path(unified_design_path)

    if rules.is_dir():
        result["details"]["rules_key_files"] = {
            "ADR": (rules / "ADR").is_dir(),
            "scripts": (rules / "scripts").is_dir(),
            ".repo-identity.yaml": (rules / ".repo-identity.yaml").is_file(),
            "REPO.yaml": (rules / "REPO.yaml").is_file(),
            ".rssignore": (rules / ".rssignore").is_file(),
        }
    if ud.is_dir():
        result["details"]["unified_design_key_files"] = {
            "ADR": (ud / "ADR").is_dir(),
            "api": (ud / "api").is_dir(),
            "atoms": (ud / "atoms").is_dir(),
            "bridges": (ud / "bridges").is_dir(),
            "catalog": (ud / "catalog").is_dir(),
            "config": (ud / "config").is_dir(),
            "contracts": (ud / "contracts").is_dir(),
            "conventions": (ud / "conventions").is_dir(),
        }

    result["coherent"] = result["rules_exists"] and result["unified_design_exists"]
    return result


if __name__ == "__main__":
    rules_path = sys.argv[1] if len(sys.argv) > 1 else "D:/DO/WEB/TOOLS/L0-CANON/RULES"
    unified_design_path = sys.argv[2] if len(sys.argv) > 2 else "D:/DO/WEB/TOOLS/L0-CANON/unified-design"
    import json
    print(json.dumps(run(rules_path, unified_design_path), indent=2, ensure_ascii=False))
