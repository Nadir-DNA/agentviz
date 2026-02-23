"""
Gamification component - handles XP, levels, badges
"""
from typing import Set
from core.models.agent import Agent

XP_THRESHOLDS = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000]


class GamificationComponent:
    """Handles agent progression and rewards"""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self._earned_badges: Set[str] = set()
        
    def add_xp(self, amount: int) -> bool:
        """Add XP and check for level up"""
        self.agent.xp += amount
        new_level = self._calculate_level()
        
        if new_level > self.agent.level:
            self.agent.level = new_level
            return True  # Level up!
        return False
        
    def _calculate_level(self) -> int:
        """Calculate level from XP"""
        for level, threshold in enumerate(XP_THRESHOLDS):
            if self.agent.xp < threshold:
                return level
        return len(XP_THRESHOLDS)
        
    def add_badge(self, badge: str) -> bool:
        """Add a badge if not already owned"""
        if badge not in self._earned_badges:
            self._earned_badges.add(badge)
            self.agent.badges.append(badge)
            return True
        return False
        
    def get_next_level_xp(self) -> int:
        """XP needed for next level"""
        if self.agent.level < len(XP_THRESHOLDS):
            return XP_THRESHOLDS[self.agent.level]
        return XP_THRESHOLDS[-1] * 2
        
    def get_progress_to_next(self) -> float:
        """Progress percentage to next level"""
        if self.agent.level >= len(XP_THRESHOLDS):
            return 1.0
        prev = XP_THRESHOLDS[self.agent.level - 1] if self.agent.level > 0 else 0
        next_xp = XP_THRESHOLDS[self.agent.level]
        current = self.agent.xp
        return (current - prev) / (next_xp - prev)
