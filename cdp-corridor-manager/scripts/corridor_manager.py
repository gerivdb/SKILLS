#!/usr/bin/env python3
"""
corridor_manager.py — CDP Corridor Lifecycle Manager
Centralise la gestion des corridors (fragments d'URL) pour l'isolation des onglets.
"""

import argparse
import json
import sys
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple, Dict

# Configuration
CDP_HOST = "127.0.0.1"
CDP_PORT = 9222
CORRIDOR_LOGIC = "bae6bd6aab4e9ecf"

# Corridors connus (fragment -> config)
CORRIDORS = {
    "gemini": {
        "fragment": "#clawx-dombridge-kilo1",
        "targets": ["gemini", "deepseek", "qwen"],
        "logic": CORRIDOR_LOGIC,
    },
    "deepseek": {
        "fragment": "#clawx-dombridge-kilo1",
        "targets": ["gemini", "deepseek", "qwen"],
        "logic": CORRIDOR_LOGIC,
    },
    "qwen": {
        "fragment": "#clawx-dombridge-kilo1",
        "targets": ["gemini", "deepseek", "qwen"],
        "logic": CORRIDOR_LOGIC,
    },
    "keep": {
        "fragment": "#clawx-keep-kilo1",
        "targets": ["keep"],
        "logic": CORRIDOR_LOGIC,
    },
    "sidekeep_solo": {
        "fragment": "#sidekeep-solo",
        "targets": ["keep"],
        "logic": CORRIDOR_LOGIC,
    },
}

INTERFACE_TO_CORRIDOR = {
    "gemini": "gemini",
    "deepseek": "deepseek",
    "qwen": "qwen",
    "keep": "keep",
}


@dataclass
class Corridor:
    key: str
    fragment: str
    targets: List[str]
    logic: str
    tab_url: Optional[str] = None
    tab_id: Optional[str] = None
    last_verified: Optional[str] = None


class CorridorManager:
    """Gestionnaire de corridors CDP."""
    
    def __init__(self, cdp_host: str = CDP_HOST, cdp_port: int = CDP_PORT, logic: str = CORRIDOR_LOGIC):
        self.cdp_host = cdp_host
        self.cdp_port = cdp_port
        self.logic = logic
        self.cdp_url = f"http://{cdp_host}:{cdp_port}"
    
    def _get_tabs(self) -> List[Dict]:
        """Récupère la liste des onglets CDP."""
        try:
            with urllib.request.urlopen(f"{self.cdp_url}/json/list", timeout=5) as resp:
                return json.loads(resp.read().decode())
        except Exception as e:
            print(f"ERROR: Cannot fetch CDP tabs: {e}", file=sys.stderr)
            return []
    
    def register(self, key: str, fragment: str, targets: List[str]) -> Corridor:
        """Enregistre un corridor."""
        corridor = Corridor(
            key=key,
            fragment=fragment,
            targets=targets,
            logic=self.logic,
        )
        return corridor
    
    def get_corridor_for_interface(self, interface: str) -> Optional[Corridor]:
        """Retourne le corridor pour une interface donnée."""
        key = INTERFACE_TO_CORRIDOR.get(interface.lower())
        if not key or key not in CORRIDORS:
            return None
        cfg = CORRIDORS[key]
        return Corridor(
            key=key,
            fragment=cfg["fragment"],
            targets=cfg["targets"],
            logic=cfg["logic"],
        )
    
    def get_corridor_by_fragment(self, fragment: str) -> Optional[Corridor]:
        """Retourne le corridor pour un fragment donné."""
        for key, cfg in CORRIDORS.items():
            if cfg["fragment"] == fragment:
                return Corridor(
                    key=key,
                    fragment=cfg["fragment"],
                    targets=cfg["targets"],
                    logic=cfg["logic"],
                )
        return None
    
    def verify_tab_url_fragment(self, target_fragment: str) -> Tuple[bool, Optional[Dict]]:
        """
        Garde-fou corridor : vérifie qu'un onglet avec le fragment d'URL cible existe.
        Retourne (ok, tab_info).
        STOP si non conforme — aucun appel CDP ne doit être fait sans ce check.
        """
        tabs = self._get_tabs()
        for t in tabs:
            url = t.get("url", "")
            if target_fragment in url:
                return True, t
        return False, None
    
    def verify_corridor(self, key_or_fragment: str) -> Tuple[bool, Optional[Dict], Optional[Corridor]]:
        """Vérifie un corridor par clé ou fragment."""
        # Try as key first
        corridor = self.get_corridor_for_interface(key_or_fragment)
        if not corridor:
            corridor = self.get_corridor_by_fragment(key_or_fragment)
        
        if not corridor:
            return False, None, None
        
        ok, tab = self.verify_tab_url_fragment(corridor.fragment)
        if ok:
            corridor.tab_url = tab.get("url")
            corridor.tab_id = tab.get("id")
            corridor.last_verified = datetime.now(timezone.utc).isoformat()
        return ok, tab, corridor
    
    def list_corridors(self) -> List[Corridor]:
        """Liste tous les corridors avec statut de vérification."""
        results = []
        tabs = self._get_tabs()
        tab_urls = {t.get("id"): t.get("url", "") for t in tabs}
        
        for key, cfg in CORRIDORS.items():
            corridor = Corridor(
                key=key,
                fragment=cfg["fragment"],
                targets=cfg["targets"],
                logic=cfg["logic"],
            )
            # Check if any tab matches
            for tab_id, url in tab_urls.items():
                if corridor.fragment in url:
                    corridor.tab_url = url
                    corridor.tab_id = tab_id
                    corridor.last_verified = datetime.now(timezone.utc).isoformat()
                    break
            results.append(corridor)
        return results
    
    def navigate_to_corridor(self, interface: str, url: str) -> bool:
        """Navigue un onglet vers l'URL avec le fragment du corridor."""
        corridor = self.get_corridor_for_interface(interface)
        if not corridor:
            print(f"ERROR: No corridor for interface: {interface}", file=sys.stderr)
            return False
        
        # Find existing tab for this corridor
        tabs = self._get_tabs()
        target_tab = None
        for t in tabs:
            if corridor.fragment in t.get("url", ""):
                target_tab = t
                break
        
        if not target_tab:
            print(f"ERROR: No tab found for corridor {corridor.fragment}", file=sys.stderr)
            return False
        
        # Navigate via CDP
        ws_url = target_tab.get("webSocketDebuggerUrl")
        if not ws_url:
            print("ERROR: No webSocketDebuggerUrl", file=sys.stderr)
            return False
        
        try:
            import websocket
            ws = websocket.create_connection(ws_url)
            ws.send(json.dumps({
                "id": 1,
                "method": "Page.navigate",
                "params": {"url": f"{url}{corridor.fragment}"}
            }))
            resp = ws.recv()
            ws.close()
            result = json.loads(resp)
            if "error" in result:
                print(f"ERROR: Navigation failed: {result['error']}", file=sys.stderr)
                return False
            print(f"Navigated to {url}{corridor.fragment}")
            return True
        except Exception as e:
            print(f"ERROR: Navigation failed: {e}", file=sys.stderr)
            return False
    
    def cleanup_orphaned(self) -> int:
        """Supprime les corridors sans onglet associé (info only)."""
        corridors = self.list_corridors()
        orphaned = [c for c in corridors if not c.tab_url]
        for c in orphaned:
            print(f"ORPHANED: {c.key} ({c.fragment}) — no tab found")
        return len(orphaned)


