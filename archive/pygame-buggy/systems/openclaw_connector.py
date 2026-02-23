"""
OpenClaw Gateway Connector - Pour AgentViz
Récupère les données en temps réel depuis l'API OpenClaw
"""
import json
import urllib.request
import urllib.error
import os
from datetime import datetime

# Configuration - peut être surchargée via variables d'environnement
GATEWAY_URL = os.environ.get("OPENCLAW_GATEWAY_URL", "http://127.0.0.1:18789")
GATEWAY_TOKEN = os.environ.get("OPENCLAW_GATEWAY_TOKEN", "")


class OpenClawConnector:
    # Liste centralisée des agents (doit correspondre à core/agents.py et AGENTS.md)
    KNOWN_AGENTS = ["builder", "neo", "hunter", "madmen", "main"]
    
    def __init__(self, gateway_url=None, token=None):
        self.gateway_url = gateway_url or GATEWAY_URL
        self.token = token or GATEWAY_TOKEN
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def _request(self, endpoint, method="GET", data=None):
        """Faire une requête à l'API"""
        url = f"{self.gateway_url}{endpoint}"
        req = urllib.request.Request(url, headers=self.headers, method=method)
        
        if data:
            req.data = json.dumps(data).encode('utf-8')
        
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_msg = f"HTTP {e.code}: {e.reason}"
            return {"error": error_msg, "code": e.code}
        except urllib.error.URLError as e:
            return {"error": f"Connection failed: {e.reason}", "code": None}
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON response: {e}", "code": None}
        except Exception as e:
            return {"error": f"Unexpected error: {type(e).__name__}: {e}", "code": None}
    
    def is_error(self, response) -> bool:
        """Vérifie si la réponse est une erreur"""
        return isinstance(response, dict) and "error" in response
    
    def get_error_message(self, response) -> str:
        """Extrait le message d'erreur"""
        if self.is_error(response):
            return response.get("error", "Unknown error")
        return ""
    
    def get_crons(self):
        """Récupère tous les cron jobs"""
        result = self._request("/api/cron/list")
        if "jobs" in result:
            return result["jobs"]
        return []
    
    def get_agent_status(self, agent_id):
        """Récupère le statut d'un agent spécifique"""
        # Via les crons de l'agent
        crons = self.get_crons()
        agent_crons = [c for c in crons if c.get("agentId") == agent_id]
        
        if agent_crons:
            last_cron = agent_crons[0]
            return {
                "agent_id": agent_id,
                "status": last_cron.get("state", {}).get("lastStatus", "unknown"),
                "last_run": last_cron.get("state", {}).get("lastRunAtMs", 0),
                "next_run": last_cron.get("state", {}).get("nextRunAtMs", 0),
                "active_jobs": len(agent_crons),
                "jobs": agent_crons
            }
        return {"agent_id": agent_id, "status": "no_crons", "active_jobs": 0}
    
    def get_all_agents_status(self):
        """Récupère le statut de tous les agents (utilise KNOWN_AGENTS)"""
        return {agent: self.get_agent_status(agent) for agent in self.KNOWN_AGENTS}
    
    def get_upcoming_runs(self, limit=10):
        """Récupère les prochains runs de crons"""
        crons = self.get_crons()
        upcoming = []
        
        for cron in crons:
            next_run = cron.get("state", {}).get("nextRunAtMs", 0)
            if next_run > 0:
                upcoming.append({
                    "name": cron.get("name", "Unknown"),
                    "agent": cron.get("agentId", "unknown"),
                    "next_run_ms": next_run,
                    "schedule": cron.get("schedule", {}).get("expr", "unknown")
                })
        
        # Trier par next_run
        upcoming.sort(key=lambda x: x["next_run_ms"])
        return upcoming[:limit]
    
    def get_gateway_info(self):
        """Info sur le gateway"""
        return self._request("/api/gateway/status")
    
    def get_recent_activity(self, limit=20):
        """Activité récente des agents (via les cron runs)"""
        crons = self.get_crons()
        activity = []
        
        for cron in crons:
            state = cron.get("state", {})
            last_run = state.get("lastRunAtMs", 0)
            if last_run > 0:
                activity.append({
                    "name": cron.get("name", "Unknown"),
                    "agent": cron.get("agentId", "unknown"),
                    "status": state.get("lastStatus", "unknown"),
                    "duration_ms": state.get("lastDurationMs", 0),
                    "timestamp_ms": last_run
                })
        
        # Trier par timestamp décroissant
        activity.sort(key=lambda x: x["timestamp_ms"], reverse=True)
        return activity[:limit]


# Instance globale
connector = OpenClawConnector()


def get_dashboard_data():
    """Récupère toutes les données pour le dashboard"""
    return {
        "agents": connector.get_all_agents_status(),
        "upcoming": connector.get_upcoming_runs(10),
        "recent_activity": connector.get_recent_activity(10),
        "gateway": connector.get_gateway_info(),
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Test
    print("🔌 Test connexion OpenClaw...")
    data = get_dashboard_data()
    print(f"✅ Connecté! {len(data['agents'])} agents")
    
    for agent_id, status in data["agents"].items():
        print(f"  {agent_id}: {status['status']} ({status.get('active_jobs', 0)} jobs)")
    
    print(f"\n📅 Prochains runs: {len(data['upcoming'])}")
    for run in data["upcoming"][:3]:
        print(f"  - {run['agent']}: {run['name']}")
