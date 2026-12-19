"""Morning capture and replay on the isolated journal database."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
URL = "/api/journal/mornings/2025-02-10"


def test_partial_capture_correction_and_replay_preserve_legacy_context():
    legacy = {"date": "2025-02-10", "id": "old", "soreness": 4}
    assert client.post("/api/checkins", json=legacy).is_success
    assert client.get(URL).json() == []
    entry = {"fatigue": 1, "drinks": 0, "injury": False, "note": "  unchanged\n"}
    response = client.post(URL, json={"expected_revision": 0, "entry": entry})
    assert response.status_code == 201
    first = response.json()
    assert first["entry"]["soreness"] is None
    assert first["entry"]["illness"] is None
    assert first["entry"]["injury"] is False
    assert first["entry"]["drinks"] == 0
    assert first["entry"]["note"] == entry["note"]

    edit = {"drinks": 1.5, "last_drink_local": "2025-02-10T00:15", "soreness": 5}
    second = client.post(URL, json={"expected_revision": 1, "entry": edit}).json()
    assert second["entry"]["last_drink_local"] == "2025-02-10T00:15:00"
    assert client.post(URL, json={"expected_revision": 1, "entry": entry}).status_code == 409
    assert client.get(URL).json() == [second, first]
    assert client.get(URL, params={"as_of": first["recorded_at"]}).json() == [first]
    assert client.get(URL, params={"as_of": "2025-01-01T00:00Z"}).json() == []
    assert client.get("/api/checkins").json()["checkins"][0]["soreness"] == 4


@pytest.mark.parametrize(
    "entry",
    [
        {},
        {"note": "  "},
        {"fatigue": 0},
        {"soreness": 6},
        {"drinks": -1},
        {"drinks": 0, "last_drink_local": "2025-02-09T21:00"},
        {"drinks": 1, "last_drink_local": "2025-02-08T21:00"},
        {"drinks": 1, "last_drink_local": "2025-02-11T00:30"},
    ],
)
def test_invalid_observation_leaves_day_missing(entry):
    assert client.post(URL, json={"expected_revision": 0, "entry": entry}).status_code == 422
    assert client.get(URL).json() == []
