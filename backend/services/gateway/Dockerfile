FROM python:3.12-slim
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY jarvis_common/ /app/jarvis_common/
RUN pip install --no-cache-dir /app/jarvis_common/
COPY services/gateway/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/gateway/gateway/ /app/gateway/
CMD ["uvicorn", "gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
