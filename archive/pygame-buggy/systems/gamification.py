"""
Systems - Gamification
XP, levels, badges, particles, animations
"""
import pygame
import math
import random
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

class ParticleType(Enum):
    TRAIL = "trail"
    LEVEL_UP = "level_up"
    TASK_COMPLETE = "task_complete"
    XP_GAIN = "xp_gain"

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple
    size: float
    type: ParticleType
    
    def update(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        self.vy += 50 * dt  # gravity
        
    def is_alive(self) -> bool:
        return self.life > 0
        
    def render(self, screen: pygame.Surface):
        alpha = int(255 * (self.life / self.max_life))
        size = self.size * (self.life / self.max_life)
        
        if size > 0:
            pygame.draw.circle(screen, (*self.color, alpha), (int(self.x), int(self.y)), int(size))

@dataclass
class Badge:
    id: str
    name: str
    description: str
    icon: str
    color: tuple
    unlocked: bool = False

# Badge definitions
BADGE_DEFINITIONS = {
    'first_commit': Badge('first_commit', 'First Blood', 'Premier commit effectué', '🗡️', (255, 215, 0)),
    'speedrunner': Badge('speedrunner', 'Speedrunner', 'Tâche terminée en <5min', '⚡', (0, 255, 255)),
    'night_owl': Badge('night_owl', 'Night Owl', 'Travail après 22h', '🦉', (100, 100, 200)),
    'early_bird': Badge('early_bird', 'Early Bird', 'Travail avant 7h', '🌅', (255, 200, 0)),
    'workaholic': Badge('workaholic', 'Workaholic', '10 tâches en une journée', '🔥', (255, 50, 50)),
    'veilleur': Badge('veilleur', 'Veilleur Tech', '5 veilles effectuées', '🔭', (50, 200, 50)),
    'reviewer': Badge('reviewer', 'Code Reviewer', '10 reviews effectuées', '👀', (200, 50, 200)),
    'multi': Badge('multi', 'Multi-tasker', '3 tâches simultanées', '🎭', (255, 150, 0)),
    'mentor': Badge('mentor', 'Mentor', 'Aide un autre agent', '🎓', (150, 100, 50)),
    'perfectionist': Badge('perfectionist', 'Perfectionist', 'Code sans dette technique', '💎', (0, 255, 150))
}

# XP rewards
XP_TASK_COMPLETE = 10
XP_CODE_REVIEW = 5
XP_VEILLE = 8
XP_BUG_FIXED = 15
XP_FEATURE = 12

# Level thresholds
XP_LEVELS = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000]
LEVEL_TITLES = [
    "Novice", "Apprenti", "Compagnon", "Expert", "Maître",
    "Grand Maître", "Légende", "Mythique", "Divin", "Transcendant"
]

class GamificationSystem:
    def __init__(self):
        self.particles: List[Particle] = []
        self.badges: Dict[str, Badge] = BADGE_DEFINITIONS.copy()
        self.score_total: int = 0
        self.tasks_completed_today: int = 0
        self.last_reset_date: str = ""
        
        # Animation states
        self.level_up_pending: Optional[Dict] = None
        self.level_up_timer: float = 0
        
    def spawn_particles(self, x: float, y: float, ptype: ParticleType, count: int = 10):
        """Spawn particles at position"""
        colors = {
            ParticleType.TRAIL: [(0, 255, 136), (0, 200, 255)],
            ParticleType.LEVEL_UP: [(255, 215, 0), (255, 255, 0), (255, 150, 0)],
            ParticleType.TASK_COMPLETE: [(0, 255, 136), (50, 255, 150)],
            ParticleType.XP_GAIN: [(255, 215, 0), (255, 255, 200)]
        }
        
        for _ in range(count):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(50, 150)
            
            color = random.choice(colors.get(ptype, [(255, 255, 255)]))
            
            self.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 50,
                life=1.0,
                max_life=1.0,
                color=color,
                size=random.uniform(2, 5),
                type=ptype
            ))
            
    def spawn_trail(self, x: float, y: float):
        """Spawn trail particles (less intense)"""
        self.spawn_particles(x, y, ParticleType.TRAIL, 3)
        
    def spawn_level_up(self, x: float, y: float):
        """Spawn level up celebration"""
        self.spawn_particles(x, y, ParticleType.LEVEL_UP, 30)
        
    def spawn_task_complete(self, x: float, y: float):
        """Spawn task complete celebration"""
        self.spawn_particles(x, y, ParticleType.TASK_COMPLETE, 15)
        
    def spawn_xp_gain(self, x: float, y: float, amount: int):
        """Spawn XP gain floating text effect"""
        # XP gain is handled as particles
        self.spawn_particles(x, y, ParticleType.XP_GAIN, amount // 2)
        
    def update(self, dt: float):
        # Update particles
        self.particles = [p for p in self.particles if p.update(dt) or p.is_alive()]
        
        # Level up animation timer
        if self.level_up_timer > 0:
            self.level_up_timer -= dt
            
    def get_level_from_xp(self, xp: int) -> int:
        for i, threshold in enumerate(XP_LEVELS):
            if xp < threshold:
                return i
        return len(XP_LEVELS)
        
    def get_level_title(self, level: int) -> str:
        if 0 <= level < len(LEVEL_TITLES):
            return LEVEL_TITLES[level]
        return "Transcendant"
        
    def get_xp_to_next_level(self, xp: int) -> tuple:
        """Returns (current_xp_in_level, xp_needed_for_next)"""
        level = self.get_level_from_xp(xp)
        if level >= len(XP_LEVELS):
            return (0, 0)
        
        current_threshold = XP_LEVELS[level]
        next_threshold = XP_LEVELS[level + 1]
        
        return (xp - current_threshold, next_threshold - current_threshold)
        
    def check_badge_unlock(self, agent_id: str, badge_id: str) -> bool:
        """Check and unlock badge if conditions met"""
        if badge_id in self.badges:
            badge = self.badges[badge_id]
            if not badge.unlocked:
                badge.unlocked = True
                return True
        return False
        
    def get_unlocked_badges(self) -> List[Badge]:
        return [b for b in self.badges.values() if b.unlocked]
        
    def get_locked_badges(self) -> List[Badge]:
        return [b for b in self.badges.values() if not b.unlocked]
        
    def render_particles(self, screen: pygame.Surface):
        for particle in self.particles:
            particle.render(screen)
            
    def render_xp_bar(self, screen: pygame.Surface, x: int, y: int, xp: int, width: int = 200):
        """Render XP progress bar"""
        level = self.get_level_from_xp(xp)
        current_xp, needed_xp = self.get_xp_to_next_level(xp)
        
        # Background
        pygame.draw.rect(screen, (30, 30, 40), (x, y, width, 20))
        
        # Fill
        if needed_xp > 0:
            fill_ratio = current_xp / needed_xp
            pygame.draw.rect(screen, (255, 215, 0), (x, y, int(width * fill_ratio), 20))
            
        # Border
        pygame.draw.rect(screen, (100, 100, 100), (x, y, width, 20), 2)
        
        # Text
        font = pygame.font.Font(None, 16)
        text = font.render(f"Lv.{level} {current_xp}/{needed_xp} XP", True, (255, 255, 255))
        screen.blit(text, (x + 5, y + 2))
        
    def get_team_score(self) -> int:
        """Calculate total team score (sum of all XP)"""
        return self.score_total
