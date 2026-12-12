import sys
from pathlib import Path


def run(aqs: str, scope: str | None = None) -> list[dict]:
    try:
        import win32com.client
    except ImportError:
        print(
            "pywin32 non installé. "
            "Installez avec: pip install pywin32",
            file=sys.stderr,
        )
        return []

    try:
        searcher = win32com.client.Dispatch("Search.CollatorDSO")
    except Exception as exc:
        print(f"Impossible d'initialiser Windows Search: {exc}", file=sys.stderr)
        return []

    query = aqs
    if scope:
        query = f"{aqs} AND scope:'{scope}'"

    try:
        rs = searcher.ExecuteQuery(query)
    except Exception as exc:
        print(f"Échec de la requête Windows Search: {exc}", file=sys.stderr)
        return []

    results = []
    try:
        while not rs.EOF:
            item = {}
            for field in ("System.ItemName", "System.ItemPath", "System.Size", "System.ItemType"):
                try:
                    item[field] = rs.Fields.Item(field).Value
                except Exception:
                    item[field] = None
            results.append(item)
            rs.MoveNext()
    except Exception as exc:
        print(f"Échec de lecture des résultats: {exc}", file=sys.stderr)

    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: run.py <aqs> [scope]", file=sys.stderr)
        sys.exit(1)

    aqs = sys.argv[1]
    scope = sys.argv[2] if len(sys.argv) > 2 else None
    results = run(aqs, scope)
    for r in results:
        print(r)
