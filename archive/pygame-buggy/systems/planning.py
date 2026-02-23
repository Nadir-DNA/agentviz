"""
Systems - Planning
Timeline and cron management with gamified UI
"""
import pygame
import json
import os
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class CronTask:
    agent_id: str
    time: str  # "HH:MM"
    task: str
    project: str
    duration_min: int = 30

DEFAULT_CRONS = [
    {"agent_id": "hunter", "time": "14:00", "task": "Veille tech", "project": "projet2"},
    {"agent_id": "neo", "time": "09:00", "task": "Check CI", "project": "projet1"},
    {"agent_id": "builder", "time": "10:00", "task": "Code review", "project": "projet1"},
    {"agent_id": "madmen", "time": "16:00", "task": "Post LinkedIn", "project": "projet3"}
]

class PlanningSystem:
    def __init__(self, config_path: str = "config/heartbeat.json"):
        self.config_path = config_path
        self.crons: List[CronTask] = []
        self.selected_slot: Optional[tuple] = None  # (hour, agent)
        self.dragging: bool = False
        self.drag_agent: Optional[str] = None
        self.current_time = datetime.now()
        
        # Timeline dimensions
        self.timeline_y = 500
        self.timeline_height = 150
        self.slot_width = 0
        
    def load_crons(self):
        """Load crons from JSON"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    data = json.load(f)
                    self.crons = [CronTask(**c) for c in data.get('crons', [])]
            except Exception as e:
                print(f"Error loading crons: {e}")
                self.crons = [CronTask(**c) for c in DEFAULT_CRONS]
        else:
            self.crons = [CronTask(**c) for c in DEFAULT_CRONS]
            self.save_crons()
            
    def save_crons(self):
        """Save crons to JSON"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        data = {'crons': [{'agent_id': c.agent_id, 'time': c.time, 
                          'task': c.task, 'project': c.project} for c in self.crons]}
        with open(self.config_path, 'w') as f:
            json.dump(data, f, indent=2)
            
    def add_cron(self, agent_id: str, time: str, task: str, project: str):
        """Add a new cron task"""
        cron = CronTask(agent_id, time, task, project)
        self.crons.append(cron)
        self.save_crons()
        
    def remove_cron(self, agent_id: str, time: str):
        """Remove a cron task"""
        self.crons = [c for c in self.crons if not (c.agent_id == agent_id and c.time == time)]
        self.save_crons()
        
    def get_crons_for_agent(self, agent_id: str) -> List[CronTask]:
        return [c for c in self.crons if c.agent_id == agent_id]
        
    def update(self, dt: float):
        self.current_time = datetime.now()
        
    def render(self, screen):
        import pygame
        
        width, height = screen.get_size()
        
        # Background
        bg_rect = pygame.Rect(0, self.timeline_y - 30, width, self.timeline_height + 80)
        pygame.draw.rect(screen, (10, 14, 23), bg_rect)
        
        # Title
        font = pygame.font.Font(None, 28)
        title = font.render("📅 PLANNING - 24H TIMELINE", True, (0, 255, 136))
        screen.blit(title, (50, self.timeline_y - 25))
        
        # Time slots
        self.slot_width = (width - 100) / 24
        start_x = 50
        
        # Draw timeline
        for hour in range(24):
            x = start_x + hour * self.slot_width
            
            # Hour line
            pygame.draw.line(screen, (40, 50, 60), (x, self.timeline_y), 
                           (x, self.timeline_y + self.timeline_height), 1)
            
            # Hour label
            if hour % 3 == 0:
                label = font.render(f"{hour:02d}h", True, (100, 100, 100))
                screen.blit(label, (x + 2, self.timeline_y + self.timeline_height + 5))
                
        # Current time indicator
        current_hour = self.current_time.hour + self.current_time.minute / 60
        current_x = start_x + current_hour * self.slot_width
        pygame.draw.line(screen, (255, 50, 50), (current_x, self.timeline_y - 10),
                        (current_x, self.timeline_y + self.timeline_height), 2)
        
        # Agent rows
        agents = ['builder', 'neo', 'hunter', 'madmen']
        agent_colors = {
            'builder': (52, 152, 219),
            'neo': (155, 89, 182),
            'hunter': (231, 76, 60),
            'madmen': (243, 156, 18)
        }
        agent_icons = {'builder': '🔧', 'neo': '🛠️', 'hunter': '🎯', 'madmen': '📢'}
        agent_names = {'builder': 'Builder', 'neo': 'Neo', 'hunter': 'Hunter', 'madmen': 'Madmen'}
        
        row_height = 30
        base_y = self.timeline_y + 10
        
        for i, agent_id in enumerate(agents):
            y = base_y + i * row_height
            
            # Agent icon
            icon = pygame.font.Font(None, 20).render(agent_icons[agent_id], True, agent_colors[agent_id])
            screen.blit(icon, (10, y))
            
            # Agent name
            name = font.render(agent_names[agent_id], True, agent_colors[agent_id])
            screen.blit(name, (35, y))
            
            # Cron slots
            for cron in self.get_crons_for_agent(agent_id):
                hour = int(cron.time.split(':')[0])
                x = start_x + hour * self.slot_width
                
                # Task box
                box_rect = pygame.Rect(x + 2, y, self.slot_width - 4, row_height - 5)
                color = agent_colors[agent_id]
                pygame.draw.rect(screen, (*color, 150), box_rect)
                pygame.draw.rect(screen, color, box_rect, 1)
                
                # Task text
                task_text = pygame.font.Font(None, 14).render(cron.task[:15], True, (255, 255, 255))
                screen.blit(task_text, (x + 5, y + 8))
                
        # Hint
        hint = pygame.font.Font(None, 18).render("[M] Map  [ESC] Close  Drag agents to schedule", True, (100, 100, 100))
        screen.blit(hint, (50, self.timeline_y + self.timeline_height + 30))
        
    def handle_click(self, pos):
        """Handle click on timeline"""
        width = 1280  # Approximate
        start_x = 50
        
        if pos[1] > self.timeline_y and pos[1] < self.timeline_y + self.timeline_height:
            hour = int((pos[0] - start_x) / self.slot_width)
            row = int((pos[1] - self.timeline_y - 10) / 30)
            agents = ['builder', 'neo', 'hunter', 'madmen']
            
            if 0 <= row < len(agents):
                return agents[row], hour
        return None, None
        
    def assign_cron(self, agent_id: str, hour: int, task: str, project: str):
        """Assign a cron to an agent at specific hour"""
        time_str = f"{hour:02d}:00"
        self.add_cron(agent_id, time_str, task, project)
