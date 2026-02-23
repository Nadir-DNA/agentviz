# AgentViz Makefile
# Commands for development and testing

.PHONY: install dev test lint format type-check clean ci config-check help

# Default target
help:
	@echo "AgentViz - Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make dev          - Start development server"
	@echo "  make test         - Run all tests with coverage"
	@echo "  make test-api     - Run API integration tests"
	@echo "  make lint         - Run Black + flake8"
	@echo "  make format       - Auto-format code"
	@echo "  make type-check   - Run mypy type checking"
	@echo "  make config-check - Validate JSON configs"
	@echo "  make clean        - Remove build artifacts"
	@echo "  make ci           - Full CI check"
	@echo "  make docker-up    - Start Docker Compose"
	@echo "  make docker-down  - Stop Docker Compose"

# Installation
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Development
dev:
	@echo "Starting AgentViz development servers..."
	@echo "Backend: http://localhost:8765"
	@echo "Frontend: http://localhost:3000 (if available)"
	python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8765 --reload &

# Testing
test:
	pytest tests/ -v --cov=core --cov=api --cov-report=term-missing

test-api:
	python3 tests/test_api.py

# Linting and formatting
lint:
	black --check .
	flake8 . --exclude=.git,__pycache__,node_modules --max-line-length=100

format:
	black .
	isort .

type-check:
	mypy api/ core/ --ignore-missing-imports

# Configuration validation
config-check:
	@echo "Validating JSON configuration files..."
	@python3 -c "import json; json.load(open('config/agents.json'))" && echo "✓ agents.json valid"
	@python3 -c "import json; json.load(open('backend/agents_status.json'))" 2>/dev/null && echo "✓ agents_status.json valid" || echo "⚠ agents_status.json not found"

# Cleanup
clean:
	rm -rf __pycache__ .pytest_cache .coverage htmlcov
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

# Docker commands
docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

# CI pipeline
ci: config-check lint test
	@echo "✓ CI checks passed"
