"""
Core UI System
HUD, panels, overlays, rendering helpers
"""
import pygame
from datetime import datetime
from typing import Optional, List, Tuple
from dataclasses import dataclass

# Colors
COLOR_BG = (10, 14, 23)
COLOR_PANEL = (20, 28, 40, 220)
COLOR_ACCENT = (0, 255, 136)
COLOR_TEXT = (255, 255, 255)
COLOR_TEXT_DIM = (150, 150, 150)
COLOR_DANGER = (255, 50, 50)
COLOR_SUCCESS = (0, 255, 136)
COLOR_WARNING = (255, 165, 0)

@dataclass
class Panel:
    x: int
    y: int
    width: int
    height: int
    title: str = ""
    color: tuple = COLOR_PANEL

class UIManager:
    def __init__(self, game):
        self.game = game
        self.notifications: List[Tuple[str, float, str]] = []  # (text, time_left, type)
        
    def add_notification(self, text: str, duration: float = 3.0, ntype: str = "info"):
        """Add a notification popup"""
        self.notifications.append((text, duration, ntype))
        
    def update(self, dt: float):
        # Update notification timers
        self.notifications = [(t, tt - dt, ntype) for t, tt, ntype in self.notifications if tt > 0]
        
    def render(self, screen: pygame.Surface):
        self.render_top_bar(screen)
        self.render_notifications(screen)
        
        # Render selected agent panel
        if self.game.selected_agent:
            self.render_agent_panel(screen, self.game.selected_agent)
            
    def render_top_bar(self, screen: pygame.Surface):
        """Render top HUD bar"""
        width = screen.get_width()
        
        # Background
        pygame.draw.rect(screen, (15, 20, 30), (0, 0, width, 40))
        pygame.draw.line(screen, COLOR_ACCENT, (0, 40), (width, 40), 1)
        
        # Title
        font = pygame.font.Font(None, 24)
        title = font.render("AGENTVIZ", True, COLOR_ACCENT)
        screen.blit(title, (20, 10))
        
        # View indicator
        view_name = self.game.current_view.upper()
        view_text = font.render(f"[{view_name}]", True, (100, 100, 100))
        screen.blit(view_text, (150, 10))
        
        # Time
        time_str = datetime.now().strftime("%H:%M")
        time_text = font.render(time_str, True, COLOR_TEXT)
        screen.blit(time_text, (width - 80, 10))
        
        # Zoom indicator
        zoom_text = font.render(f"Zoom: {self.game.zoom:.1f}x", True, (80, 80, 80))
        screen.blit(zoom_text, (width - 180, 10))
        
    def render_agent_panel(self, screen: pygame.Surface, agent_id: str):
        """Render selected agent detail panel"""
        agent = self.game.agents.get_agent(agent_id)
        if not agent:
            return
            
        # Panel position (right side)
        panel_x = screen.get_width() - 320
        panel_y = 60
        panel_w = 300
        panel_h = 350
        
        # Background
        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        pygame.draw.rect(screen, (20, 28, 40), panel_rect)
        pygame.draw.rect(screen, agent.color, panel_rect, 2)
        
        # Header
        font_large = pygame.font.Font(None, 32)
        font = pygame.font.Font(None, 22)
        font_small = pygame.font.Font(None, 18)
        
        # Agent icon and name
        icon_text = font_large.render(agent.icon, True, COLOR_TEXT)
        name_text = font.render(agent.name, True, agent.color)
        role_text = font_small.render(agent.role, True, COLOR_TEXT_DIM)
        
        screen.blit(icon_text, (panel_x + 20, panel_y + 15))
        screen.blit(name_text, (panel_x + 60, panel_y + 15))
        screen.blit(role_text, (panel_x + 60, panel_y + 38))
        
        # Level and XP
        level_text = font.render(f"Niveau {agent.level}", True, (255, 215, 0))
        screen.blit(level_text, (panel_x + 20, panel_y + 75))
        
        # XP bar
        self._render_xp_bar(screen, panel_x + 20, panel_y + 95, agent.xp, 260)
        
        # Status
        status_color = COLOR_SUCCESS if agent.state.value == "idle" else COLOR_WARNING
        if agent.state.value == "working":
            status_color = (0, 200, 255)
            
        status_text = font.render(f"Statut: {agent.state.value.upper()}", True, status_color)
        screen.blit(status_text, (panel_x + 20, panel_y + 120))
        
        # Current task
        task_label = font_small.render("Tâche en cours:", True, COLOR_TEXT_DIM)
        screen.blit(task_label, (panel_x + 20, panel_y + 150))
        
        task_text = font.render(agent.current_task[:35], True, COLOR_TEXT)
        screen.blit(task_text, (panel_x + 20, panel_y + 170))
        
        # Project
        project_text = font_small.render(f"Projet: {agent.project}", True, COLOR_TEXT_DIM)
        screen.blit(project_text, (panel_x + 20, panel_y + 200))
        
        # Badges
        badge_label = font_small.render("Badges:", True, COLOR_TEXT_DIM)
        screen.blit(badge_label, (panel_x + 20, panel_y + 230))
        
        badge_x = panel_x + 20
        badge_y = panel_y + 250
        for badge in agent.badges[:5]:
            badge_text = font.render(f"🏅 {badge}", True, (255, 215, 0))
            screen.blit(badge_text, (badge_x, badge_y))
            badge_y += 20
            
        if not agent.badges:
            none_text = font_small.render("Aucun badge", True, (60, 60, 60))
            screen.blit(none_text, (badge_x, badge_y))
            
        # Close hint
        hint = font_small.render("[ESC] Fermer", True, (80, 80, 80))
        screen.blit(hint, (panel_x + 20, panel_y + panel_h - 25))
        
    def _render_xp_bar(self, screen: pygame.Surface, x: int, y: int, xp: int, width: int = 200):
        """Render XP bar"""
        try:
            from systems.gamification import XP_LEVELS
        except ImportError:
            # Fallback si le module n'est pas disponible
            XP_LEVELS = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000]
        
        # Background
        pygame.draw.rect(screen, (30, 30, 40), (x, y, width, 16))
        
        # Fill based on level progress
        level = 0
        for i, threshold in enumerate(XP_LEVELS):
            if xp < threshold:
                level = i
                break
        else:
            level = len(XP_LEVELS)
            
        if level < len(XP_LEVELS) - 1:
            current_xp = xp - XP_LEVELS[level]
            next_xp = XP_LEVELS[level + 1] - XP_LEVELS[level]
            ratio = current_xp / next_xp if next_xp > 0 else 1
            pygame.draw.rect(screen, (255, 215, 0), (x, y, int(width * ratio), 16))
            
        # Border
        pygame.draw.rect(screen, (100, 100, 100), (x, y, width, 16), 1)
        
        # Text
        font = pygame.font.Font(None, 12)
        text = font.render(f"{xp} XP", True, (255, 255, 255))
        screen.blit(text, (x + width + 5, y + 2))
        
    def render_notifications(self, screen: pygame.Surface):
        """Render notification popups"""
        y = 60
        for text, time_left, ntype in self.notifications:
            color = COLOR_INFO = (0, 255, 136)
            if ntype == "warning":
                color = COLOR_WARNING
            elif ntype == "error":
                color = COLOR_DANGER
            elif ntype == "success":
                color = COLOR_SUCCESS
                
            # Background with alpha
            font = pygame.font.Font(None, 20)
            text_surface = font.render(text, True, color)
            width = text_surface.get_width() + 20
            height = text_surface.get_height() + 10
            
            # Draw
            pygame.draw.rect(screen, (20, 28, 40), (screen.get_width() - width - 20, y, width, height))
            pygame.draw.rect(screen, color, (screen.get_width() - width - 20, y, width, height), 1)
            screen.blit(text_surface, (screen.get_width() - width - 10, y + 5))
            
            y += height + 5
