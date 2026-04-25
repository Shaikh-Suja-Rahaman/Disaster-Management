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

# Run FastAPI app with uvicorn over a single worker to preserve in-memory session states
CMD ["uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "7860", "--timeout-keep-alive", "30"]
