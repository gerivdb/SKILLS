import sys
from pathlib import Path


def run(rules_path: str, topos_path: str) -> dict:
    result = {
        "skill": "rules-topos-skill",
        "rules_path": rules_path,
        "topos_path": topos_path,
        "rules_exists": Path(rules_path).is_dir(),
        "topos_exists": Path(topos_path).is_dir(),
        "coherent": False,
        "details": {},
    }

    rules = Path(rules_path)
    tp = Path(topos_path)

    if rules.is_dir():
        result["details"]["rules_key_files"] = {
            "ADR": (rules / "ADR").is_dir(),
            "scripts": (rules / "scripts").is_dir(),
            ".repo-identity.yaml": (rules / ".repo-identity.yaml").is_file(),
            "REPO.yaml": (rules / "REPO.yaml").is_file(),
            ".rssignore": (rules / ".rssignore").is_file(),
        }
    if tp.is_dir():
        result["details"]["topos_key_files"] = {
            "ADR": (tp / "ADR").is_dir(),
            "config": (tp / "config").is_dir(),
            "docs": (tp / "docs").is_dir(),
            "exports": (tp / "exports").is_dir(),
            "envs": (tp / "envs").is_dir(),
        }

    result["coherent"] = result["rules_exists"] and result["topos_exists"]
    return result


if __name__ == "__main__":
    rules_path = sys.argv[1] if len(sys.argv) > 1 else "D:/DO/WEB/TOOLS/L0-CANON/RULES"
    topos_path = sys.argv[2] if len(sys.argv) > 2 else "D:/DO/WEB/TOOLS/L1-INFRA/TOPOS"
    import json
    print(json.dumps(run(rules_path, topos_path), indent=2, ensure_ascii=False))
