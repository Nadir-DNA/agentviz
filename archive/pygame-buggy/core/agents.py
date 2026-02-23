"""
Core Agent System
Agent entities with movement, animations, states
"""
import pygame
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum

class AgentState(Enum):
    IDLE = "idle"
    MOVING = "moving"
    WORKING = "working"
    WAITING = "waiting"

# Configuration centralisée
AGENT_SIZE = 40
AGENT_SPEED_DEFAULT = 150  # pixels per second

# Agent colors and configs (centralized from AGENTS.md workspace)
AGENT_CONFIGS = {
    'builder': {
        'name': 'Builder',
        'color': (0, 212, 255),  # cyan - matching config/agents.json
        'icon': '👷',
        'role': 'Senior Full-Stack Dev',
        'badge_color': '#3498db'
    },
    'neo': {
        'name': 'Neo',
        'color': (255, 107, 53),  # orange - matching config/agents.json
        'icon': '🛠️',
        'role': 'Backend & Infra',
        'badge_color': '#9b59b6'
    },
    'hunter': {
        'name': 'Hunter',
        'color': (155, 89, 182),  # purple - matching config/agents.json
        'icon': '🎯',
        'role': 'Go-to-Market',
        'badge_color': '#e74c3c'
    },
    'madmen': {
        'name': 'Madmen',
        'color': (255, 215, 0),  # gold - matching config/agents.json
        'icon': '📢',
        'role': 'Marketing & Com',
        'badge_color': '#f39c12'
    },
    # Extended agents (from workspace definition)
    'main': {
        'name': 'Manager',
        'color': (46, 204, 113),
        'icon': '🎯',
        'role': 'Orchestration',
        'badge_color': '#2ecc71'
    }
}

# XP thresholds per level (can be overridden via AGENT_XP_LEVELS env var or config file)
try:
    import os
    import json
    _xp_config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'xp_levels.json')
    if os.path.exists(_xp_config_path):
        with open(_xp_config_path, 'r') as f:
            XP_LEVELS = json.load(f).get('levels', [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000])
    else:
        XP_LEVELS = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000]
except Exception:
    XP_LEVELS = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000]

def get_level_from_xp(xp: int) -> int:
    for i, threshold in enumerate(XP_LEVELS):
        if xp < threshold:
            return i
    return len(XP_LEVELS)

