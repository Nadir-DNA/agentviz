"""
Office View System - Digital Office with 4 Workstations
Style: Ralv.ai inspired - clean, modern, real-time agent monitoring
"""
import pygame
import math
from typing import Dict, Optional
from dataclasses import dataclass

# Colors
COLOR_BG = (15, 20, 30)
COLOR_OFFICE_FLOOR = (25, 32, 45)
COLOR_DESK = (40, 50, 65)
COLOR_DESK_TOP = (55, 65, 80)
COLOR_MONITOR = (30, 40, 55)
COLOR_MONITOR_SCREEN = (0, 180, 100)

# Status colors
STATUS_WORKING = (0, 255, 136)      # Green - working
STATUS_IDLE = (255, 165, 0)          # Orange - idle  
STATUS_BLOCKED = (255, 50, 50)       # Red - blocked

# UI Colors
COLOR_ACCENT = (0, 255, 136)
COLOR_TEXT = (255, 255, 255)
COLOR_TEXT_DIM = (120, 130, 150)
COLOR_PANEL = (20, 28, 40, 230)

@dataclass
class Workstation:
    """Individual workstation for one agent"""
    x: int
    y: int
    width: int = 280
    height: int = 200
    
    # Agent info
    agent_id: str = ""
    agent_name: str = ""
    agent_icon: str = "🤖"
    agent_color: tuple = (100, 100, 100)
    agent_role: str = ""
    
    # Status
    status: str = "idle"  # working, idle, blocked
    current_task: str = "En attente..."
    task_progress: float = 0.0
    
    # Animation
    typing_anim: float = 0.0
    screen_flicker: float = 0.0


