"""
OpenClaw Sync - Synchronisation temps réel pour AgentViz
Les agents mettront à jour ce fichier à chaque exécution
"""
import json
import os
from datetime import datetime

SYNC_FILE = "data/openclaw_status.json"


def get_agents_status():
    """Lit le fichier de sync et retourne le statut des agents"""
    if not os.path.exists(SYNC_FILE):
        return default_status()
    
    try:
        with open(SYNC_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return default_status()


def default_status():
    """Statut par défaut"""
    return {
        "agents": {
            "builder": {"status": "idle", "xp": 0, "level": 1, "current_task": "En attente", "last_seen": None},
            "neo": {"status": "idle", "xp": 0, "level": 1, "current_task": "En attente", "last_seen": None},
            "hunter": {"status": "idle", "xp": 0, "level": 1, "current_task": "En attente", "last_seen": None},
            "madmen": {"status": "idle", "xp": 0, "level": 1, "current_task": "En attente", "last_seen": None}
        },
        "crons": [],
        "last_sync": datetime.now().isoformat()
    }


def update_agent_status(agent_id, status_data):
    """Met à jour le statut d'un agent"""
    data = get_agents_status()
    
    if agent_id in data["agents"]:
        data["agents"][agent_id].update(status_data)
        data["agents"][agent_id]["last_seen"] = datetime.now().isoformat()
    
    data["last_sync"] = datetime.now().isoformat()
    
    os.makedirs(os.path.dirname(SYNC_FILE), exist_ok=True)
    with open(SYNC_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    return data


def add_cron_run(cron_name, agent_id, status, duration_ms):
    """Enregistre une exécution de cron"""
    data = get_agents_status()
    
    data["crons"].append({
        "name": cron_name,
        "agent": agent_id,
        "status": status,
        "duration_ms": duration_ms,
        "timestamp": datetime.now().isoformat()
    })
    
    # Garder les 50 derniers
    data["crons"] = data["crons"][-50:]
    
    with open(SYNC_FILE, 'w') as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='OpenClaw Sync')
    parser.add_argument('--agent', required=True, choices=['builder', 'neo', 'hunter', 'madmen'])
    parser.add_argument('--status', default='idle', choices=['idle', 'working', 'error', 'completed'])
    parser.add_argument('--task', default='En attente')
    parser.add_argument('--xp', type=int, default=0)
    parser.add_argument('--level', type=int, default=1)
    
    args = parser.parse_args()
    
    update_agent_status(args.agent, {
        "status": args.status,
        "current_task": args.task,
        "xp": args.xp,
        "level": args.level
    })
    print(f"✅ {args.agent} status: {args.status}")
