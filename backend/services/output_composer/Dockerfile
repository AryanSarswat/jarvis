FROM python:3.12-slim
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY jarvis_common/ /app/jarvis_common/
RUN pip install --no-cache-dir /app/jarvis_common/
COPY services/output_composer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/output_composer/output_composer/ /app/output_composer/
CMD ["uvicorn", "output_composer.main:app", "--host", "0.0.0.0", "--port", "8005"]
