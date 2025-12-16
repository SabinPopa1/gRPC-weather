from concurrent import futures
from datetime import datetime, timezone

import grpc
import pytest

from proto_gen import weather_pb2, weather_pb2_grpc
from weather_service.api_key_interceptor import ApiKeyInterceptor
from weather_service.openweather import WeatherData

class FakeProvider:
    def get_current_weather(self, city: str) -> WeatherData:
        return WeatherData(city=city, temperature_c=10.0, humidity_percent=50, description="clear", wind_speed_mps=1.0)

class TestService(weather_pb2_grpc.WeatherServiceServicer):
    def GetWeather(self, request, context):
        fetched_at = datetime.now(timezone.utc)
        return weather_pb2.GetWeatherResponse(
            city=request.city,
            temperature_c=10.0,
            humidity_percent=50,
            description="clear",
            wind_speed_mps=1.0,
            fetched_at_iso=fetched_at.isoformat(),
            source="test",
        )

def start_server(api_key: str):
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=2),
        interceptors=[ApiKeyInterceptor(api_key)],
    )
    weather_pb2_grpc.add_WeatherServiceServicer_to_server(TestService(), server)
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()
    return server, port

def test_requires_api_key():
    api_key = "secret"
    server, port = start_server(api_key)
    try:
        with grpc.insecure_channel(f"127.0.0.1:{port}") as ch:
            stub = weather_pb2_grpc.WeatherServiceStub(ch)

            with pytest.raises(grpc.RpcError) as ei:
                stub.GetWeather(weather_pb2.GetWeatherRequest(city="London"), timeout=3)
            assert ei.value.code() == grpc.StatusCode.UNAUTHENTICATED

            with pytest.raises(grpc.RpcError) as ei2:
                stub.GetWeather(weather_pb2.GetWeatherRequest(city="London"), metadata=(("x-api-key","nope"),), timeout=3)
            assert ei2.value.code() == grpc.StatusCode.UNAUTHENTICATED

            resp = stub.GetWeather(weather_pb2.GetWeatherRequest(city="London"), metadata=(("x-api-key", api_key),), timeout=3)
            assert resp.city == "London"
    finally:
        server.stop(0)
