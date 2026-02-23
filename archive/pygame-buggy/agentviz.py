"""
AgentViz - Game Core
Main game loop and rendering
"""
import pygame
import sys
import os
from typing import Optional

# Colors
COLOR_BG = (10, 14, 23)
COLOR_ACCENT = (0, 255, 136)
COLOR_TEXT = (255, 255, 255)
COLOR_ZONE_BORDER = (0, 255, 136)
COLOR_ZONE_FILL = (26, 35, 50)
COLOR_PANEL = (20, 28, 40, 220)

# Agent colors (centralized from core/agents.py AGENT_CONFIGS)
AGENT_COLORS = {
    'builder': (52, 152, 219),
    'neo': (155, 89, 182),
    'hunter': (231, 76, 60),
    'madmen': (243, 156, 18),
    'main': (46, 204, 113)
}


def _safe_import(module_name: str, class_name: str = None):
    """Safely import a module with fallback"""
    try:
        module = __import__(module_name, fromlist=[class_name] if class_name else [])
        return getattr(module, class_name) if class_name else module
    except ImportError as e:
        print(f"[WARNING] Failed to import {module_name}: {e}")
        return None


class Game:
    def __init__(self, width: int = 1280, height: int = 720):
        pygame.init()
        pygame.display.set_caption("AgentViz - OpenClaw Mission Control")
        
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False
        
        # View
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        
        # State
        self.current_view = 'map'  # map, monitor, planning, office
        self.selected_agent: Optional[str] = None
        
        # Import modules with error handling
        Map = _safe_import('core.map', 'Map')
        AgentManager = _safe_import('core.agents', 'AgentManager')
        UIManager = _safe_import('core.ui', 'UIManager')
        
        if not all([Map, AgentManager, UIManager]):
            print("[ERROR] Failed to load required modules. Exiting.")
            pygame.quit()
            sys.exit(1)
        
        self.map = Map(width, height)
        self.agents = AgentManager()
        self.ui = UIManager(self)
        
        # Optional modules (instantiate if class)
        self.monitor = _safe_import('systems.monitor', 'Monitor')
        self.planning = _safe_import('systems.planning', 'PlanningSystem')
        self.gamification = _safe_import('systems.gamification', 'GamificationSystem')
        self.office_view = _safe_import('systems.office', 'OfficeView')
        
        # Instantiate if they are classes (not None)
        if self.monitor and isinstance(self.monitor, type):
            self.monitor = self.monitor()
        if self.planning and isinstance(self.planning, type):
            self.planning = self.planning()
        if self.office_view and isinstance(self.office_view, type):
            self.office_view = self.office_view(self)
        
        # Load data if modules available
        if self.monitor:
            self.monitor.load_status()
        if self.planning:
            self.planning.load_crons()
        
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_click(event.pos)
                
            elif event.type == pygame.MOUSEWHEEL:
                self.handle_zoom(event.y)
                
            elif event.type == pygame.VIDEORESIZE:
                self.width, self.height = event.w, event.h
                self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                
    def handle_keydown(self, event):
        keys = pygame.key.get_pressed()
        
        # View switching
        if event.key == pygame.K_m:
            self.current_view = 'monitor' if self.current_view != 'monitor' else 'map'
        elif event.key == pygame.K_p:
            self.current_view = 'planning' if self.current_view != 'planning' else 'map'
        elif event.key == pygame.K_o:
            self.current_view = 'office' if self.current_view != 'office' else 'map'
        elif event.key == pygame.K_ESCAPE:
            self.selected_agent = None
            
        # Agent selection
        agent_keys = {pygame.K_1: 'builder', pygame.K_2: 'neo', 
                      pygame.K_3: 'hunter', pygame.K_4: 'madmen'}
        if event.key in agent_keys:
            self.selected_agent = agent_keys[event.key]
            
        # Zoom
        elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
            self.zoom = min(2.0, self.zoom + 0.1)
        elif event.key == pygame.K_MINUS:
            self.zoom = max(0.5, self.zoom - 0.1)
            
        # Pause
        elif event.key == pygame.K_SPACE:
            self.paused = not self.paused
            
    def handle_click(self, pos):
        # Transform click based on zoom/offset
        transform_x = (pos[0] - self.offset_x) / self.zoom
        transform_y = (pos[1] - self.offset_y) / self.zoom
        
        if self.current_view == 'map':
            # Check agent clicks
            for agent_id, agent in self.agents.agents.items():
                if agent.rect.collidepoint(transform_x, transform_y):
                    self.selected_agent = agent_id
                    return
                    
            # Check zone clicks
            for zone in self.map.zones:
                if zone.rect.collidepoint(transform_x, transform_y):
                    self.map.select_zone(zone)
                    return
                    
    def handle_zoom(self, direction):
        self.zoom = min(2.0, max(0.5, self.zoom + direction * 0.1))
        
    def update(self, dt: float):
        if self.paused:
            return
            
        # Update agents
        self.agents.update(dt, self.map)
        
        # Update systems (check if available)
        if self.monitor:
            self.monitor.update()
        if self.planning:
            self.planning.update(dt)
        if self.office_view:
            self.office_view.update(dt, self.agents)
        
    def render(self):
        self.screen.fill(COLOR_BG)
        
        if self.current_view == 'map':
            self.render_map()
        elif self.current_view == 'monitor' and self.monitor:
            self.monitor.render(self.screen)
        elif self.current_view == 'planning' and self.planning:
            self.planning.render(self.screen)
        elif self.current_view == 'office' and self.office_view:
            self.office_view.render(self.screen)
            
        # Render UI overlay
        self.ui.render(self.screen)
        
        pygame.display.flip()
        
    def render_map(self):
        # Apply zoom transform
        scaled_width = int(self.width * self.zoom)
        scaled_height = int(self.height * self.zoom)
        
        # Draw zones
        for zone in self.map.zones:
            scaled_rect = pygame.Rect(
                int(zone.rect.x * self.zoom + self.offset_x),
                int(zone.rect.y * self.zoom + self.offset_y),
                int(zone.rect.width * self.zoom),
                int(zone.rect.height * self.zoom)
            )
            pygame.draw.rect(self.screen, COLOR_ZONE_FILL, scaled_rect)
            pygame.draw.rect(self.screen, COLOR_ZONE_BORDER, scaled_rect, 2)
            
            # Zone name
            font = pygame.font.Font(None, 24)
            text = font.render(zone.name, True, COLOR_ACCENT)
            self.screen.blit(text, (scaled_rect.x + 10, scaled_rect.y + 10))
            
        # Draw agents
        for agent in self.agents.agents.values():
            agent.render(self.screen, self.zoom, self.offset_x, self.offset_y)
            
    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            
            self.handle_input()
            self.update(dt)
            self.render()
            
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    Game().run()
