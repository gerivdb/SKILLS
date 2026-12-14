#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère stratum-index.json à partir du rapport de scan d'identité des dépôts.
Index de référence unique prouvant la conformité stratum/version à l'échelle de l'écosystème.
"""
import json
import os
from datetime import datetime, timezone

SCAN_JSON = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\rapports\scan-identite-depots.json"
OUT_INDEX = r"D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json"


def main():
    with open(SCAN_JSON, "r", encoding="utf-8") as f:
        scan = json.load(f)

    index = []
    for e in scan.get("index", []):
        index.append({
            "name": e.get("name"),
            "repo": e.get("repo"),
            "local_path": e.get("local_path"),
            "strate": e.get("strate"),
            "stratum": e.get("stratum"),
            "version": e.get("version"),
            "status": e.get("status"),
            "entity_type": e.get("entity_type"),
            "source_file": e.get("source_file"),
            "fichier_identite": e.get("fichier_identite"),
            "conforme": e.get("conforme"),
            "raison": e.get("raison"),
        })

    index.sort(key=lambda x: (x.get("strate") or "", x.get("name") or ""))

    total = scan.get("total_depots", 0)
    conformes = sum(1 for x in index if x["conforme"])
    non_conformes = sum(1 for x in index if not x["conforme"])

    rapport = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "known_repositories.yaml + sous-manifests sot/ (via scan-identite-depots)",
        "total_depots": total,
        "conformes": conformes,
        "non_conformes": non_conformes,
        "index": index,
    }

    os.makedirs(os.path.dirname(OUT_INDEX), exist_ok=True)
    with open(OUT_INDEX, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)

    # Validation JSON
    with open(OUT_INDEX, "r", encoding="utf-8") as f:
        json.load(f)

    print(f"[STRATUM-INDEX] total={total} conformes={conformes} non_conformes={non_conformes}")
    print(f"[STRATUM-INDEX] fichier écrit : {OUT_INDEX}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
