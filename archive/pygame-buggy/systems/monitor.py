"""
Systems - Monitor
OpenClaw integration for agent status
"""
import json
import os
from typing import Dict, Optional
from pathlib import Path

# Import agent configs from core (avoiding circular import by using dict copy)
# This ensures single source of truth for agent definitions
DEFAULT_AGENTS = {
    "builder": {
        "name": "Builder",
        "status": "idle",
        "current_task": "En attente",
        "project": "projet1",
        "xp": 0,
        "level": 1,
        "badges": [],
        "position": {"x": 250, "y": 250}
    },
    "neo": {
        "name": "Neo",
        "status": "idle",
        "current_task": "En attente",
        "project": "projet1",
        "xp": 0,
        "level": 1,
        "badges": [],
        "position": {"x": 750, "y": 250}
    },
    "hunter": {
        "name": "Hunter",
        "status": "idle",
        "current_task": "En attente",
        "project": "projet1",
        "xp": 0,
        "level": 1,
        "badges": [],
        "position": {"x": 250, "y": 500}
    },
    "madmen": {
        "name": "Madmen",
        "status": "idle",
        "current_task": "En attente",
        "project": "projet1",
        "xp": 0,
        "level": 1,
        "badges": [],
        "position": {"x": 750, "y": 500}
    },
    "main": {
        "name": "Manager",
        "status": "idle",
        "current_task": "En attente",
        "project": "projet1",
        "xp": 0,
        "level": 1,
        "badges": [],
        "position": {"x": 500, "y": 375}
    }
}

DEFAULT_STATUS = {
    "agents": DEFAULT_AGENTS
}

class Monitor:
    def __init__(self, config_path: str = "config/agents_status.json"):
        self.config_path = config_path
        self.data: Dict = DEFAULT_STATUS.copy()
        self.last_update = 0
        
    def load_status(self):
        """Load status from JSON file"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"Error loading status: {e}")
                self.data = DEFAULT_STATUS.copy()
        else:
            # Create default file
            self.save_status()
            
    def save_status(self):
        """Save status to JSON file"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w') as f:
            json.dump(self.data, f, indent=2)
            
    def update_agent_status(self, agent_id: str, status: str, task: str = None, project: str = None):
        """Update a specific agent's status"""
        if agent_id in self.data.get('agents', {}):
            agent = self.data['agents'][agent_id]
            agent['status'] = status
            if task:
                agent['current_task'] = task
            if project:
                agent['project'] = project
            self.save_status()
            
    def update_agent_position(self, agent_id: str, x: float, y: float):
        """Update agent position"""
        if agent_id in self.data.get('agents', {}):
            self.data['agents'][agent_id]['position'] = {'x': x, 'y': y}
            
    def get_agent_status(self, agent_id: str) -> Optional[Dict]:
        """Get status for a specific agent"""
        return self.data.get('agents', {}).get(agent_id)
        
    def get_all_agents(self) -> Dict:
        """Get all agents status"""
        return self.data.get('agents', {})
        
    def update(self):
        """Called every frame - can poll files here"""
        # For now, just refresh from file periodically
        # In production, this would watch for file changes
        pass
        
    def render(self, screen):
        """Render monitoring panel"""
        import pygame
        
        # Background panel
        panel_rect = pygame.Rect(50, 50, 400, 300)
        pygame.draw.rect(screen, (20, 28, 40), panel_rect)
        pygame.draw.rect(screen, (0, 255, 136), panel_rect, 2)
        
        font = pygame.font.Font(None, 28)
        title = font.render("📊 MONITORING", True, (0, 255, 136))
        screen.blit(title, (panel_rect.x + 15, panel_rect.y + 15))
        
        # List agents
        y = panel_rect.y + 50
        for agent_id, agent in self.data.get('agents', {}).items():
            status_color = (0, 255, 136) if agent['status'] == 'idle' else (255, 165, 0)
            if agent['status'] == 'working':
                status_color = (0, 200, 255)
                
            name_text = font.render(f"{agent['name']}: {agent['status']}", True, status_color)
            screen.blit(name_text, (panel_rect.x + 15, y))
            
            task_text = pygame.font.Font(None, 20).render(f"  → {agent['current_task']}", True, (150, 150, 150))
            screen.blit(task_text, (panel_rect.x + 15, y + 20))
            
            y += 45
            
        # Hint
        hint = pygame.font.Font(None, 18).render("[M] Map  [P] Planning  [ESC] Close", True, (100, 100, 100))
        screen.blit(hint, (panel_rect.x + 15, panel_rect.y + 270))
