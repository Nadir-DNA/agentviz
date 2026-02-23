"""
AgentViz FastAPI Backend
Real-time agent monitoring API with advanced metrics and health checks
"""
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, JSONResponse
from contextlib import asynccontextmanager
import asyncio
import json
import time
import os
from datetime import datetime
from typing import Dict, Any, Optional

from core.systems.agent_manager import AgentManager

# Global agent manager
agent_manager = AgentManager()

# Metrics storage
startup_time = time.time()
request_count = 0
websocket_connections: set = set()
last_update: float = time.time()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 AgentViz API starting...")
    print(f"   Version: 2.0.0")
    print(f"   PID: {os.getpid()}")
    yield
    # Shutdown
    print("👋 AgentViz API shutting down...")

app = FastAPI(
    title="AgentViz API",
    description="""
    API WebSocket et REST pour AgentViz - Dashboard de monitoring multi-agents.

    ## Fonctionnalités

    * **WebSocket** (/ws/agents) - Mises à jour temps réel des agents
    * **REST API** - Gestion des agents et métriques
    * **Efficiency Score** - Calcul du score global d'efficacité
    * **Health Checks** - Monitoring avancé avec métriques
    * **Prometheus** - Export compatible /metrics

    ## Agents disponibles

    * `main` 🔮 - Manager
    * `builder` 👷 - Frontend/Dev
    * `neo` 🛠️ - Backend/Dev
    * `hunter` 🔭 - Prospection
    * `madmen` 📢 - Marketing
    * `architect` 🏗️ - Architecture
    * `vision` 👁️ - Strategy
    """,
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware to track requests
@app.middleware("http")
async def add_request_tracking(request, call_next):
    global request_count
    request_count += 1
    response = await call_next(request)
    return response


# === Agents Endpoints ===

@app.get("/api/agents", tags=["Agents"], summary="Lister tous les agents")
async def get_agents():
    """Récupère l'état de tous les agents actifs."""
    return agent_manager.to_dict()


@app.get("/api/agents/{agent_id}", tags=["Agents"], summary="Détail d'un agent")
async def get_agent(agent_id: str):
    """Récupère les détails d'un agent spécifique par son ID."""
    agent = agent_manager.get_agent(agent_id)
    if agent:
        return agent.to_dict()
    return JSONResponse(
        status_code=404,
        content={"error": "Agent not found"}
    )


# === Metrics Endpoints ===

@app.get("/api/efficiency", tags=["Metrics"], summary="Score d'efficacité global")
async def get_efficiency():
    """Calcule et retourne le score d'efficacité global basé sur l'activité des agents."""
    return {"efficiency": agent_manager.get_efficiency()}


@app.get("/api/metrics", tags=["Metrics"], summary="Métriques système avancées")
async def get_metrics():
    """
    Retourne des métriques détaillées sur l'état du système:
    - uptime: temps de fonctionnement
    - agents: statistiques des agents
    - requests: nombre de requêtes
    - websockets: connexions actives
    """
    global startup_time, request_count
    
    agents_data = agent_manager.to_dict()
    agents = agents_data.get("agents", {})
    
    total_tasks = sum(
        len(agent.get("tasks", [])) 
        for agent in agents.values()
    )
    
    active_agents = sum(
        1 for agent in agents.values() 
        if agent.get("state") != "IDLE"
    )
    
    return {
        "uptime_seconds": round(time.time() - startup_time, 2),
        "agents_total": len(agents),
        "agents_active": active_agents,
        "tasks_total": total_tasks,
        "requests_total": request_count,
        "websocket_connections": len(websocket_connections),
        "efficiency": agent_manager.get_efficiency(),
        "timestamp": datetime.utcnow().isoformat()
    }


# === Health Check Endpoints ===

@app.get("/api/health", tags=["System"], summary="Health check basique")
async def health():
    """
    Vérification basique de l'état du système.
    Retourne OK si l'API fonctionne.
    """
    return {"status": "ok", "version": "2.0.0"}


@app.get("/api/health/detailed", tags=["System"], summary="Health check détaillé")
async def health_detailed():
    """
    Health check avancé avec vérification des composants:
    - API status
    - Agent manager
    - WebSocket connections
    """
    global startup_time
    
    health_status = {
        "status": "healthy",
        "version": "2.0.0",
        "uptime": round(time.time() - startup_time, 2),
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {
            "api": {"status": "ok"},
            "agent_manager": {
                "status": "ok" if agent_manager.agents else "degraded",
                "agents_count": len(agent_manager.agents)
            },
            "websockets": {
                "status": "ok",
                "active_connections": len(websocket_connections)
            }
        }
    }
    
    # Determine overall status
    if agent_manager.agents:
        return health_status
    else:
        return JSONResponse(
            status_code=503,
            content={**health_status, "status": "degraded"}
        )


# === Prometheus /metrics Endpoint ===

@app.get("/metrics", response_class=PlainTextResponse, tags=["Monitoring"])
async def prometheus_metrics():
    """
    Exporte des métriques au format Prometheus.
    Compatible avec Prometheus et Grafana.
    """
    global startup_time, request_count
    
    agents_data = agent_manager.to_dict()
    agents = agents_data.get("agents", {})
    
    metrics = f"""# AgentViz Metrics
# HELP agentviz_uptime_seconds Uptime in seconds
# TYPE agentviz_uptime_seconds gauge
agentviz_uptime_seconds {time.time() - startup_time}

# HELP agentviz_agents_total Total number of agents
# TYPE agentviz_agents_total gauge
agentviz_agents_total {len(agents)}

# HELP agentviz_requests_total Total HTTP requests
# TYPE agentviz_requests_total counter
agentviz_requests_total {request_count}

# HELP agentviz_websocket_connections_active Active WebSocket connections
# TYPE agentviz_websocket_connections_active gauge
agentviz_websocket_connections_active {len(websocket_connections)}

# HELP agentviz_efficiency_percent Global efficiency score
# TYPE agentviz_efficiency_percent gauge
agentviz_efficiency_percent {agent_manager.get_efficiency()}

# Agent state metrics
# HELP agentviz_agent_level Agent current level
# TYPE agentviz_agent_level gauge
"""
    
    for agent_id, agent in agents.items():
        metrics += f'agentviz_agent_level{{agent="{agent_id}"}} {agent.get("level", 1)}\n'
    
    # Agent state (1 if active/busy)
    metrics += """
# HELP agentviz_agent_active Whether agent is active (1) or idle (0)
# TYPE agentviz_agent_active gauge
"""
    for agent_id, agent in agents.items():
        is_active = 1 if agent.get("state") != "IDLE" else 0
        metrics += f'agentviz_agent_active{{agent="{agent_id}"}} {is_active}\n'
    
    return metrics


# === WebSocket Endpoint ===

@app.websocket("/ws/agents")
async def websocket_agents(websocket: WebSocket):
    """WebSocket pour mises à jour temps réel des agents"""
    await websocket.accept()
    websocket_connections.add(websocket)
    
    # Send initial state
    await websocket.send_json({
        "type": "initial",
        "data": agent_manager.to_dict()
    })
    
    try:
        while True:
            # Update simulation
            agent_manager.update(1.0)
            
            # Broadcast to all connected clients
            await websocket.send_json({
                "type": "update",
                "data": agent_manager.to_dict(),
                "efficiency": agent_manager.get_efficiency(),
                "timestamp": datetime.utcnow().isoformat()
            })
            
            await asyncio.sleep(2)  # Update every 2 seconds
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        websocket_connections.discard(websocket)
        await websocket.close()


# === Root ===

@app.get("/", tags=["System"])
async def root():
    """Root endpoint - redirects to docs"""
    return {
        "message": "AgentViz API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/api/health",
        "agents": "/api/agents"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
