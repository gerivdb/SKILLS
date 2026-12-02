#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
waaza_shard_bus_gateway.py — Skill waaza-shard-bus-gateway
Passerelle WAZAA unifiee pour le Shard Manager Supérieur.
Souscrit aux topics {strate}/SKILLS/shard.{playground} (evenements des 4 adaptateurs)
et publie kilo.session.open / kilo.session.close / kilo.context.transfer sur le bus WAZAA.
Conforme au format de topic WAZAA : {strate}/{repo}/{event}.
Intègre la barriere d'ordre causal_epoch et le routage vers le noeud unifie (KG-L, KG-CAUSAL, DAX).
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

# Chemins absolus (Explicit Path Compliance) - identique a wazaa_env3_publisher.py
WAZAA_BUS_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src\bus"
if WAZAA_BUS_PATH not in sys.path:
    sys.path.insert(0, WAZAA_BUS_PATH)

from wazaabus import WazaaBusCore, WazaaMessage, MessageType  # noqa: E402

STRATE = "L4-TOOLS"
REPO = "SKILLS"
SEAL = "WAL-0x243"


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def topic(event: str) -> str:
    return f"{STRATE}/{REPO}/{event}"


class CausalEpochBarrier:
    """
    Barriere d'ordre causal_epoch pour le gateway WAZAA.
    Garantit la sequentialite des interventions do() par epoche causale.
    """

    def __init__(self):
        self.expected_epoch: int = 1
        self.acquired_epochs: set[int] = set()
        self.pending_queue: list[dict] = []

    def check_and_acquire(self, causal_epoch: int) -> tuple[bool, str | None]:
        if causal_epoch in self.acquired_epochs:
            return False, f"Epoque {causal_epoch} deja acquiree (doublon)"
        if causal_epoch < self.expected_epoch:
            return False, f"Epoque {causal_epoch} inferieure a l'epoque attendue {self.expected_epoch}"
        if causal_epoch > self.expected_epoch:
            return False, f"Epoque {causal_epoch} future, attente de l'epoque {self.expected_epoch}"
        self.acquired_epochs.add(causal_epoch)
        self.expected_epoch = causal_epoch + 1
        return True, None

    def enqueue_pending(self, payload: dict, causal_epoch: int) -> None:
        self.pending_queue.append({
            "payload": payload,
            "causal_epoch": causal_epoch,
            "enqueued_at": _utc_now(),
        })

    def try_release_pending(self) -> list[dict]:
        released = []
        remaining = []
        for item in self.pending_queue:
            acquired, _ = self.check_and_acquire(item["causal_epoch"])
            if acquired:
                released.append(item["payload"])
            else:
                remaining.append(item)
        self.pending_queue = remaining
        return released

    def get_status(self) -> Dict[str, Any]:
        return {
            "expected_epoch": self.expected_epoch,
            "acquired_count": len(self.acquired_epochs),
            "pending_count": len(self.pending_queue),
        }


