# tests/test_wazza_client.py — Tests unitaires du client WAZAA

import json
from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from wazza_client import WazzaClient, EVENT_TYPES, CRITICAL_EVENTS


def test_publish_event():
    with tempfile.TemporaryDirectory() as tmp:
        client = WazzaClient(storage_dir=Path(tmp), source="test-source")
        event = client.publish("cline.dev.start", {"task": "T-1"}, "S1", critical=False)
        assert event["event_type"] == "cline.dev.start"
        assert event["shard_id"] == "S1"
        assert event["source"] == "test-source"
        assert "intent_hash" in event
        assert "timestamp_utc" in event
        assert "signature" not in event  # pas critique


def test_publish_critical_event():
    with tempfile.TemporaryDirectory() as tmp:
        client = WazzaClient(storage_dir=Path(tmp), source="test-source")
        event = client.publish("merge.validated", {"diff": "D-1"}, "S1", critical=True)
        assert event["event_type"] == "merge.validated"
        assert "signature" in event
        assert client.verify_signature(event)


def test_subscribe_and_notify():
    with tempfile.TemporaryDirectory() as tmp:
        client = WazzaClient(storage_dir=Path(tmp), source="test-source")
        received = []
        client.subscribe("kiva.ci.result", lambda e: received.append(e))
        client.publish("kiva.ci.result", {"status": "pass"}, "S1", critical=True)
        assert len(received) == 1
        assert received[0]["payload"]["status"] == "pass"


def test_ack_event():
    with tempfile.TemporaryDirectory() as tmp:
        client = WazzaClient(storage_dir=Path(tmp), source="test-source")
        event = client.publish("cline.dev.start", {"task": "T-1"}, "S1")
        assert len(client.get_queue()) == 1
        assert client.ack_event(event["intent_hash"])
        assert len(client.get_queue()) == 0


def test_event_types_defined():
    assert "cline.dev.start" in EVENT_TYPES
    assert "kiva.ci.result" in EVENT_TYPES
    assert "merge.validated" in CRITICAL_EVENTS
    assert "kilo.session.close" in CRITICAL_EVENTS


def test_queue_persistence():
    with tempfile.TemporaryDirectory() as tmp:
        client = WazzaClient(storage_dir=Path(tmp), source="test-source")
        client.publish("cline.dev.start", {"task": "T-1"}, "S1")
        # Nouvelle instance doit recharger la file
        client2 = WazzaClient(storage_dir=Path(tmp), source="test-source")
        assert len(client2.get_queue()) == 1
