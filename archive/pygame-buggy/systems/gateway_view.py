"""
Gateway View - Affichage des statuts OpenClaw en temps réel
"""
import pygame
import json
import os
from datetime import datetime


class GatewayView:
    """Vue pour afficher les statuts des agents OpenClaw"""
    
    def __init__(self, game):
        self.game = game
        self.font_title = pygame.font.Font(None, 48)
        self.font_large = pygame.font.Font(None, 36)
        self.font_normal = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        
        # Couleurs
        self.colors = {
            "bg": (10, 15, 30),
            "card_bg": (20, 30, 50),
            "accent": (0, 200, 255),
            "success": (0, 255, 120),
            "warning": (255, 180, 0),
            "error": (255, 60, 60),
            "text": (255, 255, 255),
            "text_dim": (150, 150, 150),
            "border": (40, 60, 100)
        }
        
        self.status_colors = {
            "idle": (150, 150, 150),
            "working": (0, 200, 255),
            "error": (255, 60, 60),
            "completed": (0, 255, 120)
        }
        
        self.sync_file = "data/openclaw_status.json"
    
    def load_status(self):
        """Charge les données de sync"""
        if os.path.exists(self.sync_file):
            try:
                with open(self.sync_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return None
    
    def render(self, surface):
        """Rend la vue Gateway"""
        # Background
        surface.fill(self.colors["bg"])
        
        # Titre
        title = self.font_title.render("🎯 OPENCLAW GATEWAY", True, self.colors["accent"])
        surface.blit(title, (50, 30))
        
        # Sous-titre
        data = self.load_status()
        if data:
            last_sync = data.get("last_sync", "N/A")
            subtitle = self.font_normal.render(f"Dernière sync: {last_sync}", True, self.colors["text_dim"])
            surface.blit(subtitle, (50, 80))
        
        # Grille des agents (centralisée)
        agents = ["builder", "neo", "hunter", "madmen", "main"]
        agent_names = {
            "builder": "🔨 Builder",
            "neo": "🛠️ Neo",
            "hunter": "🎯 Hunter",
            "madmen": "📢 Madmen",
            "main": "🎯 Manager"
        }
        
        for i, agent_id in enumerate(agents):
            x = 50 + (i % 2) * 400
            y = 130 + (i // 2) * 180
            
            self._render_agent_card(surface, x, y, agent_id, agent_names[agent_id], data)
        
        # Statistiques en bas
        if data and "crons" in data:
            self._render_recent_activity(surface, data)
        
        # Instructions
        hint = self.font_small.render("[G]ateway | [M]ap | [ESC] Quitter", True, self.colors["text_dim"])
        surface.blit(hint, (50, 680))
    
    def _render_agent_card(self, surface, x, y, agent_id, name, data):
        """Rend une carte agent"""
        # Carte background
        card = pygame.Rect(x, y, 380, 160)
        pygame.draw.rect(surface, self.colors["card_bg"], card)
        pygame.draw.rect(surface, self.colors["border"], card, 2)
        
        # Nom
        name_surf = self.font_large.render(name, True, self.colors["text"])
        surface.blit(name_surf, (x + 20, y + 15))
        
        # Statut
        status = "idle"
        task = "En attente"
        xp = 0
        level = 1
        
        if data and agent_id in data.get("agents", {}):
            agent_data = data["agents"][agent_id]
            status = agent_data.get("status", "idle")
            task = agent_data.get("current_task", "En attente")
            xp = agent_data.get("xp", 0)
            level = agent_data.get("level", 1)
        
        status_color = self.status_colors.get(status, (150, 150, 150))
        
        # Indicateur de statut
        pygame.draw.circle(surface, status_color, (x + 35, y + 70), 12)
        status_text = self.font_normal.render(f"● {status.upper()}", True, status_color)
        surface.blit(status_text, (x + 55, y + 58))
        
        # Tâche actuelle
        task_text = self.font_small.render(f"Tâche: {task[:40]}", True, self.colors["text_dim"])
        surface.blit(task_text, (x + 20, y + 95))
        
        # XP et Level
        xp_text = self.font_normal.render(f"⭐ {xp} XP | Lv.{level}", True, self.colors["accent"])
        surface.blit(xp_text, (x + 20, y + 125))
    
    def _render_recent_activity(self, surface, data):
        """Rend l'activité récente"""
        y = 510
        title = self.font_large.render("📊 Activité Récente", True, self.colors["text"])
        surface.blit(title, (50, y))
        
        crons = data.get("crons", [])[-5:]
        for i, cron in enumerate(crons):
            y_pos = y + 35 + i * 25
            text = f"• {cron.get('agent', '?')}: {cron.get('name', '?')} - {cron.get('status', '?')}"
            text_surf = self.font_small.render(text, True, self.colors["text_dim"])
            surface.blit(text_surf, (50, y_pos))
    
    def update(self, dt):
        """Update la vue"""
        pass