class WazaaShardBusGateway:
    """
    Passerelle WAZAA : relie les adaptateurs shard (gemini/deepseek/qwen/cline)
    aux evenements kilo.session.* et kilo.context.transfer du bus unifie.
    """

    def __init__(self) -> None:
        self.bus = WazaaBusCore()
        self._subscribed = False
        self._barrier = CausalEpochBarrier()
        self._seen_hashes: set[str] = set()  # Tâche 24: déduplication par hash SHA-256

    # --- Topics d'entree (evenements emis par les adaptateurs shard) ---
    def shard_topic(self, playground: str) -> str:
        return f"{STRATE}/{REPO}/shard.{playground}"

    async def _handle_shard_event(self, message: WazaaMessage) -> None:
        payload = message.payload or {}
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except Exception:
                payload = {}

        playground = payload.get("playground", "unknown")
        session_id = payload.get("session_id", "unknown")
        short_id = payload.get("short_id") or (session_id[:12] if session_id else "unknown")
        status = payload.get("status", "unknown")
        title = payload.get("title", "")
        url = payload.get("url", "")
        last_message_hash = payload.get("last_message_hash_sha256", "")
        utc = payload.get("utc_extraction", _utc_now())
        causal_epoch = payload.get("causal_epoch", self._barrier.expected_epoch)

        # Barriere d'ordre causal_epoch avant tout traitement
        acquired, reason = self._barrier.check_and_acquire(causal_epoch)
        if not acquired:
            self._barrier.enqueue_pending({
                "type": "shard.event",
                "playground": playground,
                "session_id": session_id,
                "status": status,
                "causal_epoch": causal_epoch,
                "timestamp": utc,
                "barrier_reason": reason,
            })
            released = self._barrier.try_release_pending()
            for p in released:
                await self._process_shard_event(p)
            return

        await self._process_shard_event({
            "type": "shard.event",
            "playground": playground,
            "session_id": session_id,
            "short_id": short_id,
            "status": status,
            "title": title,
            "url": url,
            "last_message_hash": last_message_hash,
            "utc": utc,
            "causal_epoch": causal_epoch,
            "source_topic": message.topic,
        })

        # Libere les evenements en attente si possible
        released = self._barrier.try_release_pending()
        for p in released:
            await self._process_shard_event(p)

    async def _process_shard_event(self, event: dict) -> None:
        """Traite un evenement shard et publie sur les topics de sortie."""
        status = event.get("status", "unknown")
        playground = event.get("playground", "unknown")
        session_id = event.get("session_id", "unknown")
        short_id = event.get("short_id") or (session_id[:12] if session_id else "unknown")
        title = event.get("title", "")
        url = event.get("url", "")
        last_message_hash = event.get("last_message_hash", "")
        utc = event.get("utc", _utc_now())
        causal_epoch = event.get("causal_epoch", self._barrier.expected_epoch)

        # Tâche 24: déduplication par hash SHA-256
        event_hash = _sha256(json.dumps(event, sort_keys=True))
        if event_hash in self._seen_hashes:
            return  # Doublon exact, rejet silencieux
        self._seen_hashes.add(event_hash)

        base_payload = {
            "playground": playground,
            "session_id": session_id,
            "short_id": short_id,
            "title": title,
            "url": url,
            "hash": last_message_hash,
            "utc": utc,
            "causal_epoch": causal_epoch,
            "source_topic": event.get("source_topic", ""),
        }

        # Republie selon le statut du shard
        if status in ("open", "active"):
            await self.publish_session_open({**base_payload, "status": "open"})
        elif status == "closed":
            await self.publish_session_close({**base_payload, "status": "closed"})

        # Context transfer si present
        if event.get("context_transfer"):
            await self.publish_context_transfer({
                **base_payload,
                "context_transfer": event["context_transfer"],
            })

    # --- Topics de sortie sur le bus unifie ---
    async def publish_session_open(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.session.open"),
            msg_type=MessageType.ACTION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.session.open"), msg)

    async def publish_session_close(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.session.close"),
            msg_type=MessageType.ACTION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.session.close"), msg)

    async def publish_context_transfer(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.context.transfer"),
            msg_type=MessageType.ACTION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.context.transfer"), msg)

    def get_barrier_status(self) -> dict:
        """Retourne le statut de la barriere causal_epoch."""
        return self._barrier.get_status()

    async def start(self) -> None:
        """Demarre la souscription aux 4 topics shard des adaptateurs."""
        topics = [
            self.shard_topic("gemini"),
            self.shard_topic("deepseek"),
            self.shard_topic("qwen"),
            self.shard_topic("cline"),
        ]
        for t in topics:
            self.bus.subscribe(t, self._handle_shard_event)
        self._subscribed = True
        print(f"[{_utc_now()}] WazaaShardBusGateway demarre — {len(topics)} topics shard souscrits")

    async def stop(self) -> None:
        await self.bus.close()


_gateway: Optional[WazaaShardBusGateway] = None


async def main() -> None:
    global _gateway
    _gateway = WazaaShardBusGateway()
    await _gateway.start()
    print(f"[{_utc_now()}] Passerelle WAZAA shard en attente d'evenements...")
    try:
        while True:
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        await _gateway.stop()


if __name__ == "__main__":
    asyncio.run(main())
