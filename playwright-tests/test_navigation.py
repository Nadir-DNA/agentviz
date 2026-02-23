"""
Test Suite: Navigation & Menu
Covers: Hamburger menu, page switching, responsive design
"""
import pytest
from pathlib import Path

BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

class TestNavigation:
    """Test navigation between pages via hamburger menu"""
    
    def test_hub_page_loads(self, page):
        """Test hub.html loads correctly"""
        page.goto(f"{BASE_URL}/hub.html")
        
        # Wait for canvas
        page.wait_for_selector("canvas#villageMap")
        
        # Check title
        assert "AgentViz Village" in page.title()
        
        # Check hamburger menu exists
        menu_btn = page.locator(".hamburger-btn")
        assert menu_btn.is_visible()
        
    def test_menu_opens(self, page):
        """Test hamburger menu opens when clicked"""
        page.goto(f"{BASE_URL}/hub.html")
        
        # Click hamburger
        page.click(".hamburger-btn")
        
        # Menu should be visible
        menu = page.locator(".nav-menu")
        expect(menu).to_have_class(/active/)
        
    def test_menu_items_exist(self, page):
        """Test all navigation links exist in menu"""
        page.goto(f"{BASE_URL}/hub.html")
        page.click(".hamburger-btn")
        
        # Check all links
        links = [
            ('Village', 'hub.html'),
            ('Projets', 'projects-board.html'),
            ('Agenda', 'agenda-24h.html'),
            ('Dashboard', 'village-complete.html'),
            ('Mission Control', 'mission-control.html')
        ]
        
        for text, href in links:
            link = page.locator(f"a[href='{href}']")
            assert link.is_visible(), f"Link {text} not found"
            
    def test_navigation_to_mission_control(self, page):
        """Test clicking Mission Control navigates correctly"""
        page.goto(f"{BASE_URL}/hub.html")
        page.click(".hamburger-btn")
        
        # Click Mission Control
        page.click("a[href='mission-control.html']")
        
        # Should navigate
        assert "Mission Control" in page.title()
        assert "mission-control.html" in page.url

class TestResponsive:
    """Test responsive design"""
    
    def test_mobile_viewport(self, browser):
        """Test mobile viewport (375x667)"""
        context = browser.new_context(viewport={'width': 375, 'height': 667})
        page = context.new_page()
        
        page.goto(f"{BASE_URL}/hub.html")
        
        # Check elements are visible
        assert page.locator(".hamburger-btn").is_visible()
        
        context.close()
        
    def test_tablet_viewport(self, browser):
        """Test tablet viewport (768x1024)"""
        context = browser.new_context(viewport={'width': 768, 'height': 1024})
        page = context.new_page()
        
        page.goto(f"{BASE_URL}/projects-board.html")
        
        # Kanban should adapt
        assert page.locator(".kanban-board").is_visible()
        
        context.close()

# Helper
from playwright.sync_api import expect
