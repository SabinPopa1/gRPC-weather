from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from pymongo import MongoClient
from pymongo.collection import Collection

from weather_service.openweather import WeatherData

class WeatherRepository:
    def __init__(self, mongo_uri: str, db: str, collection: str):
        self.client = MongoClient(mongo_uri)
        self.col: Collection = self.client[db][collection]
        self.col.create_index([("city", 1), ("fetched_at", 1)])

    def insert_observation(self, data: WeatherData, *, fetched_at: datetime | None = None) -> None:
        if fetched_at is None:
            fetched_at = datetime.now(timezone.utc)
        doc = asdict(data)
        doc["fetched_at"] = fetched_at
        self.col.insert_one(doc)

    def query_observations(self, city: str, start: datetime, end: datetime) -> list[dict]:
        q = {"city": city, "fetched_at": {"$gte": start, "$lte": end}}
        cur = self.col.find(q, {"_id": 0}).sort("fetched_at", 1)
        return list(cur)
