#!/usr/bin/env python3
"""
Office View API Server - Temps réel pour la vue bureau digital
Connecte les données agents vers la vue HTML
"""
import json
import time
import threading
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

# Add parent directory to path for config import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Try to import centralized config
try:
    from config import get_agents, get_office_view_config
    _use_config = True
except ImportError:
    _use_config = False

# Get config or defaults
if _use_config:
    _office_config = get_office_view_config()
    DEFAULT_PORT = int(os.environ.get('OFFICE_VIEW_PORT', _office_config.get('port', 8765)))
    API_BASE = os.environ.get('OFFICE_VIEW_API_BASE', _office_config.get('api_base', 'http://localhost:8765'))
else:
    DEFAULT_PORT = int(os.environ.get('OFFICE_VIEW_PORT', 8765))
    API_BASE = os.environ.get('OFFICE_VIEW_API_BASE', 'http://localhost:8765')


def _build_agent_states():
    """Build AGENT_STATES from config"""
    agents = {}
    
    if _use_config:
        agent_configs = get_agents()
    else:
        # Default fallback
        agent_configs = {
            "main": {"id": "main", "name": "Manager", "icon": "🎯", "role": "Orchestration", "color": "#2ecc71"},
            "builder": {"id": "builder", "name": "Builder", "icon": "👷", "role": "Senior Full-Stack Dev", "color": "#00d4ff"},
            "neo": {"id": "neo", "name": "Neo", "icon": "🛠️", "role": "Backend & Infra", "color": "#ff6b35"},
            "hunter": {"id": "hunter", "name": "Hunter", "icon": "🎯", "role": "Go-to-Market", "color": "#9b59b6"},
            "madmen": {"id": "madmen", "name": "Madmen", "icon": "📢", "role": "Marketing & Com", "color": "#ffd700"}
        }
    
    # Default tasks for each agent
    default_tasks = {
        "main": ("Coordination des agents et gestion du projet", 60),
        "builder": ("Création du composant Dashboard avec animations", 45),
        "neo": ("API REST endpoints pour le monitoring", 72),
        "hunter": ("Veille concurrentielle - analyse des outils", 0),
        "madmen": ("Rédaction du contenu pour la campagne LinkedIn", 28)
    }
    
    for agent_id, config in agent_configs.items():
        task, progress = default_tasks.get(agent_id, ("En attente", 0))
        agents[agent_id] = {
            "id": config.get("id", agent_id),
            "name": config.get("name", agent_id.title()),
            "icon": config.get("icon", "🤖"),
            "role": config.get("role", "Agent"),
            "color": config.get("color", "#888888"),
            "state": "working" if agent_id != "hunter" else "idle",
            "task": task,
            "progress": progress,
            "last_update": datetime.now().isoformat()
        }
    
    return agents


# Initialize agent states from config
AGENT_STATES = _build_agent_states()

