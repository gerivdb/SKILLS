#!/usr/bin/env python3
"""
wazza_client.py — Client WAZAA pour publication/souscription d'événements.
Implémente le schéma défini dans GOVERNANCE-HUB/WAZAA/schemas/wazaa-event-schema.md.

Fonctionnalités :
- publish(event_type, payload, shard_id, source, target) : publie un événement
- subscribe(event_type, callback) : souscrit aux événements d'un type
- sign_event(event) : signe un événement critique avec intent_hash + timestamp_utc
- load_queue() / save_queue() : gestion de la file d'attente durable
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SCHEMA_VERSION = "1.0"
DEFAULT_STORAGE_DIR = Path(__file__).resolve().parent / "data" / "wazaa"
EVENT_TYPES = {
    "cline.dev.start",
    "cline.blocked",
    "cline.gateway.switch",
    "kiva.ci.request",
    "kiva.ci.result",
    "code.review.request",
    "code.review.result",
    "merge.request",
    "merge.validated",
    "kilo.session.close",
    "gap.scan.result",
}
CRITICAL_EVENTS = {
    "merge.validated",
    "kilo.session.close",
    "code.review.result",
    "kiva.ci.result",
}


class WazzaClient:
    """Client de publication/souscription sur le bus WAZAA."""

    def __init__(self, storage_dir: Optional[Path] = None, source: str = "cline"):
        self.storage_dir = Path(storage_dir) if storage_dir else DEFAULT_STORAGE_DIR
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.queue_path = self.storage_dir / "event_queue.json"
        self.source = source
        self._queue: List[Dict[str, Any]] = []
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self._load_queue()

    def _load_queue(self) -> None:
        if self.queue_path.exists():
            try:
                data = json.loads(self.queue_path.read_text(encoding="utf-8"))
                self._queue = data.get("events", [])
            except Exception:
                self._queue = []

    def _save_queue(self) -> None:
        payload = {
            "updated_at": datetime.now(timezone.utc).isoformat() + "Z",
            "count": len(self._queue),
            "events": self._queue,
        }
        self.queue_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _utc_now(self) -> str:
        return datetime.now(timezone.utc).isoformat() + "Z"

    def _compute_hash(self, event: Dict[str, Any]) -> str:
        """Calcule un hash SHA-256 de l'événement pour traçabilité."""
        event_copy = {k: v for k, v in event.items() if k != "signature"}
        canonical = json.dumps(event_copy, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def _sign_event(self, event: Dict[str, Any]) -> str:
        """Signe un événement critique avec intent_hash + timestamp_utc."""
        signing_input = f"{event.get('intent_hash', '')}|{event.get('timestamp_utc', '')}"
        return hashlib.sha256(signing_input.encode("utf-8")).hexdigest()

    def publish(
        self,
        event_type: str,
        payload: Dict[str, Any],
        shard_id: str,
        target: str = "wazaa-bus",
        critical: bool = False,
    ) -> Dict[str, Any]:
        """Publie un événement WAZAA sur le bus.

        Args:
            event_type: Type d'événement (ex: cline.dev.start, kiva.ci.request)
            payload: Corps de l'événement
            shard_id: Identifiant du shard cible
            target: Cible prévue
            critical: Si True, l'événement est signé et durable

        Returns:
            L'événement publié (avec signature si critique)
        """
        if event_type not in EVENT_TYPES:
            raise ValueError(f"Type d'événement inconnu : {event_type}")

        intent_hash = f"0x{event_type.replace('.', '_').upper()}_{datetime.now(timezone.utc).strftime('%Y%m%d')}"

        event = {
            "intent_hash": intent_hash,
            "timestamp_utc": self._utc_now(),
            "source": self.source,
            "target": target,
            "event_type": event_type,
            "version": SCHEMA_VERSION,
            "shard_id": shard_id,
            "payload": payload,
        }

        if critical or event_type in CRITICAL_EVENTS:
            event["signature"] = self._sign_event(event)

        self._queue.append(event)
        self._save_queue()

        # Notifier les abonnés locaux
        for callback in self._subscribers.get(event_type, []):
            try:
                callback(event)
            except Exception:
                pass

        return event

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Souscrit aux événements d'un type donné."""
        if event_type not in EVENT_TYPES:
            raise ValueError(f"Type d'événement inconnu : {event_type}")
        self._subscribers.setdefault(event_type, []).append(callback)

    def get_queue(self) -> List[Dict[str, Any]]:
        """Retourne la file d'attente des événements non consommés."""
        return list(self._queue)

    def ack_event(self, intent_hash: str) -> bool:
        """Accuse réception d'un événement et le retire de la file."""
        for i, event in enumerate(self._queue):
            if event.get("intent_hash") == intent_hash:
                self._queue.pop(i)
                self._save_queue()
                return True
        return False

    def verify_signature(self, event: Dict[str, Any]) -> bool:
        """Vérifie la signature d'un événement critique."""
        if "signature" not in event:
            return False
        expected = self._sign_event(event)
        return event["signature"] == expected


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="WAZAA Client — publication/souscription d'événements")
    sub = parser.add_subparsers(dest="command", required=True)

    pub = sub.add_parser("publish", help="Publier un événement")
    pub.add_argument("event_type", help="Type d'événement")
    pub.add_argument("shard_id", help="Identifiant du shard")
    pub.add_argument("--payload", default="{}", help="Payload JSON")
    pub.add_argument("--target", default="wazaa-bus", help="Cible")
    pub.add_argument("--critical", action="store_true", help="Événement critique")

    sub.add_parser("queue", help="Afficher la file d'attente")

    args = parser.parse_args()

    client = WazzaClient()

    if args.command == "publish":
        try:
            payload = json.loads(args.payload)
        except json.JSONDecodeError:
            print("Erreur : --payload doit être un JSON valide")
            return 1
        event = client.publish(args.event_type, payload, args.shard_id, args.target, args.critical)
        print(json.dumps(event, ensure_ascii=False, indent=2))
        return 0

    if args.command == "queue":
        events = client.get_queue()
        print(json.dumps({"count": len(events), "events": events}, ensure_ascii=False, indent=2))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
