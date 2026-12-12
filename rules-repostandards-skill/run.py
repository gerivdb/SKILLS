import sys
from pathlib import Path


def run(rules_path: str, repo_standards_path: str) -> dict:
    result = {
        "skill": "rules-repostandards-skill",
        "rules_path": rules_path,
        "repo_standards_path": repo_standards_path,
        "rules_exists": Path(rules_path).is_dir(),
        "repo_standards_exists": Path(repo_standards_path).is_dir(),
        "coherent": False,
        "details": {},
    }

    rules = Path(rules_path)
    rs = Path(repo_standards_path)

    if rules.is_dir():
        result["details"]["rules_key_files"] = {
            "ADR": (rules / "ADR").is_dir(),
            "scripts": (rules / "scripts").is_dir(),
            ".repo-identity.yaml": (rules / ".repo-identity.yaml").is_file(),
            "REPO.yaml": (rules / "REPO.yaml").is_file(),
            ".rssignore": (rules / ".rssignore").is_file(),
        }
    if rs.is_dir():
        result["details"]["repo_standards_key_files"] = {
            "ADR": (rs / "ADR").is_dir(),
            "config": (rs / "config").is_dir(),
            "contracts": (rs / "contracts").is_dir(),
            "connectors": (rs / "connectors").is_dir(),
            "docs": (rs / "docs").is_dir(),
        }

    result["coherent"] = result["rules_exists"] and result["repo_standards_exists"]
    return result


if __name__ == "__main__":
    rules_path = sys.argv[1] if len(sys.argv) > 1 else "D:/DO/WEB/TOOLS/L0-CANON/RULES"
    repo_standards_path = sys.argv[2] if len(sys.argv) > 2 else "D:/DO/WEB/TOOLS/L4-TOOLS/REPO-STANDARDS"
    import json
    print(json.dumps(run(rules_path, repo_standards_path), indent=2, ensure_ascii=False))
