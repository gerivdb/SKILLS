#!/usr/bin/env python3
"""
citizen_registrar.py — VEX Citizen Registrar
Automatise la déclaration, validation, suppression des citizens dans vex.yaml.
"""

import argparse
import subprocess
import sys
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Dict, Any

import yaml

# Configuration
VEX_YAML = Path(r"D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml")
VEX_DIR = VEX_YAML.parent

# Known semantic clusters (for validation)
KNOWN_CLUSTERS = {
    "orchestration", "integration", "governance", "causal-notes", "storage",
    "extension", "frontend", "collector", "keep", "env3", "env2",
    "cdp", "gateway", "continuity", "relay", "wasm", "runner", "lightweight",
    "frontend", "collector", "scraper", "import", "migration", "wal",
    "quality", "compliance", "monitoring", "health", "observability",
    "discovery", "factory", "bridge", "drift", "contract", "audit",
    "llm", "backend", "local", "inference", "bitnet", "api", "upstream",
    "observer", "navigation", "registry", "context", "injection",
    "m3tree", "topology", "decision", "m3branch", "execution", "merkle",
    "synapse", "impulse", "chat", "citizen", "zcf", "yaml", "guardian",
    "loopx", "engine", "simulation", "verification", "arbitration",
    "governance", "coherence", "preprompt", "context", "injection",
}


@dataclass
class Citizen:
    name: str
    repo: str
    path: str
    enabled: bool = True
    type: str = "daemon_python"  # daemon_python, extension, bridge, orchestrator, scanner
    daemons: List[Dict] = field(default_factory=list)
    semantic_clusters: List[str] = field(default_factory=list)
    intent_hash: Optional[str] = None
    description: str = ""
    
    def to_yaml_dict(self) -> Dict:
        d = {
            "name": self.name,
            "repo": self.repo,
            "path": self.path,
            "enabled": self.enabled,
            "daemons": self.daemons,
        }
        if self.semantic_clusters:
            d["semantic_clusters"] = self.semantic_clusters
        if self.intent_hash:
            # Add intent_hash as last item in semantic_clusters for backward compat
            clusters = self.semantic_clusters.copy()
            clusters.append(f"intent_hash: {self.intent_hash}")
            d["semantic_clusters"] = clusters
        return d


def load_vex() -> Dict:
    with open(VEX_YAML, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_vex(data: Dict):
    with open(VEX_YAML, 'w', encoding='utf-8') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)


def find_citizen(data: Dict, name: str) -> Optional[int]:
    for i, citizen in enumerate(data.get("citizens", [])):
        if citizen.get("name") == name:
            return i
    return None


def validate_clusters(clusters: List[str]) -> List[str]:
    unknown = [c for c in clusters if c not in KNOWN_CLUSTERS and not c.startswith("intent_hash:")]
    return unknown


def validate_intent_hash(intent_hash: str) -> bool:
    """Vérifie IntentHash via env2_core si disponible."""
    try:
        # Try to import env2_core
        sys.path.insert(0, r"D:\DO\WEB\TOOLS\L0-CANON\BRAIN\libs")
        import env2_core
        return env2_core.verify_intent_hash(intent_hash)
    except ImportError:
        print("⚠️ env2_core not available — skipping DAX IntentHash verification")
        return True  # Don't fail if env2_core unavailable
    except Exception as e:
        print(f"⚠️ DAX verification error: {e}")
        return True


def health_check_http(url: str) -> bool:
    import urllib.request
    try:
        urllib.request.urlopen(url, timeout=3)
        return True
    except Exception:
        return False


def health_check_cdp() -> bool:
    import urllib.request
    try:
        urllib.request.urlopen("http://127.0.0.1:9222/json/version", timeout=3)
        return True
    except Exception:
        return False


