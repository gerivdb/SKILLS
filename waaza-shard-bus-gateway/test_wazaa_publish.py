#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_wazaa_publish.py — Test de publication sur le bus WAZAA.
Chemin : D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\test_wazaa_publish.py

Publie un message de test sur le topic L4-TOOLS/SKILLS/shard.gemini
pour vérifier que le bus WAZAA accepte la publication des evenements shard.
Usage: python test_wazaa_publish.py --out <fichier_json>
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

WAZAA_SRC_PATH = r"D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src"
if WAZAA_SRC_PATH not in sys.path:
    sys.path.insert(0, WAZAA_SRC_PATH)

from bus.wazaabus import WazaaBusCore, WazaaMessage, MessageType  # noqa: E402

TOPIC = "L4-TOOLS/SKILLS/shard.gemini"


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


async def publish_test_message() -> dict:
    bus = WazaaBusCore()
    try:
        payload = {
            "playground": "gemini",
            "session_id": "test-session-001",
            "short_id": "test-sess-001",
            "title": "Test publication WAZAA",
            "url": "https://gemini.google.com/app/test",
            "last_message_text": "Message de test de publication WAZAA",
            "last_message_hash_sha256": "0000000000000000000000000000000000000000000000000000000000000000",
            "status": "open",
            "utc_extraction": _utc_now(),
        }
        msg = WazaaMessage(
            topic=TOPIC,
            msg_type=MessageType.ACTION,
            payload=payload,
            intent_hash="0xTEST_WAZA_PUB_20261201",
        )
        await bus.publish(TOPIC, msg)
        return {
            "ok": True,
            "topic": TOPIC,
            "payload": payload,
            "utc": _utc_now(),
            "error": None,
        }
    except Exception as e:
        return {
            "ok": False,
            "topic": TOPIC,
            "payload": None,
            "utc": _utc_now(),
            "error": str(e),
        }
    finally:
        await bus.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Test de publication WAZAA sur topic shard.*")
    parser.add_argument("--out", default=None, help="Fichier de sortie JSON (optionnel, sinon stdout)")
    args = parser.parse_args()

    result = asyncio.run(publish_test_message())
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
