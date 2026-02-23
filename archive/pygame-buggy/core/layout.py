"""
Core Layout System
Centralized constants for UI positioning, margins, padding, and spacing
"""
from typing import Tuple

# ============== SCREEN & VIEW LAYOUT ==============
SCREEN_DEFAULT = (1280, 720)
NAV_BAR_HEIGHT = 50
HEADER_HEIGHT = 70
FOOTER_HEIGHT = 35

# ============== SPACING & MARGINS ==============
MARGIN_SMALL = 10
MARGIN_MEDIUM = 20
MARGIN_LARGE = 30
MARGIN_XLARGE = 50

PADDING_SMALL = 8
PADDING_MEDIUM = 15
PADDING_LARGE = 20
PADDING_XLARGE = 30

# ============== GRID SYSTEM ==============
GRID_COLS = 4
GRID_ROWS = 3
GRID_GAP = 15

# ============== COLUMNS (Tasks Board, etc) ==============
COLUMN_WIDTH_DEFAULT = 280
COLUMN_HEIGHT_DEFAULT = 450
COLUMN_GAP = 15
COLUMNS = {
    'todo': {'x': 20, 'y': 80, 'width': COLUMN_WIDTH_DEFAULT, 'height': COLUMN_HEIGHT_DEFAULT},
    'in_progress': {'x': 330, 'y': 80, 'width': COLUMN_WIDTH_DEFAULT, 'height': COLUMN_HEIGHT_DEFAULT},
    'review': {'x': 640, 'y': 80, 'width': COLUMN_WIDTH_DEFAULT, 'height': COLUMN_HEIGHT_DEFAULT},
    'done': {'x': 950, 'y': 80, 'width': COLUMN_WIDTH_DEFAULT, 'height': COLUMN_HEIGHT_DEFAULT},
}

# ============== CARDS ==============
CARD_WIDTH = 250
CARD_HEIGHT = 80
CARD_CORNER_RADIUS = 8
CARD_GAP = 10

# ============== AGENTS ==============
AGENT_SIZE_DEFAULT = 40
AGENT_SIZE_LARGE = 60
AGENT_GLOW_SIZE = 15
AGENT_PULSE_SCALE = 1.1

# ============== BADGES ==============
BADGE_SIZE = 24
BADGE_GAP = 5

# ============== BUBBLES ==============
BUBBLE_PADDING = 8
BUBBLE_CORNER_RADIUS = 10
BUBBLE_LIFETIME = 2.0

# ============== BUTTONS ==============
BUTTON_HEIGHT = 40
BUTTON_WIDTH_MIN = 100
BUTTON_CORNER_RADIUS = 5

# ============== FONTS ==============
FONT_SIZE_TITLE = 36
FONT_SIZE_SUBTITLE = 24
FONT_SIZE_BODY = 18
FONT_SIZE_SMALL = 14
FONT_SIZE_TINY = 12

# ============== TRANSITIONS ==============
TRANSITION_DURATION_FAST = 0.15  # seconds
TRANSITION_DURATION_NORMAL = 0.25
TRANSITION_DURATION_SLOW = 0.4

# ============== ANIMATIONS ==============
PARTICLE_LIFETIME = 1.0
PARTICLE_COUNT_DEFAULT = 10
FLOAT_TEXT_LIFETIME = 1.5

def get_view_layout(view_name: str) -> dict:
    """Get layout config for a specific view"""
    layouts = {
        'map': {'header': True, 'nav': True, 'footer': True},
        'tasks': {'header': True, 'nav': True, 'footer': True},
        'team': {'header': True, 'nav': True, 'footer': True},
        'pipeline': {'header': True, 'nav': True, 'footer': True},
    }
    return layouts.get(view_name, {'header': True, 'nav': True, 'footer': True})

def get_centered_rect(screen_w: int, screen_h: int, content_w: int, content_h: int) -> Tuple[int, int]:
    """Get centered position for content"""
    x = (screen_w - content_w) // 2
    y = (screen_h - content_h) // 2
    return x, y

def get_grid_position(col: int, row: int, screen_w: int, screen_h: int, 
                     cols: int = GRID_COLS, rows: int = GRID_ROWS) -> Tuple[int, int]:
    """Get position for grid cell"""
    cell_w = screen_w // cols
    cell_h = screen_h // rows
    x = col * cell_w + cell_w // 2
    y = row * cell_h + cell_h // 2
    return x, y