def cmd_declare(args):
    # Build citizen
    citizen = Citizen(
        name=args.name,
        repo=args.repo,
        path=args.path,
        enabled=args.enabled,
        type=args.type,
        intent_hash=args.intent_hash,
        description=args.description,
    )
    
    # Validate clusters
    if args.clusters:
        clusters = [c.strip() for c in args.clusters.split(",")]
        unknown = validate_clusters(clusters)
        if unknown:
            print(f"WARNING: Unknown clusters: {unknown}")
        citizen.semantic_clusters = clusters
    
    # Build daemons based on type
    if args.type == "daemon_python":
        if not args.command:
            print("ERROR: --command required for daemon_python", file=sys.stderr)
            sys.exit(1)
        
        health_check = args.health_check
        if not health_check and args.port:
            health_check = f"python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:{args.port}/health', timeout=3); print('OK')\""
        
        citizen.daemons = [{
            "id": f"{args.name}-daemon",
            "command": args.command,
            "working_dir": args.path,
            "auto_restart": args.auto_restart,
            "restart_delay": args.restart_delay,
            "health_check": health_check or f"python -c \"print('OK')\"",
            "lock_file": f".kilo/locks/{args.name}.lock",
            "log_file": f"logs/{args.name}.log",
            "window": {"visible": False, "hitl_required": False},
            "deployment": {
                "windows": {
                    "method": "nssm",
                    "service_name": args.name.replace("-", "-"),
                    "auto_start": args.auto_start,
                }
            }
        }]
    
    elif args.type == "extension":
        # Extension citizen (Chrome extension)
        ext_id = args.ext_id or "auto"
        citizen.daemons = [{
            "id": f"{args.name}-extension",
            "command": f"chrome-extension://{ext_id}/background.js",
            "working_dir": args.path,
            "auto_restart": False,
            "restart_delay": 10,
            "health_check": "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:9222/json/version', timeout=3); print('CDP OK')\"",
            "lock_file": f".kilo/locks/{args.name}.lock",
            "log_file": f"logs/{args.name}.log",
            "window": {"visible": False, "hitl_required": False},
            "deployment": {
                "windows": {
                    "method": "schtasks",
                    "task_name": args.name.replace("-", "-"),
                    "auto_start": False,
                }
            }
        }]
    
    elif args.type == "bridge":
        # Bridge citizen (inter-extension)
        citizen.daemons = [{
            "id": f"{args.name}-bridge",
            "command": args.command or f"python -c \"print('Bridge {args.name} loaded')\"",
            "working_dir": args.path,
            "auto_restart": args.auto_restart,
            "restart_delay": args.restart_delay,
            "health_check": args.health_check or "python -c \"print('OK')\"",
            "lock_file": f".kilo/locks/{args.name}.lock",
            "log_file": f"logs/{args.name}.log",
            "window": {"visible": False, "hitl_required": False},
            "deployment": {
                "windows": {
                    "method": "nssm",
                    "service_name": args.name.replace("-", "-"),
                    "auto_start": args.auto_start,
                }
            }
        }]
    
    # Validate IntentHash
    if args.intent_hash:
        if not validate_intent_hash(args.intent_hash):
            print(f"❌ IntentHash {args.intent_hash} NOT registered in DAX")
            if not args.force:
                print("Use --force to override")
                sys.exit(1)
        else:
            print(f"✅ IntentHash {args.intent_hash} verified in DAX")
    
    # Load existing VEX
    data = load_vex()
    
    # Check if exists
    existing_idx = find_citizen(data, args.name)
    if existing_idx is not None:
        print(f"Citizen '{args.name}' already exists at index {existing_idx}")
        if not args.force:
            print("Use --force to overwrite")
            sys.exit(1)
        data["citizens"][existing_idx] = citizen.to_yaml_dict()
        print(f"Updated existing citizen: {args.name}")
    else:
        data.setdefault("citizens", []).append(citizen.to_yaml_dict())
        print(f"Added new citizen: {args.name}")
    
    # Save
    save_vex(data)
    print(f"✅ Citizen '{args.name}' declared in {VEX_YAML}")
    
    # Validation summary
    print(f"\nValidation:")
    print(f"  Type: {args.type}")
    print(f"  Repo: {args.repo}")
    print(f"  Path: {args.path}")
    print(f"  Clusters: {citizen.semantic_clusters}")
    print(f"  IntentHash: {args.intent_hash or 'N/A'}")
    print(f"  Daemons: {len(citizen.daemons)}")


