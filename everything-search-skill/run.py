import subprocess
import sys
from pathlib import Path

EXECUTABLE_PATHS = [
    r"C:\Program Files\Everything\Everything.exe",
    r"C:\Program Files (x86)\Everything\Everything.exe",
]


def find_executable():
    for path in EXECUTABLE_PATHS:
        if Path(path).is_file():
            return path
    return None


def run(query: str, path: str | None = None) -> list[str]:
    exe = find_executable()
    if exe is None:
        print(
            "Everything.exe introuvable sur ENV2. "
            "Installez voidtools Everything puis relancez.",
            file=sys.stderr,
        )
        return []

    cmd = [exe, "-s", query]
    if path:
        cmd.append("-path")
        cmd.append(path)

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=10
        )
    except subprocess.TimeoutExpired:
        print("Everything.exe timeout", file=sys.stderr)
        return []

    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        return []

    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    return lines


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: run.py <query> [path]", file=sys.stderr)
        sys.exit(1)

    query = sys.argv[1]
    path = sys.argv[2] if len(sys.argv) > 2 else None
    results = run(query, path)
    for r in results:
        print(r)
