import time
from datetime import datetime, timezone
from concurrent import futures

import grpc

from proto_gen import weather_pb2, weather_pb2_grpc
from weather_service.api_key_interceptor import ApiKeyInterceptor
from weather_service.config import load_settings
from weather_service.openweather import OpenWeatherClient, CityNotFoundError, WeatherApiError
from weather_service.repository import WeatherRepository

class WeatherService(weather_pb2_grpc.WeatherServiceServicer):
    def __init__(self, provider: OpenWeatherClient, repo: WeatherRepository):
        self.provider = provider
        self.repo = repo

    def GetWeather(self, request, context):
        city = (request.city or "").strip()
        if not city:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "city is required")

        try:
            data = self.provider.get_current_weather(city)
        except CityNotFoundError as e:
            context.abort(grpc.StatusCode.NOT_FOUND, str(e))
        except WeatherApiError as e:
            context.abort(grpc.StatusCode.UNAVAILABLE, str(e))
        except Exception as e:
            context.abort(grpc.StatusCode.INTERNAL, f"unexpected error: {e}")

        fetched_at = datetime.now(timezone.utc)
        try:
            self.repo.insert_observation(data, fetched_at=fetched_at)
        except Exception:
            # DB failures shouldn't break the main functionality
            pass

        return weather_pb2.GetWeatherResponse(
            city=data.city,
            temperature_c=data.temperature_c,
            humidity_percent=data.humidity_percent,
            description=data.description,
            wind_speed_mps=data.wind_speed_mps,
            fetched_at_iso=fetched_at.isoformat(),
            source="openweathermap.org",
        )

def serve():
    settings = load_settings()
    provider = OpenWeatherClient(settings.openweather_api_key)
    repo = WeatherRepository(settings.mongo_uri, settings.mongo_db, settings.mongo_collection)

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        interceptors=[ApiKeyInterceptor(settings.grpc_api_key)],
    )

    weather_pb2_grpc.add_WeatherServiceServicer_to_server(WeatherService(provider, repo), server)

    addr = f"{settings.grpc_host}:{settings.grpc_port}"
    server.add_insecure_port(addr)
    server.start()
    print(f"gRPC weather server listening on {addr} (protected by x-api-key)")

    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.stop(5)

if __name__ == "__main__":
    serve()
