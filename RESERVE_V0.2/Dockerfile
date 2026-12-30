FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends g++ make && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY Makefile ./
COPY engine engine
RUN make all

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 reserve && mkdir -p /app/data && chown reserve:reserve /app/data
COPY --from=build /app/build/reserve-engine /app/build/reserve-engine
COPY server server
COPY web web
USER reserve
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "8000", "--limit-concurrency", "16"]