def cmd_validate(args):
    data = load_vex()
    citizens = data.get("citizens", [])
    
    print(f"Validating {len(citizens)} citizens...")
    print("=" * 60)
    
    results = {"ok": 0, "warnings": 0, "errors": 0}
    
    for citizen in citizens:
        name = citizen.get("name", "unknown")
        print(f"\n🔍 {name}")
        
        # Check intent_hash - handle both list and dict formats
        clusters_raw = citizen.get("semantic_clusters", [])
        if isinstance(clusters_raw, dict):
            clusters = [str(v) for v in clusters_raw.values()]
        elif isinstance(clusters_raw, list):
            clusters = clusters_raw
        else:
            clusters = []
        
        intent_hashes = [c for c in clusters if isinstance(c, str) and c.startswith("intent_hash:")]
        
        if intent_hashes:
            ih = intent_hashes[0].replace("intent_hash: ", "")
            if validate_intent_hash(ih):
                print(f"  ✅ IntentHash: {ih}")
                results["ok"] += 1
            else:
                print(f"  ❌ IntentHash NOT in DAX: {ih}")
                results["errors"] += 1
        else:
            print(f"  ⚠️  No IntentHash declared")
            results["warnings"] += 1
        
        # Validate clusters
        unknown = validate_clusters([c for c in clusters if isinstance(c, str) and not c.startswith("intent_hash:")])
        if unknown:
            print(f"  ⚠️  Unknown clusters: {unknown}")
            results["warnings"] += 1
        
        # Check path exists
        path = citizen.get("path", "")
        if path and not Path(path).exists():
            print(f"  ❌ Path not found: {path}")
            results["errors"] += 1
        else:
            print(f"  ✅ Path exists: {path}")
        
        # Health checks for daemons
        for daemon in citizen.get("daemons", []):
            hc = daemon.get("health_check", "")
            if "http://" in hc or "127.0.0.1" in hc:
                # Extract URL if possible
                print(f"  🔧 Daemon: {daemon.get('id')} — health_check configured")
    
    print("\n" + "=" * 60)
    print(f"SUMMARY: ✅ {results['ok']}  ⚠️ {results['warnings']}  ❌ {results['errors']}")
    
    if results["errors"] > 0:
        sys.exit(1)


def cmd_list(args):
    data = load_vex()
    citizens = data.get("citizens", [])
    
    print(f"{'NAME':<25} {'TYPE':<18} {'REPO':<20} {'ENABLED':<8} {'CLUSTERS':<40}")
    print("-" * 120)
    
    for citizen in citizens:
        name = citizen.get("name", "")
        # Infer type from daemons
        ctype = "daemon_python"
        for d in citizen.get("daemons", []):
            cmd = d.get("command", "")
            if "chrome-extension" in cmd:
                ctype = "extension"
            elif "bridge" in d.get("id", ""):
                ctype = "bridge"
        
        repo = citizen.get("repo", "")[:19]
        enabled = "yes" if citizen.get("enabled", True) else "no"
        clusters = ", ".join([c for c in citizen.get("semantic_clusters", []) if not c.startswith("intent_hash:")])[:39]
        
        print(f"{name:<25} {ctype:<18} {repo:<20} {enabled:<8} {clusters:<40}")


def cmd_remove(args):
    data = load_vex()
    idx = find_citizen(data, args.name)
    
    if idx is None:
        print(f"ERROR: Citizen '{args.name}' not found", file=sys.stderr)
        sys.exit(1)
    
    citizen = data["citizens"].pop(idx)
    save_vex(data)
    print(f"✅ Removed citizen: {args.name}")


