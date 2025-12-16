from datetime import datetime, timedelta, timezone
import mongomock

from weather_service.openweather import WeatherData
from weather_service.repository import WeatherRepository

def test_repository_insert_and_query_with_mongomock(monkeypatch):
    import weather_service.repository as repo_mod

    mock_client = mongomock.MongoClient()

    def fake_mongo_client(uri):
        return mock_client

    monkeypatch.setattr(repo_mod, "MongoClient", fake_mongo_client)

    repo = WeatherRepository("mongodb://fake", "weather", "observations")

    now = datetime.now(timezone.utc)
    repo.insert_observation(
        WeatherData(city="London", temperature_c=10.0, humidity_percent=50, description="clear", wind_speed_mps=1.0),
        fetched_at=now
    )

    rows = repo.query_observations("London", start=now - timedelta(hours=1), end=now + timedelta(hours=1))
    assert len(rows) == 1
    assert rows[0]["city"] == "London"
    assert rows[0]["temperature_c"] == 10.0