def cmd_list(args):
    mgr = CorridorManager()
    corridors = mgr.list_corridors()
    print(f"{'KEY':<20} {'FRAGMENT':<30} {'TARGETS':<25} {'TAB':<10} {'VERIFIED'}")
    print("-" * 100)
    for c in corridors:
        tab_status = "✓" if c.tab_url else "✗"
        verified = c.last_verified[:19] if c.last_verified else "never"
        print(f"{c.key:<20} {c.fragment:<30} {','.join(c.targets):<25} {tab_status:<10} {verified}")


def cmd_verify(args):
    mgr = CorridorManager()
    ok, tab, corridor = mgr.verify_corridor(args.fragment)
    if ok:
        print(f"✅ VERIFIED: {corridor.key} ({corridor.fragment})")
        print(f"   Tab URL: {tab.get('url')}")
        print(f"   Tab ID: {tab.get('id')}")
    else:
        print(f"❌ NOT FOUND: {args.fragment}")
        sys.exit(1)


def cmd_navigate(args):
    mgr = CorridorManager()
    ok = mgr.navigate_to_corridor(args.target, args.url)
    if not ok:
        sys.exit(1)


def cmd_create(args):
    mgr = CorridorManager()
    corridor = mgr.register(args.target, f"#{args.fragment}", [args.target])
    print(f"Created corridor: {corridor.key} -> {corridor.fragment}")
    print(f"Targets: {corridor.targets}")


def cmd_cleanup(args):
    mgr = CorridorManager()
    count = mgr.cleanup_orphaned()
    print(f"Orphaned corridors: {count}")


def main():
    parser = argparse.ArgumentParser(description="CDP Corridor Manager")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subparsers.add_parser("list", help="List all corridors")
    
    p_verify = subparsers.add_parser("verify", help="Verify corridor exists")
    p_verify.add_argument("--fragment", required=True, help="Corridor fragment (e.g., #clawx-keep-kilo1)")
    
    p_nav = subparsers.add_parser("navigate", help="Navigate tab to corridor")
    p_nav.add_argument("--target", required=True, choices=["gemini", "deepseek", "qwen", "keep"])
    p_nav.add_argument("--url", required=True, help="Base URL (e.g., https://keep.google.com/)")
    
    p_create = subparsers.add_parser("create", help="Create/register corridor")
    p_create.add_argument("--target", required=True)
    p_create.add_argument("--fragment", required=True, help="Fragment without # (e.g., clawx-keep-kilo1)")
    
    subparsers.add_parser("cleanup", help="List orphaned corridors")
    
    args = parser.parse_args()
    
    if args.command == "list":
        cmd_list(args)
    elif args.command == "verify":
        cmd_verify(args)
    elif args.command == "navigate":
        cmd_navigate(args)
    elif args.command == "create":
        cmd_create(args)
    elif args.command == "cleanup":
        cmd_cleanup(args)


if __name__ == "__main__":
    main()