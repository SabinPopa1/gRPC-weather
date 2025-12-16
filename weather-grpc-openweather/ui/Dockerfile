FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir --upgrade pip

ENV PYTHONPATH=/app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY weather_service /app/weather_service
COPY ui /app/ui

EXPOSE 8501
CMD ["streamlit", "run", "ui/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
