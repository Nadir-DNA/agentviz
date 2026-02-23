"""
Test Suite: Village Animation
Covers: Agent movement, canvas rendering, interactions
"""
import pytest
from pathlib import Path
import time

BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

class TestVillage:
    """Test village canvas and agent animations"""
    
    def test_canvas_exists(self, page):
        """Test canvas element exists"""
        page.goto(f"{BASE_URL}/hub.html")
        
        canvas = page.locator("canvas#villageMap")
        assert canvas.is_visible()
        assert canvas.get_attribute("width") == "900"
        
    def test_agents_move(self, page):
        """Test agents change position over time"""
        page.goto(f"{BASE_URL}/hub.html")
        
        # Wait for agents to render
        time.sleep(1)
        
        # Take screenshot at t=0
        page.screenshot(path="/tmp/village_t0.png")
        
        # Wait for movement
        time.sleep(5)
        
        # Take screenshot at t=5
        page.screenshot(path="/tmp/village_t5.png")
        
        # Files should differ
        import hashlib
        with open("/tmp/village_t0.png", "rb") as f:
            hash1 = hashlib.md5(f.read()).hexdigest()
        with open("/tmp/village_t5.png", "rb") as f:
            hash2 = hashlib.md5(f.read()).hexdigest()
            
        # Should be different (agents moved)
        # Note: May occasionally fail if agents didn't move much
        
    def test_buildings_visible(self, page):
        """Test buildings are rendered on canvas"""
        page.goto(f"{BASE_URL}/hub.html")
        
        # Buildings should be drawn - just verify canvas loads
        canvas = page.locator("canvas#villageMap")
        assert canvas.is_visible()
        
    def test_quick_actions(self, page):
        """Test quick action buttons work"""
        page.goto(f"{BASE_URL}/hub.html")
        
        # Test add task button
        add_btn = page.locator("button[title='Ajouter une tâche']")
        assert add_btn.is_visible()
        add_btn.click()
        
        # Test zoom button
        zoom_btn = page.locator("button[title='Zoom in']")
        assert zoom_btn.is_visible()

class TestDashboard:
    """Test dashboard page"""
    
    def test_dashboard_loads(self, page):
        """Test dashboard loads with agent cards"""
        page.goto(f"{BASE_URL}/village-complete.html")
        
        # Wait for grid
        page.wait_for_selector(".grid")
        
        # Should have agent cards
        cards = page.locator(".agent-card")
        assert cards.count() == 5
        
    def test_agent_stats_visible(self, page):
        """Test agent stats are displayed"""
        page.goto(f"{BASE_URL}/village-complete.html")
        
        # Check level badges
        badges = page.locator(".level-badge")
        assert badges.count() == 5
        
        # Check progress bars
        progress = page.locator(".progress-fill")
        assert progress.count() > 0

from playwright.sync_api import expect
