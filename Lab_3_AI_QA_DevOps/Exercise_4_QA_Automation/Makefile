.PHONY: help install test quality security performance dashboard all clean

help:
	@echo "QA Automation System - Available Commands"
	@echo "=========================================="
	@echo ""
	@echo "Setup:"
	@echo "  make install          Install all dependencies"
	@echo ""
	@echo "Run QA Checks:"
	@echo "  make all              Run complete QA suite"
	@echo "  make test             Run tests with coverage"
	@echo "  make quality          Run code quality checks"
	@echo "  make security         Run security scans"
	@echo "  make performance      Run performance tests"
	@echo "  make dashboard        Generate quality dashboard"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            Clean reports and logs"
	@echo "  make app              Start sample application"
	@echo "  make view-dashboard   Open dashboard in browser"
	@echo ""

install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt
	npm install
	@echo "✅ Installation complete"

test:
	@echo "🧪 Running tests..."
	./scripts/run_tests.sh

quality:
	@echo "🔍 Running code quality checks..."
	./scripts/run_quality_checks.sh

security:
	@echo "🔒 Running security scans..."
	./scripts/run_security_scan.sh

performance:
	@echo "⚡ Running performance tests..."
	./scripts/run_performance.sh

dashboard:
	@echo "📊 Generating dashboard..."
	python scripts/generate_dashboard.py

all:
	@echo "🚀 Running complete QA suite..."
	./scripts/run_all_qa.sh

clean:
	@echo "🧹 Cleaning reports and logs..."
	rm -rf reports/* logs/*
	mkdir -p reports logs
	touch reports/.gitkeep logs/.gitkeep
	@echo "✅ Clean complete"

app:
	@echo "🚀 Starting sample application..."
	python src/app/main.py

view-dashboard:
	@echo "📊 Opening dashboard..."
	@open reports/dashboard/index.html || xdg-open reports/dashboard/index.html

lint-python:
	@echo "🐍 Linting Python code..."
	pylint src/ tests/

lint-js:
	@echo "📜 Linting JavaScript code..."
	npm run lint

format:
	@echo "✨ Formatting code..."
	black src/ tests/
	@echo "✅ Formatting complete"

coverage:
	@echo "📈 Generating coverage report..."
	pytest --cov=src --cov-report=html
	@open htmlcov/index.html || xdg-open htmlcov/index.html