class OfficeViewHandler(BaseHTTPRequestHandler):
    """HTTP handler pour l'API Office View"""
    
    def log_message(self, format, *args):
        """Custom log format"""
        print(f"[OfficeView API] {datetime.now().strftime('%H:%M:%S')} {args[0]}")
    
    def send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        path = self.path.strip('/')
        
        # Serve static HTML files
        if path.endswith('.html') or path in ['office-view', 'office-view-realtime', 'office-view-gamified']:
            # Map friendly paths to actual files
            html_files = {
                'office-view': 'office-view.html',
                'office-view-realtime': 'office-view-realtime.html',
                'office-view-gamified': 'office-view-gamified.html',
            }
            filename = html_files.get(path, path)
            if not filename.endswith('.html'):
                filename += '.html'
            
            file_path = os.path.join(os.path.dirname(__file__), filename)
            if os.path.exists(file_path):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                with open(file_path, 'rb') as f:
                    self.wfile.write(f.read())
                return
        
        if path == 'api/agents' or path == 'agents':
            # Return all agent states
            self.send_json_response({
                "timestamp": datetime.now().isoformat(),
                "agents": AGENT_STATES,
                "efficiency": self._calculate_efficiency()
            })
            
        elif path.startswith('api/agent/'):
            # Return specific agent
            agent_id = path.split('/')[-1]
            if agent_id in AGENT_STATES:
                self.send_json_response(AGENT_STATES[agent_id])
            else:
                self.send_json_response({"error": "Agent not found"}, 404)
                
        elif path == 'api/efficiency':
            # Return team efficiency
            self.send_json_response({
                "efficiency": self._calculate_efficiency(),
                "working_count": sum(1 for a in AGENT_STATES.values() if a['state'] == 'working'),
                "total_agents": len(AGENT_STATES),
                "timestamp": datetime.now().isoformat()
            })
            
        elif path == 'api/events':
            # Server-Sent Events for real-time updates
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Connection', 'keep-alive')
            self.end_headers()
            
            # Track client connection for proper cleanup
            client_closed = False
            
            try:
                while not client_closed:
                    # Send current state
                    data = {
                        "timestamp": datetime.now().isoformat(),
                        "agents": AGENT_STATES,
                        "efficiency": self._calculate_efficiency()
                    }
                    self.wfile.write(f"data: {json.dumps(data)}\n\n".encode())
                    self.wfile.flush()
                    time.sleep(2)  # Update every 2 seconds
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                # Client disconnected - log but don't crash
                client_closed = True
            except OSError as e:
                # Handle other socket errors gracefully
                client_closed = True
            finally:
                # Clean up
                pass
                
        else:
            self.send_json_response({
                "service": "Office View API",
                "version": "1.0.0",
                "endpoints": {
                    "/api/agents": "Tous les agents",
                    "/api/agent/{id}": "Agent spécifique",
                    "/api/efficiency": "Efficacité équipe",
                    "/api/events": "Events SSE (temps réel)"
                }
            })
    
    def _calculate_efficiency(self):
        """Calculate team efficiency percentage"""
        working = sum(1 for a in AGENT_STATES.values() if a['state'] == 'working')
        return round((working / len(AGENT_STATES)) * 100)


def update_agent_state(agent_id: str, state: str, task: str = None, progress: int = None):
    """Update an agent's state from external source"""
    if agent_id in AGENT_STATES:
        AGENT_STATES[agent_id]['state'] = state
        AGENT_STATES[agent_id]['last_update'] = datetime.now().isoformat()
        if task:
            AGENT_STATES[agent_id]['task'] = task
        if progress is not None:
            AGENT_STATES[agent_id]['progress'] = progress


def simulate_agent_activity():
    """Simulate agent activity for demo purposes"""
    import random
    
    while True:
        time.sleep(3)
        
        for agent_id in AGENT_STATES:
            if AGENT_STATES[agent_id]['state'] == 'working':
                # Increase progress
                new_progress = min(100, AGENT_STATES[agent_id]['progress'] + random.randint(5, 15))
                AGENT_STATES[agent_id]['progress'] = new_progress
                
                if new_progress >= 100:
                    # Reset progress
                    AGENT_STATES[agent_id]['progress'] = 0
                    
            AGENT_STATES[agent_id]['last_update'] = datetime.now().isoformat()


def run_server(port=8765):
    """Run the Office View API server"""
    # Start simulation in background (only if not in production mode)
    import os
    if not os.environ.get('OFFICE_VIEW_PROD', '').lower() in ('1', 'true', 'yes'):
        sim_thread = threading.Thread(target=simulate_agent_activity, daemon=True)
        sim_thread.start()
        print("  ⚠️  Simulation ACTIVE (set OFFICE_VIEW_PROD=1 to disable)")
    else:
        print("  ✓ Production mode: simulation disabled")
    
    server = HTTPServer(('0.0.0.0', port), OfficeViewHandler)
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║           🏢 OFFICE VIEW API SERVER                          ║
╠══════════════════════════════════════════════════════════════╣
║  Server running on: http://localhost:{port}                    ║
║                                                              ║
║  Endpoints:                                                  ║
║    • GET /api/agents      → Tous les agents                  ║
║    • GET /api/efficiency → Efficacité équipe                 ║
║    • GET /api/events     → SSE temps réel                   ║
║                                                              ║
║  Vue HTML: open views/office-view.html dans un navigateur    ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[+] Arrêt du serveur...")
        server.shutdown()


if __name__ == '__main__':
    run_server()
