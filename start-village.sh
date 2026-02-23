#!/bin/bash
# AgentViz Village Launcher

cd "$(dirname "$0")"

echo "🏠 Lancement AgentViz Village..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 non trouvé. Installez Python 3.11+"
    exit 1
fi

# Install deps si besoin
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "📦 Installation des dépendances..."
    pip3 install fastapi uvicorn websockets --break-system-packages 2>/dev/null || pip3 install fastapi uvicorn websockets --user
fi

# Lancement backend
echo "🚀 Lancement backend API (port 8765)..."
python3 backend/main.py &
cd backend && python3 -m uvicorn main:app --host 0.0.0.0 --port 8765 &
BACKEND_PID=$!

sleep 2

# Ouvrir le navigateur
echo "🌐 Ouverture du village..."
sleep 1
if command -v google-chrome >/dev/null; then
    google-chrome "file://$(pwd)/village-complete.html" 2>/dev/null &
elif command -v chromium >/dev/null; then
    chromium "file://$(pwd)/village-complete.html" 2>/dev/null &
elif command -v firefox >/dev/null; then
    firefox "file://$(pwd)/village-complete.html" 2>/dev/null &
else
    echo "📝 Ouvrez ce fichier dans votre navigateur:"
    echo "   file://$(pwd)/village-complete.html"
fi

echo ""
echo "✅ Village ouvert!"
echo "   Fichier: village-complete.html (simulation locale)"
echo "   API: http://localhost:8765 (si le backend tourne)"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter"
wait $BACKEND_PID