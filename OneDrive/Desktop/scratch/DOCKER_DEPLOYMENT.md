# 🐳 Docker Deployment Guide

**Deploy your OvaCare API with Hugging Face models using Docker**

---

## Overview

This guide shows how to containerize your API with models from Hugging Face Hub.

**Key Benefits:**
- ✅ Same environment dev → prod
- ✅ Models load from HF (no large image size)
- ✅ Easy scaling
- ✅ Compatible with any cloud platform

---

## Dockerfile

Create `Dockerfile` in project root:

```dockerfile
# Use official Python runtime as base
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/app ./app

# Copy main.py to root for uvicorn to find
COPY backend/app/main.py .

# Create cache directory for models
RUN mkdir -p models/hf_cache

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV TORCH_DEVICE=cpu
ENV HF_CACHE_DIR=/app/models/hf_cache

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/')" || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Docker Compose (With Database)

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  db:
    image: postgres:15-alpine
    container_name: ovacare-db
    environment:
      POSTGRES_USER: ${DB_USER:-ovacare}
      POSTGRES_PASSWORD: ${DB_PASSWORD:-change-me}
      POSTGRES_DB: ${DB_NAME:-ovacare_db}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "${DB_PORT:-5432}:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER:-ovacare}"]
      interval: 10s
      timeout: 5s
      retries: 5

  # FastAPI Backend
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: ovacare-api
    depends_on:
      db:
        condition: service_healthy
    environment:
      # Database
      DATABASE_URL: postgresql://${DB_USER:-ovacare}:${DB_PASSWORD:-change-me}@db:5432/${DB_NAME:-ovacare_db}
      
      # Hugging Face
      HF_ORG: ${HF_ORG}
      HF_TOKEN: ${HF_TOKEN}
      HF_CACHE_DIR: /app/models/hf_cache
      
      # Application
      ENVIRONMENT: ${ENVIRONMENT:-production}
      DEBUG: ${DEBUG:-False}
      TORCH_DEVICE: ${TORCH_DEVICE:-cpu}
    ports:
      - "${API_PORT:-8000}:8000"
    volumes:
      - ./models/hf_cache:/app/models/hf_cache
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Optional: Redis Cache
  cache:
    image: redis:7-alpine
    container_name: ovacare-cache
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3

volumes:
  postgres_data:
  redis_data:
```

---

## Environment File for Docker

Create `.env.docker`:

```bash
# Database Configuration
DB_USER=ovacare
DB_PASSWORD=your-secure-password-here
DB_NAME=ovacare_db
DB_PORT=5432

# Hugging Face Configuration
HF_ORG=your-username
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx

# Application Settings
ENVIRONMENT=production
DEBUG=False
API_PORT=8000

# ML Settings
TORCH_DEVICE=cpu  # Use cpu in container, unless GPU is available

# Logging
LOG_LEVEL=INFO
```

---

## Build & Run Locally

### Build Image
```bash
# Build the Docker image
docker build -t ovacare-api:latest .

# Verify build
docker images | grep ovacare
```

### Run Container (Simple)
```bash
# Run API with local database connection string
docker run \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/db" \
  -e HF_ORG="your-username" \
  -e HF_TOKEN="hf_xxxx" \
  ovacare-api:latest
```

### Run with Docker Compose
```bash
# Load environment
cp .env.docker .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

---

## Verify Container is Running

```bash
# Check container status
docker ps | grep ovacare

# View logs
docker logs ovacare-api

# Test API endpoint
curl http://localhost:8000/

# Check model cache
docker exec ovacare-api ls -la /app/models/hf_cache/
```

---

## Production Deployment

### Cloud Platforms

#### AWS ECS
```bash
# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker tag ovacare-api:latest <account>.dkr.ecr.us-east-1.amazonaws.com/ovacare-api:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/ovacare-api:latest
```

#### Google Cloud Run
```bash
# Push to GCR
docker tag ovacare-api:latest gcr.io/PROJECT_ID/ovacare-api:latest
docker push gcr.io/PROJECT_ID/ovacare-api:latest

# Deploy
gcloud run deploy ovacare-api \
  --image gcr.io/PROJECT_ID/ovacare-api:latest \
  --platform managed \
  --region us-central1 \
  --set-env-vars HF_ORG=your-username,HF_TOKEN=hf_xxxx
```

#### DigitalOcean App Platform
```bash
# Create app.yaml
name: ovacare-api
services:
  - name: api
    github:
      repo: your-repo/ovacare
      branch: main
    build_command: pip install -r backend/requirements.txt
    run_command: uvicorn app.main:app --host 0.0.0.0 --port 8080
    envs:
      - key: HF_ORG
        value: your-username
      - key: HF_TOKEN
        value: ${HF_TOKEN}
