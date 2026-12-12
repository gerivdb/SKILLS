#!/usr/bin/env python3
"""
wal_sync.py — WAL 0x243 Sync Orchestrator
Synchronisation bidirectionnelle Extension ↔ KEEP-X Core ↔ Consommateurs.
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Dict, Any

# Configuration
KEEP_X_CORE_URL = "http://127.0.0.1:8822"
WAL_VERSION = "0x243"
MAX_RETRIES = 5
BASE_BACKOFF = 1.0  # seconds
MAX_BACKOFF = 30.0


@dataclass
class WalEntry:
    """Entrée WAL 0x243."""
    hash: str
    provider: str
    type: str
    text: str
    url: str
    timestamp_utc: str
    conversation_id: Optional[str] = None
    metadata: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        return {k: v for k, v in d.items() if v is not None}
    
    @classmethod
    def from_text(cls, text: str, provider: str, url: str, entry_type: str = "response",
                  conversation_id: Optional[str] = None) -> "WalEntry":
        """Crée une entrée depuis du texte brut."""
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return cls(
            hash=h,
            provider=provider,
            type=entry_type,
            text=text,
            url=url,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            conversation_id=conversation_id,
        )


class WalSyncOrchestrator:
    """Orchestrateur de synchronisation WAL 0x243."""
    
    def __init__(self, core_url: str = KEEP_X_CORE_URL):
        self.core_url = core_url.rstrip("/")
        self.session_stats = {"push": 0, "accepted": 0, "duplicates": 0, "errors": 0}
    
    def _request(self, method: str, path: str, data: Optional[Dict] = None,
                 retries: int = MAX_RETRIES) -> Dict[str, Any]:
        """Effectue une requête HTTP avec retry exponentiel."""
        url = f"{self.core_url}{path}"
        body = json.dumps(data).encode() if data else None
        headers = {"Content-Type": "application/json"} if body else {}
        
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        
        backoff = BASE_BACKOFF
        for attempt in range(retries):
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    resp_data = resp.read().decode()
                    return {
                        "status_code": resp.status,
                        "body": json.loads(resp_data) if resp_data else {},
                        "success": 200 <= resp.status < 300,
                    }
            except urllib.error.HTTPError as e:
                body = e.read().decode()
                if 400 <= e.code < 500:
                    return {"status_code": e.code, "body": body, "success": False, "error": body}
                # 5xx -> retry
            except urllib.error.URLError as e:
                # Connection error -> retry
                pass
            except Exception as e:
                return {"status_code": 0, "body": {}, "success": False, "error": str(e)}
            
            if attempt < retries - 1:
                time.sleep(min(backoff, MAX_BACKOFF))
                backoff *= 2
        
        return {"status_code": 0, "body": {}, "success": False, "error": "Max retries exceeded"}
    
    def health_check(self) -> Dict:
        """Vérifie la santé de KEEP-X Core."""
        return self._request("GET", "/health")
    
    def push_entry(self, entry: WalEntry) -> Dict:
        """Envoie une entrée WAL (idempotent)."""
        self.session_stats["push"] += 1
        result = self._request("POST", "/wal", entry.to_dict())
        
        if result["success"]:
            self.session_stats["accepted"] += 1
            # Check if duplicate (Core returns 202 for both new and duplicate)
            is_duplicate = result["body"].get("duplicate", False)
            if is_duplicate:
                self.session_stats["duplicates"] += 1
            return {
                "accepted": True,
                "duplicate": is_duplicate,
                "received_utc": result["body"].get("received_utc"),
                "hash": entry.hash,
            }
        else:
            self.session_stats["errors"] += 1
            return {
                "accepted": False,
                "error": result.get("error", f"HTTP {result['status_code']}"),
                "status_code": result["status_code"],
            }
    
    def push_batch(self, entries: List[WalEntry]) -> List[Dict]:
        """Envoie un batch d'entrées."""
        results = []
        for entry in entries:
            results.append(self.push_entry(entry))
        return results
    
    def query(self, provider: Optional[str] = None, entry_type: Optional[str] = None,
              limit: int = 100, since: Optional[str] = None,
              conversation_id: Optional[str] = None) -> List[Dict]:
        """Requête des entrées WAL (GET /wal avec filtres)."""
        params = []
        if provider: params.append(f"provider={provider}")
        if entry_type: params.append(f"type={entry_type}")
        if limit: params.append(f"limit={limit}")
        if since: params.append(f"since={since}")
        if conversation_id: params.append(f"conversation_id={conversation_id}")
        
        query = "?" + "&".join(params) if params else ""
        return self._request("GET", f"/wal{query}")
    
    def get_by_hash(self, hash_: str) -> Dict:
        """Récupère une entrée par son hash."""
        return self._request("GET", f"/wal/{hash_}")
    
    def export_notebooklm(self, provider: str = "keep") -> Dict:
        """Export format NotebookLM (futur endpoint)."""
        return self._request("GET", f"/export/notebooklm?provider={provider}")
    
    def stats(self) -> Dict:
        """Statistiques de session."""
        return self.session_stats.copy()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def cmd_health(args):
    orch = WalSyncOrchestrator(args.core_url)
    result = orch.health_check()
    if result["success"]:
        print(f"✅ HEALTHY: {result['body']}")
    else:
        print(f"❌ UNHEALTHY: {result.get('error', 'Unknown')}")
        sys.exit(1)


