# AgentViz Project

## Quick Start

```bash
# Setup
make install

# Dev mode (all services)
make dev

# Or manual:
docker-compose up -d  # Starts Ollama + AgentViz
cd frontend && npm run dev  # Frontend dev server
```

## Commands

```bash
make test       # Run tests with coverage
make lint       # Black + isort + flake8
make format     # Auto-format code
make type-check # Run mypy
make clean      # Remove build artifacts
make ci         # Full CI check
```

## URLs

- **Dashboard**: http://localhost:3000
- **API**: http://localhost:8765
- **API Docs**: http://localhost:8765/docs

## Project Structure

```
├── api/           # FastAPI backend
├── core/          # Core logic (models, components, systems)
├── frontend/      # React + Next.js
├── config/        # JSON configs
├── tests/         # Pytest suite
└── docker-compose.yml
```