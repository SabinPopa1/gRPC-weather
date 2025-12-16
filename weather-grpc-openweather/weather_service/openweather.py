from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict
import requests

OPENWEATHER_ENDPOINT = "https://api.openweathermap.org/data/2.5/weather"

class CityNotFoundError(Exception):
    pass

class WeatherApiError(Exception):
    pass

@dataclass(frozen=True)
class WeatherData:
    city: str
    temperature_c: float
    humidity_percent: int
    description: str
    wind_speed_mps: float

def parse_openweather(payload: Dict[str, Any]) -> WeatherData:
    try:
        city = str(payload["name"])
        temp = float(payload["main"]["temp"])
        humidity = int(payload["main"]["humidity"])
        description = str(payload["weather"][0]["description"])
        wind_speed = float((payload.get("wind") or {}).get("speed") or 0.0)
        return WeatherData(
            city=city,
            temperature_c=temp,
            humidity_percent=humidity,
            description=description,
            wind_speed_mps=wind_speed,
        )
    except Exception as e:
        raise WeatherApiError(f"Unexpected API response shape: {e}") from e

class OpenWeatherClient:
    def __init__(self, api_key: str, timeout_s: float = 10.0):
        self.api_key = api_key
        self.timeout_s = timeout_s

    def get_current_weather(self, city: str) -> WeatherData:
        params = {"q": city, "appid": self.api_key, "units": "metric"}
        try:
            r = requests.get(OPENWEATHER_ENDPOINT, params=params, timeout=self.timeout_s)
        except requests.RequestException as e:
            raise WeatherApiError(f"Network error calling OpenWeatherMap: {e}") from e

        if r.status_code == 404:
            raise CityNotFoundError(f"Unknown city: {city}")
        if r.status_code >= 400:
            raise WeatherApiError(f"OpenWeatherMap error {r.status_code}: {r.text[:200]}")

        try:
            payload = r.json()
        except ValueError as e:
            raise WeatherApiError("OpenWeatherMap returned invalid JSON") from e

        return parse_openweather(payload)
