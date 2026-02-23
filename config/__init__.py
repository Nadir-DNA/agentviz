"""
Configuration centralisée pour AgentViz
Charge config/agents.json comme source de vérité
"""
import json
import os
import time
from typing import Dict, Any, Optional

# Default config path
CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(CONFIG_DIR), 'config', 'agents.json')

# Cache TTL in seconds (5 minutes)
CACHE_TTL_SECONDS = 300


class ConfigManager:
    """
    Singleton configuration manager with TTL-based caching.
    Thread-safe lazy initialization.
    """
    _instance: Optional['ConfigManager'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'ConfigManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._cache: Optional[Dict[str, Any]] = None
        self._cache_timestamp: float = 0
        self._cache_path: Optional[str] = None
        self._initialized = True
    
    def load(self, config_path: str = None) -> Dict[str, Any]:
        """
        Load configuration from JSON file with TTL caching.
        
        Args:
            config_path: Optional custom config path
            
        Returns:
            Configuration dictionary
        """
        path = config_path or DEFAULT_CONFIG_PATH
        current_time = time.time()
        
        # Check cache validity (same path and not expired)
        if (self._cache is not None and 
            self._cache_path == path and 
            current_time - self._cache_timestamp < CACHE_TTL_SECONDS):
            return self._cache
        
        # Try to load from file
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    self._cache = json.load(f)
                    self._cache_timestamp = current_time
                    self._cache_path = path
                    return self._cache
            except json.JSONDecodeError as e:
                print(f"[WARNING] Invalid JSON in config {path}: {e}")
            except IOError as e:
                print(f"[WARNING] Cannot read config {path}: {e}")
        
        # Return default config (not cached)
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration when file not found."""
        return {
            "version": "1.0.0",
            "agents": {
                "main": {
                    "id": "main", "name": "Manager", "icon": "🎯",
                    "role": "Orchestration", "color": "#2ecc71",
                    "badge_color": "#2ecc71", "default_position": [500, 375]
                },
                "builder": {
                    "id": "builder", "name": "Builder", "icon": "👷",
                    "role": "Senior Full-Stack Dev", "color": "#00d4ff",
                    "badge_color": "#3498db", "default_position": [250, 250]
                },
                "neo": {
                    "id": "neo", "name": "Neo", "icon": "🛠️",
                    "role": "Backend & Infra", "color": "#ff6b35",
                    "badge_color": "#9b59b6", "default_position": [750, 250]
                },
                "hunter": {
                    "id": "hunter", "name": "Hunter", "icon": "🎯",
                    "role": "Go-to-Market", "color": "#9b59b6",
                    "badge_color": "#e74c3c", "default_position": [250, 500]
                },
                "madmen": {
                    "id": "madmen", "name": "Madmen", "icon": "📢",
                    "role": "Marketing & Com", "color": "#ffd700",
                    "badge_color": "#f39c12", "default_position": [750, 500]
                }
            },
            "xp_levels": [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000],
            "gateway": {"url": "http://127.0.0.1:18789", "timeout": 5},
            "office_view": {"port": 8765, "api_base": "http://localhost:8765"}
        }
    
    def clear_cache(self) -> None:
        """Clear configuration cache."""
        self._cache = None
        self._cache_timestamp = 0
        self._cache_path = None
    
    def get_agents(self) -> Dict[str, Dict[str, Any]]:
        """Get all agents configuration."""
        config = self.load()
        return config.get("agents", {})
    
    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get specific agent config by ID."""
        return self.get_agents().get(agent_id)
    
    def get_agent_ids(self) -> list[str]:
        """Get list of all agent IDs."""
        return list(self.get_agents().keys())
    
    def get_xp_levels(self) -> list[int]:
        """Get XP levels configuration."""
        config = self.load()
        return config.get("xp_levels", self._get_default_config()["xp_levels"])
    
    def get_gateway_config(self) -> Dict[str, Any]:
        """Get gateway configuration."""
        config = self.load()
        return config.get("gateway", {})
    
    def get_office_view_config(self) -> Dict[str, Any]:
        """Get office view configuration."""
        config = self.load()
        return config.get("office_view", {})


# Module-level convenience functions using singleton
_manager = ConfigManager()


def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from JSON file (backwards compatible)."""
    return _manager.load(config_path)


def get_default_config() -> Dict[str, Any]:
    """Return default configuration (backwards compatible)."""
    return _manager._get_default_config()


def get_agents() -> Dict[str, Dict[str, Any]]:
    """Get all agents configuration."""
    return _manager.get_agents()


def get_agent(agent_id: str) -> Optional[Dict[str, Any]]:
    """Get specific agent config by ID."""
    return _manager.get_agent(agent_id)


def get_agent_ids() -> list[str]:
    """Get list of all agent IDs."""
    return _manager.get_agent_ids()


def get_xp_levels() -> list[int]:
    """Get XP levels configuration."""
    return _manager.get_xp_levels()


def get_gateway_config() -> Dict[str, Any]:
    """Get gateway configuration."""
    return _manager.get_gateway_config()


def get_office_view_config() -> Dict[str, Any]:
    """Get office view configuration."""
    return _manager.get_office_view_config()


def clear_cache() -> None:
    """Clear config cache (useful for reloading)."""
    _manager.clear_cache()


if __name__ == "__main__":
    # Test
    print("Testing config loader...")
    config = load_config()
    print(f"Loaded {len(config.get('agents', {}))} agents")
    print(f"Agent IDs: {get_agent_ids()}")
    print(f"XP Levels: {get_xp_levels()}")
    print(f"Cache TTL: {CACHE_TTL_SECONDS}s")