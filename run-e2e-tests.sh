#!/bin/bash
# Run all Playwright E2E tests

echo "🚀 AgentViz E2E Test Suite"
echo "=========================="
echo ""

# Check backend
echo "📡 Checking backend..."
if curl -s http://localhost:8765/api/health | grep -q "ok"; then
    echo "   ✅ Backend running"
else
    echo "   ⚠️ Backend not running, starting..."
    cd backend && python3 main.py &
    sleep 3
fi

# Run tests
echo ""
echo "🧪 Running Playwright tests..."
cd /home/nadir/openclaw-projet2-Agentviz

python3 -m pytest playwright-tests/ -v \
    --html=e2e-report.html \
    --self-contained-html \
    --tb=short

# Summary
echo ""
echo "📊 Test Results"
echo "==============="
if [ -f e2e-report.html ]; then
    echo "   Report: e2e-report.html"
    echo "   Open: google-chrome e2e-report.html"
fi
