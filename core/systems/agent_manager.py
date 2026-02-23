"""
Agent Manager - coordinates all agents
"""
from typing import Dict, Optional, List
from core.models.agent import Agent, Vector2, AgentState
from core.components.movement import MovementComponent
from core.components.gamification import GamificationComponent
from core.components.task import TaskComponent, Task
import json
import os


class AgentManager:
    """Manages all agents in the system"""
    
    def __init__(self, config_path: str = "config/agents.json"):
        self._agents: Dict[str, Agent] = {}
        self._movements: Dict[str, MovementComponent] = {}
        self._gamification: Dict[str, GamificationComponent] = {}
        self._tasks: Dict[str, TaskComponent] = {}
        self._config_path = config_path
        
        self._load_config()
        
    def _load_config(self):
        """Load agent configurations"""
        if not os.path.exists(self._config_path):
            return
            
        with open(self._config_path) as f:
            config = json.load(f)
            
        for agent_id, agent_config in config.get('agents', {}).items():
            pos = agent_config.get('defaultPosition', [500, 375])
            agent = Agent(
                agent_id=agent_id,
                name=agent_config.get('name', agent_id),
                role=agent_config.get('role', ''),
                icon=agent_config.get('icon', '🤖'),
                color=agent_config.get('color', '#00d4ff'),
                position=Vector2(pos[0], pos[1])
            )
            self._agents[agent_id] = agent
            self._movements[agent_id] = MovementComponent(agent)
            self._gamification[agent_id] = GamificationComponent(agent)
            self._tasks[agent_id] = TaskComponent(agent)
            
            # Connect task completion to XP
            def on_complete(xp, aid=agent_id):
                self._gamification[aid].add_xp(xp)
            self._tasks[agent_id].set_on_complete_callback(on_complete)
            
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID"""
        return self._agents.get(agent_id)
        
    def get_all_agents(self) -> Dict[str, Agent]:
        """Get all agents"""
        return self._agents.copy()
        
    def update(self, dt: float):
        """Update all agents"""
        for agent_id, agent in self._agents.items():
            # Update movement
            movement = self._movements[agent_id]
            if movement.is_moving:
                arrived = movement.update(dt)
                if arrived:
                    agent.state = AgentState.IDLE
                    
            # Clamp to bounds
            movement.clamp_to_bounds(50, 50, 1200, 650)
            
    def move_agent_to(self, agent_id: str, x: float, y: float):
        """Move agent to position"""
        if agent_id in self._movements:
            self._movements[agent_id].set_target(Vector2(x, y))
            self._agents[agent_id].state = AgentState.MOVING
            
    def assign_task(self, agent_id: str, task: Task, project: str = "none"):
        """Assign task to agent"""
        if agent_id in self._tasks:
            self._tasks[agent_id].assign_task(task, project)
            
    def complete_task(self, agent_id: str) -> int:
        """Complete current task, returns XP earned"""
        if agent_id in self._tasks:
            return self._tasks[agent_id].complete_task()
        return 0
        
    def get_efficiency(self) -> float:
        """Calculate global efficiency (0-1)"""
        if not self._agents:
            return 0.0
        working = sum(1 for a in self._agents.values() 
                       if a.state == AgentState.WORKING)
        return working / len(self._agents)
        
    def to_dict(self) -> dict:
        """Export all agents as dict"""
        return {aid: agent.to_dict() for aid, agent in self._agents.items()}
