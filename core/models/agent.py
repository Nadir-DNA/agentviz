"""
Pure data models for AgentViz
"""
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class AgentState(Enum):
    IDLE = "idle"
    MOVING = "moving"
    WORKING = "working"
    WAITING = "waiting"


@dataclass(frozen=True)
class Vector2:
    x: float = 0.0
    y: float = 0.0
    
    def __add__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x - other.x, self.y - other.y)
    
    def distance_to(self, other: 'Vector2') -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


@dataclass
class Agent:
    """Pure data model for an agent"""
    agent_id: str
    name: str
    role: str
    icon: str = "🤖"
    color: str = "#00d4ff"
    
    # Position
    position: Vector2 = field(default_factory=Vector2)
    
    # State
    state: AgentState = AgentState.IDLE
    current_task: str = "En attente..."
    project: str = "none"
    
    # Gamification
    level: int = 1
    xp: int = 0
    badges: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            'id': self.agent_id,
            'name': self.name,
            'role': self.role,
            'icon': self.icon,
            'color': self.color,
            'position': {'x': self.position.x, 'y': self.position.y},
            'state': self.state.value,
            'current_task': self.current_task,
            'project': self.project,
            'level': self.level,
            'xp': self.xp,
            'badges': self.badges
        }


@dataclass
class Project:
    """Project data model"""
    project_id: str
    name: str
    description: str = ""
    status: str = "pending"
    assigned_agents: List[str] = field(default_factory=list)
