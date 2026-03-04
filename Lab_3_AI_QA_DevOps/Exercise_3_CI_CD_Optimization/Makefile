.PHONY: help install test lint build docker-build docker-run deploy health-check clean

help:
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make test          - Run all tests"
	@echo "  make lint          - Run linters"
	@echo "  make build         - Build application"
	@echo "  make docker-build  - Build Docker images"
	@echo "  make docker-run    - Run Docker containers"
	@echo "  make deploy        - Deploy to production"
	@echo "  make health-check  - Run health checks"
	@echo "  make clean         - Clean build artifacts"

install:
	@echo "Installing Node.js dependencies..."
	npm install
	@echo "Installing Python dependencies..."
	pip install -r requirements.txt

test:
	@echo "Running Node.js tests..."
	npm test
	@echo "Running Python tests..."
	pytest

lint:
	@echo "Running Node.js linter..."
	npm run lint
	@echo "Running Python linter..."
	pylint src/data/

build:
	@echo "Building application..."
	npm run build

docker-build:
	@echo "Building Docker images..."
	docker build -f docker/Dockerfile.api -t myapp-api:latest .
	docker build -f docker/Dockerfile.worker -t myapp-worker:latest .

docker-run:
	@echo "Starting Docker containers..."
	docker-compose up -d

deploy:
	@echo "Deploying to production..."
	./deployment/blue-green/deploy.sh

health-check:
	@echo "Running health checks..."
	./deployment/health-checks/health-check.sh

clean:
	@echo "Cleaning build artifacts..."
	rm -rf node_modules coverage .pytest_cache __pycache__
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	docker-compose down -v
