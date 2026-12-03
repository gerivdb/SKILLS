import sys
from pathlib import Path


def run(rules_path: str, nexus_path: str) -> dict:
    result = {
        "skill": "rules-nexus-skill",
        "rules_path": rules_path,
        "nexus_path": nexus_path,
        "rules_exists": Path(rules_path).is_dir(),
        "nexus_exists": Path(nexus_path).is_dir(),
        "coherent": False,
        "details": {},
    }

    rules = Path(rules_path)
    nx = Path(nexus_path)

    if rules.is_dir():
        result["details"]["rules_key_files"] = {
            "ADR": (rules / "ADR").is_dir(),
            "scripts": (rules / "scripts").is_dir(),
            ".repo-identity.yaml": (rules / ".repo-identity.yaml").is_file(),
            "REPO.yaml": (rules / "REPO.yaml").is_file(),
            ".rssignore": (rules / ".rssignore").is_file(),
        }
    if nx.is_dir():
        result["details"]["nexus_key_files"] = {
            "ADR": (nx / "ADR").is_dir(),
            "config": (nx / "config").is_dir(),
            "docs": (nx / "docs").is_dir(),
            "rule_bridge_schema": (nx / "TOOLS" / "audit-anything" / "rules" / "rule_bridge_schema.py").is_file(),
        }

    result["coherent"] = result["rules_exists"] and result["nexus_exists"]
    return result


if __name__ == "__main__":
    rules_path = sys.argv[1] if len(sys.argv) > 1 else "D:/DO/WEB/TOOLS/L0-CANON/RULES"
    nexus_path = sys.argv[2] if len(sys.argv) > 2 else "D:/DO/WEB/TOOLS/L1-INFRA/NEXUS"
    import json
    print(json.dumps(run(rules_path, nexus_path), indent=2, ensure_ascii=False))