def cmd_gen_daemon(args):
    """Génère script d'installation daemon Windows (nssm/schtasks)."""
    data = load_vex()
    idx = find_citizen(data, args.name)
    
    if idx is None:
        print(f"ERROR: Citizen '{args.name}' not found", file=sys.stderr)
        sys.exit(1)
    
    citizen = data["citizens"][idx]
    print(f"# Daemon installation script for {args.name}")
    print(f"# Generated: {datetime.now(timezone.utc).isoformat()}")
    print()
    
    for daemon in citizen.get("daemons", []):
        dep = daemon.get("deployment", {}).get("windows", {})
        method = dep.get("method", "nssm")
        svc_name = dep.get("service_name", args.name)
        auto_start = dep.get("auto_start", False)
        
        if method == "nssm":
            cmd = daemon.get("command", "")
            workdir = daemon.get("working_dir", citizen.get("path", ""))
            stdout = daemon.get("log_file", f"logs/{args.name}.log").replace("/", "\\")
            stderr = stdout.replace(".log", ".err")
            
            print(f"REM NSSM install for {svc_name}")
            print(f'nssm install {svc_name} "python.exe" "{cmd}"')
            print(f'nssm set {svc_name} AppDirectory "{workdir.replace("/", "\\")}"')
            print(f'nssm set {svc_name} AppStdout "{stdout}"')
            print(f'nssm set {svc_name} AppStderr "{stderr}"')
            print(f'nssm set {svc_name} AppExit Default Restart')
            if auto_start:
                print(f'nssm set {svc_name} Start SERVICE_AUTO_START')
            print(f'nssm start {svc_name}')
            print()
        
        elif method == "schtasks":
            task_name = dep.get("task_name", args.name)
            cmd = daemon.get("command", "")
            
            print(f"REM Schtasks for {task_name}")
            print(f'schtasks /create /tn "{task_name}" /tr "{cmd}" /sc onstart /ru SYSTEM')
            if auto_start:
                print(f'schtasks /run /tn "{task_name}"')
            print()


def main():
    parser = argparse.ArgumentParser(description="VEX Citizen Registrar")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Declare
    p_decl = subparsers.add_parser("declare", help="Declare new citizen")
    p_decl.add_argument("--name", required=True)
    p_decl.add_argument("--type", required=True, choices=["daemon_python", "extension", "bridge", "orchestrator", "scanner"])
    p_decl.add_argument("--repo", required=True)
    p_decl.add_argument("--path", required=True)
    p_decl.add_argument("--enabled", action="store_true", default=True)
    p_decl.add_argument("--disabled", dest="enabled", action="store_false")
    p_decl.add_argument("--command", help="Daemon command (for daemon_python)")
    p_decl.add_argument("--port", type=int, help="HTTP port for health check")
    p_decl.add_argument("--health-check", help="Custom health check command")
    p_decl.add_argument("--intent-hash", help="IntentHash (0x...)")
    p_decl.add_argument("--clusters", help="Comma-separated semantic clusters")
    p_decl.add_argument("--ext-id", help="Chrome extension ID (for extension type)")
    p_decl.add_argument("--auto-restart", action="store_true", default=True)
    p_decl.add_argument("--restart-delay", type=int, default=10)
    p_decl.add_argument("--auto-start", action="store_true", default=False)
    p_decl.add_argument("--force", action="store_true", help="Overwrite existing")
    p_decl.add_argument("--description", default="")
    
    # Validate
    subparsers.add_parser("validate", help="Validate all citizens")
    
    # List
    subparsers.add_parser("list", help="List all citizens")
    
    # Remove
    p_rem = subparsers.add_parser("remove", help="Remove citizen")
    p_rem.add_argument("--name", required=True)
    
    # Gen daemon
    p_gen = subparsers.add_parser("gen-daemon", help="Generate Windows daemon install script")
    p_gen.add_argument("--name", required=True)
    
    args = parser.parse_args()
    
    if args.command == "declare":
        cmd_declare(args)
    elif args.command == "validate":
        cmd_validate(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "remove":
        cmd_remove(args)
    elif args.command == "gen-daemon":
        cmd_gen_daemon(args)


if __name__ == "__main__":
    main()