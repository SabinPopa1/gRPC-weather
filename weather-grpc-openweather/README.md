# Weather microservice with gRPC (OpenWeatherMap) + MongoDB + UI chart

## What you get
- **gRPC server** (`weather_service.server`) that:
  - accepts a city name
  - fetches **current weather** from **OpenWeatherMap**
  - returns: city, temp °C, humidity %, description, wind speed m/s
  - stores every observation in **MongoDB**
  - protects all RPCs with metadata header **`x-api-key`**
- **CLI client** (`client.py`) that:
  - prompts for a city
  - calls the gRPC server with `x-api-key`
  - prints clean output and friendly errors
- **UI** (`ui/app.py`) using **Streamlit**:
  - reads stored observations from MongoDB
  - shows a **temperature history chart** for a selected city & time range
- **Tests** (unit + integration-style) with `pytest`
- **Docker Compose**: MongoDB + gRPC server + UI
- **Kubernetes manifests** (Rancher-ready): MongoDB, server, UI (and optional poller idea)

---

## 1) Prereqs
- Python 3.11+ recommended
- An OpenWeatherMap API key: https://openweathermap.org/ (Current Weather Data API)
- Docker (optional, recommended)
- MongoDB (local or via Docker)

---

## 2) Environment
Copy `.env.example` to `.env` and fill in:
- `OPENWEATHER_API_KEY`
- `GRPC_API_KEY`

---

## 3) Run locally (without Docker)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt

python scripts\gen_proto.py

# terminal A: start MongoDB (local or docker)
# terminal B: gRPC server
python -m weather_service.server

# terminal C: CLI client
python client.py
```

---

## 4) Run with Docker Compose (recommended)
```bash
docker compose up --build
```

Services:
- gRPC server: `localhost:50052`
- UI: `http://localhost:8501`
- MongoDB: `localhost:27017`

---

## 5) Use the CLI client
```bash
python client.py
Enter city name: London
```

Output:
```
Weather for London:
Temperature: 18.6 °C
Humidity: 82%
Conditions: light rain
Wind Speed: 4.6 m/s
```

---

## 6) Build history (so the chart has multiple points)
The OpenWeather "current weather" API gives **one point**. The chart uses **saved observations over time**.

Options:
- run the client multiple times
- run the poller script:
```bash
python scripts/poller.py --city London --interval 300
```

---

## 7) Tests
```bash
pytest -q
```

---

## API Key protection (gRPC metadata)
All RPCs require:
- metadata `x-api-key: <GRPC_API_KEY>`
