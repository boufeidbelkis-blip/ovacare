.PHONY: help setup deploy test run docker docker-build docker-compose docker-stop clean logs

help:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║          OvaCare - Hugging Face Deployment                ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Available commands:"
	@echo ""
	@echo "  Setup & Deployment:"
	@echo "    make setup              Setup Hugging Face configuration"
	@echo "    make deploy             Deploy models to Hugging Face"
	@echo "    make test               Test HF integration"
	@echo "    make run                Start API server locally"
	@echo ""
	@echo "  Docker:"
	@echo "    make docker-build       Build Docker image"
	@echo "    make docker-compose     Start full stack (Docker Compose)"
	@echo "    make docker-stop        Stop Docker containers"
	@echo "    make docker-logs        View Docker logs"
	@echo ""
	@echo "  Development:"
	@echo "    make install            Install Python dependencies"
	@echo "    make lint               Run linting checks"
	@echo "    make format             Format code with black"
	@echo "    make clean              Clean cache & artifacts"
	@echo ""

# Setup
setup:
	@echo "🔧 Running Hugging Face setup..."
	python setup_huggingface.py

deploy:
	@echo "🚀 Deploying models to Hugging Face..."
	python deploy_to_huggingface.py

test:
	@echo "🧪 Testing HF integration..."
	python test_hf_loading.py

# Running
run:
	@echo "▶️  Starting API server on http://localhost:8000"
	python run.py

run-reload:
	@echo "▶️  Starting API with reload..."
	cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Docker
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t ovacare-api:latest .

docker-compose:
	@echo "🐳 Starting Docker Compose stack..."
	docker-compose up -d
	@echo "✓ Stack started!"
	@echo "  API: http://localhost:8000"
	@echo "  Database: localhost:5432"
	@echo "  Redis: localhost:6379"
	@echo "  Logs: make docker-logs"

docker-stop:
	@echo "⛔ Stopping Docker containers..."
	docker-compose down

docker-logs:
	@echo "📋 Docker logs (API):"
	docker logs -f ovacare-api

# Development
install:
	@echo "📦 Installing dependencies..."
	pip install -r backend/requirements.txt

lint:
	@echo "🔍 Running linting checks..."
	python -m pylint backend/app/ || true
	python -m flake8 backend/app/ || true

format:
	@echo "🎨 Formatting code..."
	python -m black backend/app/

clean:
	@echo "🧹 Cleaning cache and artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info/
	@echo "✓ Cleaned!"

# Integration
integrate:
	@echo "🔗 Integration checklist:"
	@echo "  1. Update backend/app/services/asma_acne/acne_service.py"
	@echo "  2. Update backend/app/services/image_service.py"
	@echo "  3. Update backend/app/services/tabular_service.py"
	@echo "  4. Update backend/app/services/belkis_treatment/treatment_service.py"
	@echo ""
	@echo "  See: INTEGRATION_GUIDE.md for exact code changes"
	@echo ""
	@echo "  After updating, run: make test"

# Quick deployment
full-deploy: setup deploy test
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✓ Full deployment complete!                              ║"
	@echo "║                                                            ║"
	@echo "║  Next steps:                                               ║"
	@echo "║  1. Update 4 service files (make integrate)               ║"
	@echo "║  2. Start API (make run)                                   ║"
	@echo "║  3. Test endpoints (curl http://localhost:8000/docs)      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""

# Quick help
.DEFAULT_GOAL := help
