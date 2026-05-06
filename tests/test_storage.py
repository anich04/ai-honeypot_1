from ai_honeypot.storage import EventStore


def test_store_round_trips_event(tmp_path) -> None:
    store = EventStore(tmp_path / "events.db")
    store.initialize()

    event_id = store.add_event(
        source_ip="127.0.0.1",
        protocol="http",
        summary="GET /admin.php",
        payload={"path": "/admin.php"},
        score=42,
        reasons=["test"],
    )

    events = store.recent()
    assert event_id == 1
    assert events[0]["summary"] == "GET /admin.php"
    assert events[0]["score"] == 42

