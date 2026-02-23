# AgentViz Project

Multi-agent visualization system with real-time monitoring dashboard.

## Quick Start

### Using Make (Recommended)

```bash
# Setup
make install

# Dev mode - Start API server
make dev

# Run tests
make test

# Validate configuration
make config-check
```

### Manual Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies (optional)
cd frontend && npm install

# Start the backend server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8765
```

### Using Docker Compose

```bash
# Start all services
make docker-up

# Or manually
docker-compose up -d

# With monitoring stack
docker-compose --profile monitoring up -d

# Stop services
docker-compose down
```

## Commands

| Command | Description |
|---------|-------------|
| `make install` | Install all dependencies |
| `make dev` | Start development server |
| `make test` | Run all tests with coverage |
| `make test-api` | Run API integration tests |
| `make lint` | Run Black + flake8 |
| `make format` | Auto-format code |
| `make type-check` | Run mypy type checking |
| `make config-check` | Validate JSON configurations |
| `make clean` | Remove build artifacts |
| `make ci` | Full CI check |
| `make docker-up` | Start Docker Compose |
| `make docker-down` | Stop Docker Compose |

## URLs

| Service | URL |
|---------|-----|
| Dashboard | http://localhost:3000 |
| API | http://localhost:8765 |
| API Docs (Swagger) | http://localhost:8765/docs |
| API Docs (ReDoc) | http://localhost:8765/redoc |
| Ollama | http://localhost:11434 |
| Prometheus | http://localhost:9090 (monitoring profile) |
| Grafana | http://localhost:3000 (monitoring profile) |

## Available Agents (7)

| Agent | Icon | Role | Description |
|-------|------|------|-------------|
| main | 🔮 | Manager | Orchestration |
| builder | 👷 | Frontend/Dev | Senior Full-Stack |
| neo | 🛠️ | Backend/Dev | Backend & Infra |
| hunter | 🔭 | Go-to-Market | Prospection |
| madmen | 📢 | Marketing | Marketing & Com |
| architect | 🏗️ | Architecture | Architecture |
| vision | 👁️ | Strategy | Strategy |

## Project Structure

```
├── api/           # FastAPI backend (legacy)
├── backend-w8/    # Express.js + PostgreSQL backend (W8)
│   ├── src/       # Controllers, models, routes, services
│   ├── tests/     # Jest test suite
│   ├── Dockerfile # Multi-stage Docker build
│   └── docker-compose.yml  # Full stack setup
├── core/          # Core logic (Python models, components)
│   ├── components/   # Agent components (movement, task, gamification)
│   ├── models/       # Agent models and data structures
│   └── systems/      # Agent manager system
├── config/        # JSON configs (agents.json, etc.)
├── data/          # Runtime data
├── logs/          # Application logs
├── tests/         # Pytest suite
├── docker-compose.yml  # Docker configuration
└── Makefile       # Development commands
```

## Backend W8 (New - Express + PostgreSQL)

The new backend (W8) uses Express.js with PostgreSQL instead of FastAPI.

### Quick Start W8

```bash
cd backend-w8
npm install
npm run dev
```

### Docker W8

```bash
# From project root
docker-compose up -d

# Only W8 backend + database
docker-compose up -d postgres backend

# Build and run
docker-compose build backend
docker-compose up backend
```

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/agents` - List all agents
- `GET /api/agents/{agent_id}` - Get specific agent details
- `GET /api/efficiency` - Global efficiency score
- `WS /ws/agents` - WebSocket for real-time updates

## Testing

```bash
# Unit tests
make test

# API integration tests (requires running server)
make test-api

# All tests
pytest tests/ -v
```

## Configuration

Agent configuration is in `config/agents.json`. Update icons, colors, and positions as needed.

## Development

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes using [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat:` New feature
   - `fix:` Bug fix
   - `refactor:` Code refactoring
4. Push to the branch
5. Open a Pull Request

## License

MIT

---

**Last updated:** 2026-02-23
