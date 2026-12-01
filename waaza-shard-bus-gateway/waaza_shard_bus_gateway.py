#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
waaza_shard_bus_gateway.py — Skill waaza-shard-bus-gateway
Passerelle WAZAA unifiee pour le Shard Manager Supérieur.
Souscrit aux topics {strate}/SKILLS/shard.{playground} (evenements des 4 adaptateurs)
et publie kilo.session.open / kilo.session.close / kilo.context.transfer sur le bus WAZAA.
Conforme au format de topic WAZAA : {strate}/{repo}/{event}.
"""

from __future__ import annotations

import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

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


def topic(event: str) -> str:
    return f"{STRATE}/{REPO}/{event}"


class WazaaShardBusGateway:
    """
    Passerelle WAZAA : relie les adaptateurs shard (gemini/deepseek/qwen/cline)
    aux evenements kilo.session.* et kilo.context.transfer du bus unifie.
    """

    def __init__(self) -> None:
        self.bus = WazaaBusCore()
        self._subscribed = False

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

        # Republie selon le statut du shard
        if status in ("open", "active"):
            await self.publish_session_open({
                "playground": playground,
                "session_id": session_id,
                "short_id": short_id,
                "title": title,
                "url": url,
                "status": "open",
                "hash": last_message_hash,
                "utc": utc,
                "source_topic": message.topic,
            })
        elif status == "closed":
            await self.publish_session_close({
                "playground": playground,
                "session_id": session_id,
                "short_id": short_id,
                "title": title,
                "url": url,
                "status": "closed",
                "hash": last_message_hash,
                "utc": utc,
                "source_topic": message.topic,
            })

        # Context transfer si present dans la charge utile
        if payload.get("context_transfer"):
            await self.publish_context_transfer({
                "playground": playground,
                "session_id": session_id,
                "short_id": short_id,
                "context_transfer": payload["context_transfer"],
                "utc": utc,
            })

    # --- Topics de sortie sur le bus unifie ---
    async def publish_session_open(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.session.open"),
            msg_type=MessageType.SESSION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.session.open"), msg)

    async def publish_session_close(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.session.close"),
            msg_type=MessageType.SESSION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.session.close"), msg)

    async def publish_context_transfer(self, data: dict) -> None:
        msg = WazaaMessage(
            topic=topic("kilo.context.transfer"),
            msg_type=MessageType.SESSION,
            payload=data,
            intent_hash="0xWAZA_SHARD_GATEWAY_20261201",
        )
        await self.bus.publish(topic("kilo.context.transfer"), msg)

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