```

#### Heroku
```bash
# Create Procfile
web: uvicorn app.main:app --host 0.0.0.0 --port ${PORT}

# Deploy
heroku container:push web
heroku container:release web
heroku config:set HF_ORG=your-username HF_TOKEN=hf_xxxx
```

---

## Performance Optimization

### Multi-Stage Build (Smaller Image)
```dockerfile
# Stage 1: Build
FROM python:3.10 as builder
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime (smaller)
FROM python:3.10-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
COPY backend/app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

### Caching Models in Image (Optional)
```dockerfile
# Pre-download models during build
RUN python -c "
from app.utils.hf_model_loader import (
    load_acne_model,
    load_pcos_image_model,
    load_pcos_tabular_model,
    load_treatment_model
)
import os
os.environ['HF_TOKEN'] = '${HF_TOKEN}'

# Pre-cache all models
print('Caching models...')
load_acne_model()
load_pcos_image_model()
load_pcos_tabular_model()
load_treatment_model()
print('✓ Models cached')
"
```

### GPU Support
```dockerfile
# Use NVIDIA CUDA base image
FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04

# Install Python and dependencies
RUN apt-get update && apt-get install -y python3 python3-pip
RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Set device
ENV TORCH_DEVICE=cuda
```

---

## Monitoring & Logging

### View Logs
```bash
# Real-time logs
docker-compose logs -f api

# Last 100 lines
docker-compose logs --tail=100 api

# With timestamp
docker-compose logs -f --timestamps api
```

### Export Logs
```bash
# Save logs to file
docker-compose logs api > logs/api.log

# View specific service
docker logs ovacare-api > api_logs.txt
```

### Health Monitoring
```bash
# Check container health
docker inspect ovacare-api --format='{{.State.Health}}'

# Monitor resource usage
docker stats ovacare-api
```

---

## Scaling

### Horizontal Scaling
```bash
# Run multiple instances
docker-compose up -d --scale api=3

# With load balancer (nginx)
docker run -d \
  -p 80:80 \
  --link ovacare-api-1 \
  --link ovacare-api-2 \
  --link ovacare-api-3 \
  nginx:latest
```

### Resource Limits
```yaml
# In docker-compose.yml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

---

## Troubleshooting

### Issue: "Out of memory"
```bash
# Increase memory limit
docker run -m 4G ovacare-api:latest

# Or in docker-compose.yml
services:
  api:
    deploy:
      resources:
        limits:
          memory: 4G
```

### Issue: "HF token not set in container"
```bash
# Pass via environment
docker run \
  -e HF_TOKEN="your_token" \
  ovacare-api:latest

# Or in .env
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx
```

### Issue: "Model cache not persisting"
```bash
# Use volume mount
docker run \
  -v model_cache:/app/models/hf_cache \
  ovacare-api:latest

# Verify
docker volume ls | grep model_cache
```

### Issue: "Database connection refused"
```bash
# Make sure db is running
docker-compose up -d db

# Wait for db to be healthy
docker-compose up api  # Depends on db being healthy

# Check logs
docker logs ovacare-db
```

---

## Security Best Practices

### Environment Variables
```bash
# Use .env file (never commit!)
docker-compose --env-file .env.production up

# Use Docker secrets (Swarm)
docker secret create hf_token -
# Paste token, then Ctrl+D
```

### Network Security
```yaml
# Expose only necessary ports
services:
  api:
    ports:
      - "127.0.0.1:8000:8000"  # Only localhost
  
  db:
    ports: []  # Not exposed
```

### Image Security
```bash
# Scan for vulnerabilities
docker scan ovacare-api:latest

# Use minimal base image
FROM python:3.10-slim  # 152MB
# NOT: FROM python:3.10  # 882MB
```

---

## Cleanup

```bash
# Stop containers
docker-compose down

# Remove images
docker rmi ovacare-api:latest

# Remove volumes (caution: deletes data!)
docker-compose down -v

# Clean up all unused resources
docker system prune -a
```

---

## Next Steps

1. ✅ Create Dockerfile
2. ✅ Create docker-compose.yml
3. ✅ Build image: `docker build -t ovacare-api .`
4. ✅ Test locally: `docker-compose up`
5. ✅ Deploy to cloud platform
6. ✅ Monitor with logs and health checks

---

**Questions?** See README_DEPLOYMENT.md for more details.