@dataclass
class Agent:
    agent_id: str
    name: str
    color: tuple
    icon: str
    role: str
    
    # Position and movement
    x: float
    y: float
    target_x: float = 0
    target_y: float = 0
    speed: float = AGENT_SPEED_DEFAULT  # pixels per second
    
    # State
    state: AgentState = AgentState.IDLE
    current_task: str = "En attente..."
    project: str = "none"
    
    # Gamification
    xp: int = 0
    level: int = 1
    badges: List[str] = field(default_factory=list)
    
    # Animation
    anim_time: float = 0
    bob_offset: float = 0
    
    # Pathfinding
    path: List[Tuple[float, float]] = field(default_factory=list)
    
    @property
    def rect(self) -> pygame.Rect:
        size = AGENT_SIZE
        return pygame.Rect(self.x - size//2, self.y - size//2, size, size)
    
    @property
    def screen_rect(self) -> pygame.Rect:
        size = AGENT_SIZE
        return pygame.Rect(self.x, self.y, size, size)
    
    def set_target(self, x: float, y: float, path: List[Tuple[float, float]] = None):
        self.target_x = x
        self.target_y = y
        self.state = AgentState.MOVING
        if path:
            self.path = path
            
    def move_towards(self, dt: float, target: Tuple[float, float]) -> bool:
        """Move towards target, returns True if arrived"""
        dx = target[0] - self.x
        dy = target[1] - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist < 5:
            self.x, self.y = target
            self.state = AgentState.IDLE
            return True
            
        # Normalize and move
        move = self.speed * dt
        if move >= dist:
            self.x, self.y = target
            self.state = AgentState.IDLE
            return True
            
        self.x += (dx / dist) * move
        self.y += (dy / dist) * move
        return False
        
    def update(self, dt: float):
        self.anim_time += dt
        self.bob_offset = math.sin(self.anim_time * 3) * 3
        
        if self.state == AgentState.MOVING:
            if self.path:
                arrived = self.move_towards(dt, self.path[0])
                if arrived:
                    self.path.pop(0)
                    if not self.path:
                        self.state = AgentState.IDLE
            else:
                self.move_towards(dt, (self.target_x, self.target_y))
                
    def render(self, screen: pygame.Surface, zoom: float = 1.0, offset_x: float = 0, offset_y: float = 0):
        # Transform position
        sx = self.x * zoom + offset_x
        sy = self.y * zoom + offset_y + self.bob_offset
        size = int(40 * zoom)
        
        # Draw selection ring
        if self.state == AgentState.MOVING:
            pygame.draw.circle(screen, (*self.color, 100), (int(sx), int(sy)), size + 8, 2)
        
        # Draw agent body (hexagon shape)
        points = []
        for i in range(6):
            angle = math.radians(60 * i - 30)
            px = sx + math.cos(angle) * size // 2
            py = sy + math.sin(angle) * size // 2
            points.append((px, py))
        
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, (255, 255, 255), points, 2)
        
        # Draw icon
        font = pygame.font.Font(None, int(24 * zoom))
        text = font.render(self.icon, True, (255, 255, 255))
        screen.blit(text, (sx - text.get_width()//2, sy - text.get_height()//2))
        
        # Draw level badge
        level_font = pygame.font.Font(None, int(14 * zoom))
        level_text = level_font.render(f"Lv.{self.level}", True, (255, 215, 0))
        pygame.draw.rect(screen, (0, 0, 0), (sx - 15, sy + size//2 - 5, 30, 16))
        screen.blit(level_text, (sx - 12, sy + size//2))
        
    def add_xp(self, amount: int):
        self.xp += amount
        new_level = get_level_from_xp(self.xp)
        if new_level > self.level:
            self.level = new_level
            return True  # Level up!
        return False
        
    def add_badge(self, badge: str):
        if badge not in self.badges:
            self.badges.append(badge)
            
    def to_dict(self) -> dict:
        return {
            'id': self.agent_id,
            'name': self.name,
            'status': self.state.value,
            'current_task': self.current_task,
            'project': self.project,
            'xp': self.xp,
            'level': self.level,
            'badges': self.badges,
            'position': {'x': self.x, 'y': self.y}
        }


class AgentManager:
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self._create_agents()
        
    def _create_agents(self):
        # Initial positions (center of their default zones)
        positions = {
            'builder': (250, 250),
            'neo': (750, 250),
            'hunter': (250, 500),
            'madmen': (750, 500),
            'main': (500, 375)  # Manager in center
        }
        
        for agent_id, config in AGENT_CONFIGS.items():
            x, y = positions[agent_id]
            self.agents[agent_id] = Agent(
                agent_id=agent_id,
                name=config['name'],
                color=config['color'],
                icon=config['icon'],
                role=config['role'],
                x=x, y=y,
                target_x=x, target_y=y
            )
            
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        return self.agents.get(agent_id)
        
    def update(self, dt: float, map_system):
        for agent in self.agents.values():
            agent.update(dt)
            # Keep in bounds
            agent.x = max(50, min(1200, agent.x))
            agent.y = max(50, min(650, agent.y))
            
    def move_agent_to_project(self, agent_id: str, project_name: str, map_system):
        agent = self.agents.get(agent_id)
        if not agent:
            return
            
        zone = map_system.get_zone_by_name(project_name)
        if zone:
            # Move to center of zone
            center_x = zone.rect.centerx
            center_y = zone.rect.centery
            agent.set_target(center_x, center_y)
            
    def assign_task(self, agent_id: str, task: str, project: str):
        agent = self.agents.get(agent_id)
        if agent:
            agent.current_task = task
            agent.project = project
            agent.state = AgentState.WORKING
            
    def complete_task(self, agent_id: str, xp_reward: int = 10):
        agent = self.agents.get(agent_id)
        if agent:
            leveled_up = agent.add_xp(xp_reward)
            agent.state = AgentState.IDLE
            agent.current_task = "En attente..."
            return leveled_up
        return False
        
    def get_all_data(self) -> dict:
        return {aid: agent.to_dict() for aid, agent in self.agents.items()}
