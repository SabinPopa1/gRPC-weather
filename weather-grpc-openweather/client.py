import os
import grpc
from dotenv import load_dotenv

from proto_gen import weather_pb2, weather_pb2_grpc

def friendly_error(e: grpc.RpcError) -> str:
    code = e.code()
    detail = e.details() or ""
    if code == grpc.StatusCode.NOT_FOUND:
        return f"City not found. ({detail})"
    if code == grpc.StatusCode.INVALID_ARGUMENT:
        return f"Invalid input. ({detail})"
    if code == grpc.StatusCode.UNAUTHENTICATED:
        return "Unauthorized: missing/invalid x-api-key."
    if code == grpc.StatusCode.UNAVAILABLE:
        return f"Weather API unavailable. ({detail})"
    return f"{code.name}: {detail}"

def main():
    load_dotenv()
    target = os.getenv("GRPC_TARGET", "localhost:50052")
    api_key = os.getenv("GRPC_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GRPC_API_KEY in environment (.env)")

    city = input("Enter city name: ").strip()
    if not city:
        print("City name cannot be empty.")
        return

    with grpc.insecure_channel(target) as channel:
        stub = weather_pb2_grpc.WeatherServiceStub(channel)
        try:
            resp = stub.GetWeather(
                weather_pb2.GetWeatherRequest(city=city),
                metadata=(("x-api-key", api_key),),
                timeout=10,
            )
        except grpc.RpcError as e:
            print(friendly_error(e))
            return

    print(f"\nWeather for {resp.city}:")
    print(f"Temperature: {resp.temperature_c:.1f} °C")
    print(f"Humidity: {resp.humidity_percent}%")
    print(f"Conditions: {resp.description}")
    if resp.wind_speed_mps:
        print(f"Wind Speed: {resp.wind_speed_mps:.1f} m/s")

if __name__ == "__main__":
    main()