def cmd_push(args):
    orch = WalSyncOrchestrator(args.core_url)
    
    if args.text:
        entry = WalEntry.from_text(
            text=args.text,
            provider=args.provider,
            url=args.url,
            entry_type=args.type,
            conversation_id=args.conversation_id,
        )
    elif args.hash:
        # Test idempotence avec hash existant
        entry = WalEntry(
            hash=args.hash,
            provider=args.provider,
            type=args.type,
            text=args.text or "test",
            url=args.url,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )
    else:
        print("ERROR: --text or --hash required", file=sys.stderr)
        sys.exit(1)
    
    print(f"Pushing entry: hash={entry.hash[:16]}... provider={entry.provider}")
    result = orch.push_entry(entry)
    
    if result["accepted"]:
        print(f"✅ ACCEPTED: duplicate={result['duplicate']}, received={result['received_utc']}")
    else:
        print(f"❌ FAILED: {result['error']}")
        sys.exit(1)


def cmd_batch(args):
    orch = WalSyncOrchestrator(args.core_url)
    # Simulate batch from file
    print(f"Batch push from {args.file} — not implemented yet")


def cmd_query(args):
    orch = WalSyncOrchestrator(args.core_url)
    result = orch.query(
        provider=args.provider,
        entry_type=args.type,
        limit=args.limit,
        since=args.since,
        conversation_id=args.conversation_id,
    )
    
    if result["success"]:
        entries = result["body"]
        print(f"Found {len(entries)} entries")
        for e in entries[:10]:  # Show first 10
            print(f"  {e.get('hash', '')[:16]}... | {e.get('provider')} | {e.get('type')} | {e.get('text', '')[:60]}...")
    else:
        print(f"❌ QUERY FAILED: {result.get('error')}")
        sys.exit(1)


def cmd_test_idempotence(args):
    orch = WalSyncOrchestrator(args.core_url)
    
    entry = WalEntry(
        hash=args.hash,
        provider=args.provider,
        type=args.type,
        text="Idempotence test",
        url="https://test.example.com",
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
    )
    
    print(f"Test 1: First push...")
    r1 = orch.push_entry(entry)
    print(f"  accepted={r1['accepted']}, duplicate={r1.get('duplicate')}")
    
    print(f"Test 2: Second push (same hash)...")
    r2 = orch.push_entry(entry)
    print(f"  accepted={r2['accepted']}, duplicate={r2.get('duplicate')}")
    
    if r1['accepted'] and r2['accepted'] and r2.get('duplicate'):
        print("✅ IDEMPOTENCE CONFIRMED")
    else:
        print("❌ IDEMPOTENCE FAILED")
        sys.exit(1)


def cmd_stats(args):
    orch = WalSyncOrchestrator(args.core_url)
    print(json.dumps(orch.stats(), indent=2))


def main():
    parser = argparse.ArgumentParser(description="WAL 0x243 Sync Orchestrator")
    parser.add_argument("--core-url", default=KEEP_X_CORE_URL, help="KEEP-X Core URL")
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subparsers.add_parser("health", help="Health check KEEP-X Core")
    
    p_push = subparsers.add_parser("push", help="Push single WAL entry")
    p_push.add_argument("--provider", default="keep", choices=["keep", "gemini", "deepseek", "qwen"])
    p_push.add_argument("--type", default="response", choices=["prompt", "response", "system"])
    p_push.add_argument("--text", help="Text content (auto-hash)")
    p_push.add_argument("--hash", help="Pre-computed hash (for idempotence test)")
    p_push.add_argument("--url", default="https://example.com")
    p_push.add_argument("--conversation-id")
    
    p_batch = subparsers.add_parser("batch", help="Push batch from file")
    p_batch.add_argument("--file", required=True)
    
    p_query = subparsers.add_parser("query", help="Query WAL entries")
    p_query.add_argument("--provider", choices=["keep", "gemini", "deepseek", "qwen"])
    p_query.add_argument("--type", choices=["prompt", "response", "system"])
    p_query.add_argument("--limit", type=int, default=50)
    p_query.add_argument("--since")
    p_query.add_argument("--conversation-id")
    
    p_test = subparsers.add_parser("test-idempotence", help="Test idempotence with hash")
    p_test.add_argument("--hash", required=True)
    p_test.add_argument("--provider", default="keep")
    p_test.add_argument("--type", default="response")
    
    subparsers.add_parser("stats", help="Session statistics")
    
    args = parser.parse_args()
    
    if args.command == "health":
        cmd_health(args)
    elif args.command == "push":
        cmd_push(args)
    elif args.command == "batch":
        cmd_batch(args)
    elif args.command == "query":
        cmd_query(args)
    elif args.command == "test-idempotence":
        cmd_test_idempotence(args)
    elif args.command == "stats":
        cmd_stats(args)


if __name__ == "__main__":
    main()