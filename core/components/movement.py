"""
Movement component - handles agent navigation
"""
from typing import List, Optional
from core.models.agent import Agent, Vector2

AGENT_SPEED = 150  # pixels per second
ARRIVAL_THRESHOLD = 5.0


class MovementComponent:
    """Handles agent movement and pathfinding"""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self._target: Optional[Vector2] = None
        self._path: List[Vector2] = []
        self._speed: float = AGENT_SPEED
        
    @property
    def is_moving(self) -> bool:
        return self._target is not None or len(self._path) > 0
        
    def set_target(self, target: Vector2, path: Optional[List[Vector2]] = None):
        """Set movement target with optional path"""
        self._target = target
        self._path = path or []
        
    def set_speed(self, speed: float):
        """Update movement speed"""
        self._speed = speed
        
    def update(self, dt: float) -> bool:
        """
        Update position based on delta time
        Returns True if arrived at destination
        """
        if not self.is_moving:
            return False
            
        # Follow path if available
        if self._path:
            current_target = self._path[0]
            arrived = self._move_towards(current_target, dt)
            
            if arrived:
                self._path.pop(0)
                if not self._path:
                    self._target = None
                    return True
            return False
            
        # Direct movement to target
        if self._target:
            arrived = self._move_towards(self._target, dt)
            if arrived:
                self._target = None
            return arrived
            
        return False
        
    def _move_towards(self, target: Vector2, dt: float) -> bool:
        """Move towards target point"""
        current = self.agent.position
        distance = current.distance_to(target)
        
        if distance < ARRIVAL_THRESHOLD:
            # Arrived
            return True
            
        # Calculate movement
        move_distance = self._speed * dt
        
        if move_distance >= distance:
            # Will arrive this frame
            self.move_to(target)
            return True
            
        # Move towards target
        direction = Vector2(
            (target.x - current.x) / distance,
            (target.y - current.y) / distance
        )
        new_pos = Vector2(
            current.x + direction.x * move_distance,
            current.y + direction.y * move_distance
        )
        self.move_to(new_pos)
        return False
        
    def move_to(self, position: Vector2):
        """Immediately set position"""
        self.agent.position = position
        
    def stop(self):
        """Stop movement"""
        self._target = None
        self._path = []
        
    def clamp_to_bounds(self, min_x: float, min_y: float, max_x: float, max_y: float):
        """Keep agent within bounds"""
        self.agent.position = Vector2(
            max(min_x, min(max_x, self.agent.position.x)),
            max(min_y, min(max_y, self.agent.position.y))
        )
