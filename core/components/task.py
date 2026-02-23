"""
Task component - manages agent tasks
"""
from typing import Optional, Callable
from core.models.agent import Agent, AgentState


class Task:
    """Represents a task"""
    
    def __init__(self, name: str, description: str = "", xp_reward: int = 10):
        self.name = name
        self.description = description
        self.xp_reward = xp_reward
        self.progress = 0.0
        self.is_complete = False
        
    def update_progress(self, amount: float):
        """Update task progress (0-100%)"""
        self.progress = min(100.0, max(0.0, self.progress + amount))
        if self.progress >= 100:
            self.is_complete = True
            
    def complete(self) -> int:
        """Mark task as complete and return XP reward"""
        self.is_complete = True
        self.progress = 100.0
        return self.xp_reward


class TaskComponent:
    """Manages agent tasks"""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self._current_task: Optional[Task] = None
        self._task_history: list = []
        self._on_task_complete: Optional[Callable] = None
        
    @property
    def has_task(self) -> bool:
        return self._current_task is not None
        
    @property
    def current_task(self) -> Optional[Task]:
        return self._current_task
        
    def assign_task(self, task: Task, project: str = "none"):
        """Assign a new task to agent"""
        self._current_task = task
        self.agent.current_task = task.name
        self.agent.project = project
        self.agent.state = AgentState.WORKING
        
    def update_progress(self, amount: float):
        """Update current task progress"""
        if self._current_task:
            self._current_task.update_progress(amount)
            
    def complete_task(self) -> int:
        """
        Complete current task
        Returns XP reward
        """
        if not self._current_task:
            return 0
            
        xp = self._current_task.complete()
        self._task_history.append({
            'task': self._current_task.name,
            'project': self.agent.project,
            'xp_earned': xp
        })
        
        self._current_task = None
        self.agent.current_task = "En attente..."
        self.agent.state = AgentState.IDLE
        
        if self._on_task_complete:
            self._on_task_complete(xp)
            
        return xp
        
    def set_on_complete_callback(self, callback: Callable[[int], None]):
        """Set callback for task completion"""
        self._on_task_complete = callback
        
    def get_task_count(self) -> int:
        """Get number of completed tasks"""
        return len(self._task_history)
