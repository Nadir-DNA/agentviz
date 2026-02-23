"""
Core Map System
Zones representing projects
"""
import pygame
import os
import json
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Zone:
    name: str
    rect: pygame.Rect
    color: tuple
    project_id: str
    selected: bool = False

# Zone colors for projects
ZONE_COLORS = [
    (52, 152, 219),   # Blue
    (155, 89, 182),   # Purple
    (243, 156, 18),  # Orange
    (46, 204, 113),   # Green
    (231, 76, 60),   # Red
    (26, 188, 156),  # Teal
]


def _get_workspace_dir() -> str:
    """Get workspace directory with multiple fallbacks"""
    # Priority: env var > default OpenClaw location > home directory
    return (
        os.environ.get('OPENCLAW_WORKSPACE') or
        os.path.expanduser('~/.openclaw/workspace') or
        '/home/nadir/.openclaw/workspace'
    )


def _discover_workspaces(workspace_dir: str = None) -> List[tuple]:
    """Discover workspaces from the OpenClaw workspace directory"""
    projects = []
    
    # Use provided dir or get from environment/fallback
    dir_to_use = workspace_dir or _get_workspace_dir()
    
    if not os.path.exists(dir_to_use):
        return []
    
    for i, entry in enumerate(sorted(os.listdir(dir_to_use))):
        entry_path = os.path.join(dir_to_use, entry)
        if os.path.isdir(entry_path) and not entry.startswith('.'):
            # Try to load AGENTS.md or config for project name
            project_name = entry.replace('-', ' ').title()
            
            # Check for AGENTS.md to get actual project name
            agents_file = os.path.join(entry_path, 'AGENTS.md')
            if os.path.exists(agents_file):
                try:
                    with open(agents_file, 'r') as f:
                        content = f.read()
                        # Extract workspace name from header
                        for line in content.split('\n'):
                            if line.startswith('## Workspace:'):
                                project_name = line.split(':')[1].strip()
                                break
                except Exception:
                    pass
            
            projects.append((project_name, entry, ZONE_COLORS[i % len(ZONE_COLORS)]))
    
    return projects


class Map:
    def __init__(self, width: int, height: int, workspace_dir: str = None):
        self.width = width
        self.height = height
        self.zones: List[Zone] = []
        self.selected_zone: Optional[Zone] = None
        self.workspace_dir = workspace_dir or _get_workspace_dir()
        self._create_zones()
        
    def _create_zones(self):
        margin = 80
        zone_w = (self.width - margin * 3) // 2
        zone_h = (self.height - margin * 3) // 2
        
        # Try to discover workspaces dynamically
        projects = _discover_workspaces(self.workspace_dir)
        
        # Fallback to default projects if none discovered
        if not projects:
            projects = [
                ('Projet1', 'projet1-amens', (52, 152, 219)),
                ('Projet2', 'projet2-agentviz', (155, 89, 182)),
                ('Projet3', 'projet3-sitevitrine', (243, 156, 18)),
                ('Projet4', 'projet4-ci', (46, 204, 113))
            ]
        
        # Limit to 4 zones (or 6 max)
        projects = projects[:6]
        
        positions = [
            (margin, margin),
            (margin + zone_w + margin, margin),
            (margin, margin + zone_h + margin),
            (margin + zone_w + margin, margin + zone_h + margin),
            (margin, margin + (zone_h + margin) * 2),
            (margin + zone_w + margin, margin + (zone_h + margin) * 2)
        ]
        
        for i, (name, proj_id, color) in enumerate(projects):
            if i >= len(positions):
                break
            x, y = positions[i]
            rect = pygame.Rect(x, y, zone_w, zone_h)
            self.zones.append(Zone(name, rect, color, proj_id))
            
    def select_zone(self, zone: Zone):
        for z in self.zones:
            z.selected = (z == zone)
        self.selected_zone = zone
        
    def get_zone_by_name(self, name: str) -> Optional[Zone]:
        for zone in self.zones:
            if zone.name == name:
                return zone
        return None
        
    def get_zone_by_project(self, project_id: str) -> Optional[Zone]:
        for zone in self.zones:
            if zone.project_id == project_id:
                return zone
        return None
