## 0) Start VS Code in WSL (important)

1. Start **WSL Ubuntu** (any one of these):
   - Start Menu → “Ubuntu”
   - or PowerShell: `wsl -d Ubuntu`

2. In the WSL terminal, go to your project folder:
   ```bash
   cd /mnt/c/Users/popas/Downloads/weather-grpc-openweather
   ```

3. Start VS Code **connected to WSL** (choose one):
   - In the WSL terminal:
     ```bash
     code .
     ```
   - Or open VS Code → install extension **“Remote - WSL”** → then “Open Folder in WSL…”.

4. In VS Code, open the integrated terminal (**Terminal → New Terminal**).
   Make sure the prompt is Ubuntu (not PowerShell). You should see paths like `/mnt/c/...`.

---

## 1) Verify Docker is reachable from WSL

In the VS Code WSL terminal:

```bash
docker version
docker compose version
```

Expected:
- `docker version` shows both **Client** and **Server**
- no “cannot connect” errors

If Docker is not reachable:
- Open Docker Desktop
- Settings → Resources → WSL Integration → enable Ubuntu

---

## 2) Verify you are in the repo root

```bash
pwd
ls
```

You should see:
- `docker-compose.yml`
- `weather_service/`
- `proto/`
- `proto_gen/`
- `ui/`
- `tests/`

If not, `cd` into the correct folder.

---

## 3) Configure environment variables (`.env`)

1. Ensure `.env` exists:
   ```bash
   ls -la .env .env.example
   ```

2. If `.env` is missing:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env`:
   ```bash
   nano .env
   ```
   Fill in at minimum:
   - `OPENWEATHER_API_KEY=...`  (from OpenWeatherMap)
   - `GRPC_API_KEY=...`         (your own random secret)

Example:
```env
OPENWEATHER_API_KEY=YOUR_OPENWEATHER_KEY
GRPC_API_KEY=some-long-random-string
MONGO_URI=mongodb://mongo:27017/weather
```

Save and exit nano: `Ctrl+O` → Enter → `Ctrl+X`

---

## 4) Build & start the full stack (Mongo + gRPC + UI)

From repo root:

```bash
docker compose up -d --build
```

Check that everything is running:

```bash
docker compose ps
```

Expected services (names may differ):
- mongo (or mongodb)
- weather-grpc (or weather)
- ui

If any service is not “Up”, check logs:

```bash
docker compose logs --tail=200 mongo
docker compose logs --tail=200 weather-grpc
docker compose logs --tail=200 ui
```

---

## 5) Fix/verify gRPC stub generation (proto -> python)

### 5.1 Check container stubs
Inside the gRPC container:

```bash
docker compose exec weather-grpc sh -lc "ls -la /app/proto_gen"
```

You need:
- `weather_pb2.py`
- `weather_pb2_grpc.py`

If `proto_gen` is empty (only `__init__.py`), generate stubs inside the container:

```bash
docker compose exec weather-grpc sh -lc "python -m grpc_tools.protoc -I /app/proto --python_out=/app/proto_gen --grpc_python_out=/app/proto_gen /app/proto/*.proto"
```

Then patch the common import issue:

```bash
docker compose exec weather-grpc sh -lc "for f in /app/proto_gen/*_pb2_grpc.py; do sed -i 's/^import \\(.*_pb2\\) as/from . import \\1 as/' $f; done"
```

Re-check:

```bash
docker compose exec weather-grpc sh -lc "ls -la /app/proto_gen"
```

---

## 6) Verify MongoDB is working

### 6.1 Connect to Mongo shell
```bash
docker compose exec mongo mongosh
```

Inside mongosh:

```js
show dbs
use weather
show collections
db.observations.find().sort({fetched_at:-1}).limit(5).pretty()
```

Exit:
```js
exit
```

If the collection is empty, you haven’t inserted data yet (next steps will).

---

## 7) Run the CLI client end-to-end (happy path)

### 7.1 Ensure the client is available inside the container
If `/app/client.py` is missing inside the container, mount just the file (recommended):

1) Edit `docker-compose.yml` and add to the `weather-grpc` service:

```yaml
volumes:
  - ./client.py:/app/client.py:ro
```

2) Recreate the container:
```bash
docker compose up -d --build --force-recreate weather-grpc
```

### 7.2 Run the client
```bash
docker compose exec weather-grpc python /app/client.py
```

Enter:
- `London` (or `Iasi`, etc.)

Expected output includes:
- Temperature (°C)
- Humidity (%)
- Description
- Wind speed (m/s)

---

## 9) Test error handling (unknown city + API failure simulation)

### 9.1 Unknown city
Run the client and enter a nonsense city name:
- `asdasdasd123`

Expected:
- clean “unknown city” error (and no crash)

### 9.2 API failure
To simulate API failure quickly, temporarily set a wrong OpenWeather key in `.env`:
- `OPENWEATHER_API_KEY=badkey`

Then restart:
```bash
docker compose up -d --force-recreate weather-grpc
docker compose logs --tail=200 weather-grpc
```

Run client:
- Expected: clean “API failure” message

After test, restore correct key and recreate the container again.

---

## 10) Confirm inserts into MongoDB after requests

After running a couple of successful requests (client/poller), query Mongo:

```bash
docker compose exec mongo mongosh --eval 'use weather; db.observations.find().sort({fetched_at:-1}).limit(5).pretty()'
```

You should see documents for the cities you queried.

---

## 11) Create data for the temperature chart (poller)

Charts need multiple data points over time. Run the poller:

```bash
docker compose exec weather-grpc python /app/scripts/poller.py --city London --interval 60
```

Let it run for ~5–10 minutes, then stop with Ctrl+C.

Verify more rows exist:
```bash
docker compose exec mongo mongosh --eval 'use weather; db.observations.countDocuments({city:"London"})'
```

---

## 12) Validate the Streamlit UI

Open in your Windows browser:
- http://localhost:8501

Pick:
- City = London
- a time range that includes your poller interval

Expected:
- A chart showing temperature points over time.

If UI errors `No module named weather_service`, fix UI image build:
- Ensure UI Dockerfile sets `ENV PYTHONPATH=/app`
- Ensure compose build context is repo root (`context: .`) so it can `COPY weather_service/`

Then rebuild:
```bash
docker compose up -d --build ui
docker compose logs --tail=200 ui
```

---

## 13) Run unit + integration tests (inside the container)

### 13.1 Install dev deps in the running container
```bash
docker compose exec weather-grpc pip install -r /app/requirements-dev.txt
```

### 13.2 Run tests
```bash
docker compose exec weather-grpc pytest -q
```

Or separately:
```bash
docker compose exec weather-grpc pytest -q tests/unit
docker compose exec weather-grpc pytest -q tests/integration
```

Expected:
- All tests pass (exit code 0)

If `mongomock` import fails, add it to `requirements-dev.txt` then reinstall:
```bash
docker compose exec weather-grpc pip install mongomock
```

---

## 14) Full shutdown / cleanup

Stop everything:
```bash
docker compose down
```

Stop + delete volumes (wipes Mongo data):
```bash
docker compose down -v
```

---

## Troubleshooting quick commands

Show service names:
```bash
docker compose config --services
```

Container filesystem checks:
```bash
docker compose exec weather-grpc sh -lc "ls -la /app"
docker compose exec ui sh -lc "ls -la /app"
```

Tail logs:
```bash
docker compose logs --tail=200 weather-grpc
docker compose logs --tail=200 ui
docker compose logs --tail=200 mongo
```