class OfficeView:
    """Office view with 4 workstations"""
    
    def __init__(self, width: int = 1280, height: int = 720):
        self.width = width
        self.height = height
        
        # Create 4 workstations in a 2x2 grid
        self.workstations: Dict[str, Workstation] = {}
        self._create_workstations()
        
        # Efficiency bar
        self.efficiency: float = 0.75
        self.target_efficiency: float = 0.75
        
    def _create_workstations(self):
        """Create 4 workstations for Builder, Neo, Hunter, Madmen"""
        # Grid positions (2x2)
        spacing_x = 320
        spacing_y = 240
        start_x = 180
        start_y = 120
        
        positions = [
            ('builder', 0, 0),
            ('neo', 1, 0),
            ('hunter', 0, 1),
            ('madmen', 1, 1)
        ]
        
        for agent_id, col, row in positions:
            x = start_x + col * spacing_x
            y = start_y + row * spacing_y
            self.workstations[agent_id] = Workstation(x, y, agent_id=agent_id)
            
    def update_workstation(self, agent_id: str, data: dict):
        """Update workstation with agent data"""
        if agent_id not in self.workstations:
            return
            
        ws = self.workstations[agent_id]
        
        ws.agent_name = data.get('name', agent_id)
        ws.agent_role = data.get('role', '')
        ws.current_task = data.get('current_task', 'En attente...')
        ws.status = data.get('status', 'idle')
        
        # Get agent color from config
        from core.agents import AGENT_CONFIGS
        if agent_id in AGENT_CONFIGS:
            ws.agent_color = AGENT_CONFIGS[agent_id]['color']
            ws.agent_icon = AGENT_CONFIGS[agent_id]['icon']
            ws.agent_role = AGENT_CONFIGS[agent_id]['role']
            
    def update(self, dt: float, agent_manager):
        """Update office view state"""
        # Update each workstation from agent data
        for agent_id, agent in agent_manager.agents.items():
            if agent_id in self.workstations:
                ws = self.workstations[agent_id]
                ws.agent_name = agent.name
                ws.agent_icon = agent.icon
                ws.agent_color = agent.color
                ws.agent_role = agent.role
                ws.current_task = agent.current_task
                
                # Map agent state to status
                if agent.state.value == 'working':
                    ws.status = 'working'
                    ws.task_progress = min(1.0, ws.task_progress + dt * 0.1)  # Simulate progress
                elif agent.state.value == 'waiting':
                    ws.status = 'blocked'
                    ws.task_progress = max(0, ws.task_progress - dt * 0.05)
                else:
                    ws.status = 'idle'
                    ws.task_progress = max(0, ws.task_progress - dt * 0.02)
                    
                # Animation
                ws.typing_anim += dt
                ws.screen_flicker += dt * 10
                
        # Calculate global efficiency
        working_count = sum(1 for ws in self.workstations.values() if ws.status == 'working')
        self.efficiency = working_count / 4.0
        
    def render(self, screen: pygame.Surface):
        """Render the office view"""
        screen.fill(COLOR_BG)
        
        # Draw office background
        self._render_background(screen)
        
        # Draw header with efficiency
        self._render_header(screen)
        
        # Draw workstations
        for ws in self.workstations.values():
            self._render_workstation(screen, ws)
            
        # Draw floor details
        self._render_floor(screen)
        
    def _render_background(self, screen: pygame.Surface):
        """Draw office background elements"""
        # Subtle grid pattern
        grid_size = 40
        for x in range(0, self.width, grid_size):
            pygame.draw.line(screen, (20, 25, 35), (x, 0), (x, self.height))
        for y in range(0, self.height, grid_size):
            pygame.draw.line(screen, (20, 25, 35), (0, y), (self.width, y))
            
        # Ambient glow in corners
        pygame.draw.circle(screen, (0, 50, 30, 30), (0, 0), 200)
        pygame.draw.circle(screen, (0, 50, 30, 30), (self.width, 0), 200)
        pygame.draw.circle(screen, (0, 50, 30, 30), (0, self.height), 200)
        pygame.draw.circle(screen, (0, 50, 30, 30), (self.width, self.height), 200)
        
    def _render_header(self, screen: pygame.Surface):
        """Render header with title and efficiency bar"""
        # Header background
        pygame.draw.rect(screen, (10, 15, 25), (0, 0, self.width, 70))
        pygame.draw.line(screen, COLOR_ACCENT, (0, 70), (self.width, 70), 2)
        
        # Title
        font_title = pygame.font.Font(None, 36)
        title = font_title.render("🏢 BUREAU DIGITAL", True, COLOR_ACCENT)
        screen.blit(title, (30, 20))
        
        # Subtitle
        font_sub = pygame.font.Font(None, 18)
        subtitle = font_sub.render("Mission Control - Vue temps réel", True, COLOR_TEXT_DIM)
        screen.blit(subtitle, (30, 48))
        
        # Efficiency bar
        self._render_efficiency_bar(screen)
        
    def _render_efficiency_bar(self, screen: pygame.Surface):
        """Render global efficiency bar"""
        bar_x = self.width - 350
        bar_y = 25
        bar_width = 250
        bar_height = 24
        
        # Background
        pygame.draw.rect(screen, (30, 40, 50), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, (60, 70, 90), (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Fill based on efficiency
        fill_width = int(bar_width * self.efficiency)
        
        # Color gradient based on efficiency
        if self.efficiency >= 0.75:
            fill_color = STATUS_WORKING
        elif self.efficiency >= 0.5:
            fill_color = STATUS_IDLE
        else:
            fill_color = STATUS_BLOCKED
            
        if fill_width > 0:
            pygame.draw.rect(screen, fill_color, (bar_x + 2, bar_y + 2, fill_width - 4, bar_height - 4))
            
        # Text
        font = pygame.font.Font(None, 20)
        eff_text = font.render(f"EFFICIENCE: {int(self.efficiency * 100)}%", True, COLOR_TEXT)
        screen.blit(eff_text, (bar_x + 10, bar_y + 4))
        
        # Legend
        legend_y = bar_y + bar_height + 5
        font_small = pygame.font.Font(None, 14)
        
        # Working indicator
        pygame.draw.circle(screen, STATUS_WORKING, (bar_x + 10, legend_y + 5), 5)
        leg1 = font_small.render("Travail", True, (100, 100, 100))
        screen.blit(leg1, (bar_x + 20, legend_y))
        
        # Idle indicator
        pygame.draw.circle(screen, STATUS_IDLE, (bar_x + 100, legend_y + 5), 5)
        leg2 = font_small.render("Idle", True, (100, 100, 100))
        screen.blit(leg2, (bar_x + 110, legend_y))
        
        # Blocked indicator
        pygame.draw.circle(screen, STATUS_BLOCKED, (bar_x + 160, legend_y + 5), 5)
        leg3 = font_small.render("Bloqué", True, (100, 100, 100))
        screen.blit(leg3, (bar_x + 170, legend_y))
        
    def _render_workstation(self, screen: pygame.Surface, ws: Workstation):
        """Render a single workstation"""
        x, y = ws.x, ws.y
        
        # Status color
        if ws.status == 'working':
            status_color = STATUS_WORKING
        elif ws.status == 'idle':
            status_color = STATUS_IDLE
        else:
            status_color = STATUS_BLOCKED
            
        # Desk shadow
        pygame.draw.rect(screen, (10, 15, 25), (x + 10, y + 10, ws.width, ws.height))
        
        # Desk body
        pygame.draw.rect(screen, COLOR_DESK, (x, y, ws.width, ws.height))
        
        # Status indicator strip (left side)
        pygame.draw.rect(screen, status_color, (x, y, 6, ws.height))
        
        # Desk top surface
        pygame.draw.rect(screen, COLOR_DESK_TOP, (x + 6, y, ws.width - 6, 15))
        
        # Monitor
        self._render_monitor(screen, ws, x + 20, y - 30)
        
        # Agent avatar
        self._render_agent_avatar(screen, ws, x + ws.width - 70, y + 60)
        
        # Task panel
        self._render_task_panel(screen, ws, x + 20, y + 80)
        
        # Name plate
        self._render_name_plate(screen, ws, x, y + ws.height - 30)
        
    def _render_monitor(self, screen: pygame.Surface, ws: Workstation, x: int, y: int):
        """Render monitor with screen content"""
        monitor_w = 180
        monitor_h = 110
        
        # Monitor bezel
        pygame.draw.rect(screen, (25, 35, 45), (x, y, monitor_w, monitor_h))
        pygame.draw.rect(screen, (40, 50, 65), (x, y, monitor_w, monitor_h), 2)
        
        # Screen
        screen_x = x + 8
        screen_y = y + 8
        screen_w = monitor_w - 16
        screen_h = monitor_h - 20
        
        # Screen background (dark)
        pygame.draw.rect(screen, (10, 15, 20), (screen_x, screen_y, screen_w, screen_h))
        
        # Screen content based on status
        if ws.status == 'working':
            # Animated code/activity
            self._render_working_screen(screen, ws, screen_x, screen_y, screen_w, screen_h)
        elif ws.status == 'idle':
            # Idle screen - dim
            pygame.draw.rect(screen, (20, 60, 40), (screen_x, screen_y, screen_w, screen_h))
            font = pygame.font.Font(None, 16)
            text = font.render("⏸️ En attente", True, (100, 120, 100))
            screen.blit(text, (screen_x + 20, screen_y + screen_h // 2 - 8))
        else:
            # Blocked - error red
            pygame.draw.rect(screen, (60, 20, 20), (screen_x, screen_y, screen_w, screen_h))
            font = pygame.font.Font(None, 16)
            text = font.render("⚠️ Bloqué", True, (200, 80, 80))
            screen.blit(text, (screen_x + 20, screen_y + screen_h // 2 - 8))
            
        # Monitor stand
        pygame.draw.rect(screen, (40, 50, 65), (x + monitor_w // 2 - 15, y + monitor_h, 30, 20))
        pygame.draw.rect(screen, (30, 40, 50), (x + monitor_w // 2 - 30, y + monitor_h + 15, 60, 8))
        
    def _render_working_screen(self, screen: pygame.Surface, ws: Workstation, x: int, y: int, w: int, h: int):
        """Render animated working screen"""
        # Base green tint
        pygame.draw.rect(screen, (0, 40, 25), (x, y, w, h))
        
        # Simulated code lines
        font = pygame.font.Font(None, 12)
        y_offset = y + 10
        line_colors = [(0, 200, 120), (0, 180, 100), (0, 160, 90)]
        
        for i in range(5):
            # Animated cursor blink
            if int(ws.screen_flicker) % 2 == 0:
                color = line_colors[i % 3]
            else:
                color = (0, 100, 60)
                
            pygame.draw.rect(screen, color, (x + 10, y_offset, 4, 8))
            pygame.draw.rect(screen, (80, 90, 70), (x + 18, y_offset, 60 + (i * 10), 8))
            y_offset += 14
            
        # Progress bar at bottom
        bar_y = y + h - 20
        pygame.draw.rect(screen, (20, 30, 25), (x + 10, bar_y, w - 20, 12))
        
        # Progress fill
        if ws.task_progress > 0:
            pygame.draw.rect(screen, (0, 255, 136), (x + 10, bar_y, int((w - 20) * ws.task_progress), 12))
            
        # Percentage text
        font_small = pygame.font.Font(None, 10)
        pct = font_small.render(f"{int(ws.task_progress * 100)}%", True, (200, 200, 200))
        screen.blit(pct, (x + w // 2 - 10, bar_y + 1))
        
    def _render_agent_avatar(self, screen: pygame.Surface, ws: Workstation, x: int, y: int):
        """Render agent avatar/icon"""
        # Avatar circle background
        size = 50
        pygame.draw.circle(screen, ws.agent_color, (x + size // 2, y + size // 2), size // 2)
        pygame.draw.circle(screen, (255, 255, 255), (x + size // 2, y + size // 2), size // 2, 2)
        
        # Icon
        font = pygame.font.Font(None, 30)
        icon = font.render(ws.agent_icon, True, (255, 255, 255))
        screen.blit(icon, (x + size // 2 - icon.get_width() // 2, y + size // 2 - icon.get_height() // 2))
        
    def _render_task_panel(self, screen: pygame.Surface, ws: Workstation, x: int, y: int):
        """Render task information panel"""
        # Panel background
        panel_w = 160
        panel_h = 70
        pygame.draw.rect(screen, (30, 40, 50), (x, y, panel_w, panel_h))
        
        # Status indicator
        if ws.status == 'working':
            status_text = "🔄 Travail en cours"
            status_color = STATUS_WORKING
        elif ws.status == 'idle':
            status_text = "⏸️ En attente"
            status_color = STATUS_IDLE
        else:
            status_text = "⚠️ Bloqué"
            status_color = STATUS_BLOCKED
            
        font = pygame.font.Font(None, 14)
        
        # Status
        status_surf = font.render(status_text, True, status_color)
        screen.blit(status_surf, (x + 8, y + 8))
        
        # Task text (truncated)
        task = ws.current_task[:25] + "..." if len(ws.current_task) > 25 else ws.current_task
        task_surf = font.render(task, True, (180, 190, 200))
        screen.blit(task_surf, (x + 8, y + 28))
        
        # Activity dots when working
        if ws.status == 'working':
            dot_x = x + 8
            dot_y = y + 50
            for i in range(3):
                offset = int(math.sin(ws.typing_anim * 5 + i) * 3)
                color = (0, 255, 136) if i == int(ws.typing_anim * 3) % 3 else (0, 150, 80)
                pygame.draw.circle(screen, color, (dot_x + i * 12, dot_y + offset), 4)
                
    def _render_name_plate(self, screen: pygame.Surface, ws: Workstation, x: int, y: int):
        """Render agent name plate"""
        # Name plate background
        plate_w = ws.width
        plate_h = 30
        pygame.draw.rect(screen, (20, 28, 38), (x, y, plate_w, plate_h))
        pygame.draw.line(screen, ws.agent_color, (x, y), (x + plate_w, y), 2)
        
        # Name
        font = pygame.font.Font(None, 22)
        name_text = font.render(ws.agent_name, True, ws.agent_color)
        screen.blit(name_text, (x + 20, y + 5))
        
        # Role
        font_small = pygame.font.Font(None, 14)
        role_text = font_small.render(ws.agent_role, True, COLOR_TEXT_DIM)
        screen.blit(role_text, (x + 20, y + 16))
        
    def _render_floor(self, screen: pygame.Surface):
        """Render floor details"""
        # Floor gradient (subtle)
        for y in range(400, self.height):
            ratio = (y - 400) / (self.height - 400)
            color = (15 + int(5 * ratio), 20 + int(5 * ratio), 30 + int(5 * ratio))
            pygame.draw.line(screen, color, (0, y), (self.width, y))
            
        # Plant decorations in corners
        self._render_plant(screen, 30, self.height - 100)
        self._render_plant(screen, self.width - 80, self.height - 100)
        
    def _render_plant(self, screen: pygame.Surface, x: int, y: int):
        """Render decorative plant"""
        # Pot
        pygame.draw.polygon(screen, (80, 60, 40), [
            (x, y), (x + 30, y), (x + 25, y + 25), (x + 5, y + 25)
        ])
        # Leaves (simple)
        pygame.draw.ellipse(screen, (40, 100, 50), (x - 10, y - 40, 20, 50))
        pygame.draw.ellipse(screen, (40, 110, 50), (x + 5, y - 50, 20, 50))
        pygame.draw.ellipse(screen, (40, 100, 50), (x + 20, y - 35, 20, 50))
