import argparse
import os
import time
from dotenv import load_dotenv

import grpc
from proto_gen import weather_pb2, weather_pb2_grpc

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Poll the gRPC weather service periodically to build history.")
    parser.add_argument("--city", required=True)
    parser.add_argument("--interval", type=int, default=300)
    parser.add_argument("--target", default=os.getenv("GRPC_TARGET", "localhost:50052"))
    args = parser.parse_args()

    api_key = os.getenv("GRPC_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GRPC_API_KEY in environment (.env)")

    with grpc.insecure_channel(args.target) as channel:
        stub = weather_pb2_grpc.WeatherServiceStub(channel)
        print(f"Polling {args.city} every {args.interval}s -> {args.target}")
        while True:
            try:
                resp = stub.GetWeather(
                    weather_pb2.GetWeatherRequest(city=args.city),
                    metadata=(("x-api-key", api_key),),
                    timeout=10,
                )
                print(f"{resp.fetched_at_iso} | {resp.city}: {resp.temperature_c:.1f}°C, {resp.humidity_percent}%")
            except grpc.RpcError as e:
                print(f"RPC error: {e.code().name}: {e.details()}")
            time.sleep(args.interval)

if __name__ == "__main__":
    main()
