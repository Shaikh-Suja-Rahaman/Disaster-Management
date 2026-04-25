FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy environment and server logic
COPY environment/ ./environment/
COPY server/ ./server/
COPY openenv.yaml .

EXPOSE 7860

# Run FastAPI app with uvicorn using 4 workers for load balancing
CMD ["uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "7860", "--workers", "4", "--timeout-keep-alive", "30"]
