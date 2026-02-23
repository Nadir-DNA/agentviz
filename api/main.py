"""
AgentViz FastAPI Backend
Real-time agent monitoring API
"""
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import json

from core.systems.agent_manager import AgentManager

# Global agent manager
agent_manager = AgentManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 AgentViz API starting...")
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

    ## Agents disponibles

    * `main` 🔮 - Manager
    * `builder` 👷 - Frontend/Dev
    * `neo` 🛠️ - Backend/Dev
    * `hunter` 🎯 - Prospection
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
    return {"error": "Agent not found"}, 404

@app.get("/api/efficiency", tags=["Metrics"], summary="Score d'efficacité global")
async def get_efficiency():
    """Calcule et retourne le score d'efficacité global basé sur l'activité des agents."""
    return {"efficiency": agent_manager.get_efficiency()}

@app.get("/api/health", tags=["System"], summary="Health check")
async def health():
    """Vérification de l'état du système. Retourne OK si l'API fonctionne."""
    return {"status": "ok", "version": "2.0.0"}

@app.websocket("/ws/agents")
async def websocket_agents(websocket: WebSocket):
    """WebSocket pour mises à jour temps réel des agents"""
    await websocket.accept()
    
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
                "efficiency": agent_manager.get_efficiency()
            })
            
            await asyncio.sleep(2)  # Update every 2 seconds
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
