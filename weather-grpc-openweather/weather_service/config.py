import os
from dataclasses import dataclass
from dotenv import load_dotenv

@dataclass(frozen=True)
class Settings:
    openweather_api_key: str
    grpc_api_key: str
    grpc_host: str = "0.0.0.0"
    grpc_port: int = 50052
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "weather"
    mongo_collection: str = "observations"

def load_settings() -> Settings:
    load_dotenv()
    openweather_api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    grpc_api_key = os.getenv("GRPC_API_KEY", "").strip()

    if not openweather_api_key:
        raise RuntimeError("Missing OPENWEATHER_API_KEY (set it in .env)")
    if not grpc_api_key:
        raise RuntimeError("Missing GRPC_API_KEY (set it in .env)")

    return Settings(
        openweather_api_key=openweather_api_key,
        grpc_api_key=grpc_api_key,
        grpc_host=os.getenv("GRPC_HOST", "0.0.0.0"),
        grpc_port=int(os.getenv("GRPC_PORT", "50052")),
        mongo_uri=os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        mongo_db=os.getenv("MONGO_DB", "weather"),
        mongo_collection=os.getenv("MONGO_COLLECTION", "observations"),
    )
