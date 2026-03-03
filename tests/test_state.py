from datetime import datetime, timezone

from email_triage.state import StateStore, TriageState


def test_state_store_round_trip(tmp_path):
    path = tmp_path / "state.json"
    store = StateStore(path)

    initial = store.load()
    assert initial.last_pulled_at == datetime.fromtimestamp(0, tz=timezone.utc)

    now = datetime(2024, 1, 1, tzinfo=timezone.utc)
    store.save(TriageState(last_pulled_at=now))
    loaded = store.load()
    assert loaded.last_pulled_at == now
