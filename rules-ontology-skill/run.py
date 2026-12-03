import sys
from pathlib import Path


def run(rules_path: str, ontology_path: str) -> dict:
    result = {
        "skill": "rules-ontology-skill",
        "rules_path": rules_path,
        "ontology_path": ontology_path,
        "rules_exists": Path(rules_path).is_dir(),
        "ontology_exists": Path(ontology_path).is_dir(),
        "coherent": False,
        "details": {},
    }

    rules = Path(rules_path)
    ont = Path(ontology_path)

    if rules.is_dir():
        result["details"]["rules_key_files"] = {
            "ADR": (rules / "ADR").is_dir(),
            "scripts": (rules / "scripts").is_dir(),
            ".repo-identity.yaml": (rules / ".repo-identity.yaml").is_file(),
            "REPO.yaml": (rules / "REPO.yaml").is_file(),
            ".rssignore": (rules / ".rssignore").is_file(),
        }
    if ont.is_dir():
        result["details"]["ontology_key_files"] = {
            "adr": (ont / "adr").is_dir(),
            "atoms": (ont / "atoms").is_dir(),
            "bridges": (ont / "bridges").is_dir(),
            "bus": (ont / "bus").is_dir(),
            "concepts": (ont / "concepts").is_dir(),
            "config": (ont / "config").is_dir(),
            "core": (ont / "core").is_dir(),
        }

    result["coherent"] = result["rules_exists"] and result["ontology_exists"]
    return result


if __name__ == "__main__":
    rules_path = sys.argv[1] if len(sys.argv) > 1 else "D:/DO/WEB/TOOLS/L0-CANON/RULES"
    ontology_path = sys.argv[2] if len(sys.argv) > 2 else "D:/DO/WEB/TOOLS/L0-CANON/ONTOLOGY"
    import json
    print(json.dumps(run(rules_path, ontology_path), indent=2, ensure_ascii=False))
