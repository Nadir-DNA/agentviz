# Playwright E2E Tests for AgentViz

## 🚀 Quick Start

```bash
# Run all tests
./run-e2e-tests.sh

# Or with pytest directly
python3 -m pytest playwright-tests/ -v

# Run specific test file
python3 -m pytest playwright-tests/test_navigation.py -v

# Run with headless browser (faster)
python3 -m pytest playwright-tests/ -v --headless

# Run with video recording
python3 -m pytest playwright-tests/ -v --record-video
```

## 📁 Test Structure

```
playwright-tests/
├── conftest.py          # Configuration
├── test_navigation.py   # Menu, navigation, responsive
├── test_websocket.py   # WebSocket, Mission Control
├── test_village.py     # Village, Kanban, Agenda
└── __init__.py
```

## 🧪 Test Coverage

| Feature | Tests | File |
|---------|-------|------|
| 🍔 Hamburger menu | Opens, closes, navigation | `test_navigation.py` |
| 📱 Responsive | Mobile, tablet viewports | `test_navigation.py` |
| 🔌 WebSocket | Connection, latency, updates | `test_websocket.py` |
| 🏠 Mission Control | Agent cards, progress | `test_websocket.py` |
| 🎯 Kanban | Drag & drop | `test_village.py` |
| 📅 Agenda | Timeline, cron jobs | `test_village.py` |
| 🏡 Village | Canvas, animations | `test_village.py` |
| 📊 Dashboard | Agent stats | `test_village.py` |

## 📊 Reports

After running tests:
- `e2e-report.html` — HTML report with screenshots
- `videos/` — Recorded sessions (if enabled)

## 🔧 Configuration

Edit `conftest.py` to change:
- Viewport size
- Browser type
- Base URL
- Screenshot/video settings

## 🐛 Debugging

```bash
# Run single test with debugging
python3 -m pytest playwright-tests/test_navigation.py::TestNavigation::test_menu_opens -v -s

# Open Playwright inspector
PWDEBUG=1 python3 -m pytest playwright-tests/ -v

# Show browser (not headless)
python3 -m pytest playwright-tests/ -v --headed
```

## 🎉 CI/CD Ready

Tests can run in CI:
```bash
docker run --rm -v $(pwd):/tests mcr.microsoft.com/playwright/python:latest python3 -m pytest /tests -v --headless
```
