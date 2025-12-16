FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir --upgrade pip

COPY requirements.txt /app/requirements.txt
COPY requirements-dev.txt /app/requirements-dev.txt
RUN pip install --no-cache-dir -r /app/requirements.txt -r /app/requirements-dev.txt

COPY proto /app/proto
COPY scripts /app/scripts
RUN python /app/scripts/gen_proto.py

COPY weather_service /app/weather_service
COPY proto_gen /app/proto_gen

COPY tests/ /app/tests/
COPY pytest.ini /app/pytest.ini

EXPOSE 50052
CMD ["python", "-m", "weather_service.server"]
