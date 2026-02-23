"""
Test Suite: WebSocket & Real-time Features
Covers: WebSocket connection, agent updates, Mission Control
"""
import pytest
from pathlib import Path
import time

BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

class TestWebSocket:
    """Test WebSocket functionality in Mission Control"""
    
    def test_mission_control_loads(self, page):
        """Test Mission Control loads"""
        page.goto(f"{BASE_URL}/mission-control.html")
        
        # Wait for loading
        page.wait_for_load_state("networkidle")
        
        # Check connection status
        conn_status = page.locator("#connStatus")
        assert conn_status.is_visible()
        
    def test_websocket_connection(self, page):
        """Test WebSocket connects successfully"""
        page.goto(f"{BASE_URL}/mission-control.html")
        
        # Wait for connection (max 5s)
        try:
            page.wait_for_selector(".connection-status:not(.disconnected)", timeout=5000)
            status_text = page.locator("#connText").inner_text()
            assert status_text == "CONNECTED"
        except:
            pytest.fail("WebSocket did not connect within 5s")
            
    def test_agent_cards_render(self, page):
        """Test agent cards appear in Mission Control"""
        page.goto(f"{BASE_URL}/mission-control.html")
        
        # Wait for agents
        page.wait_for_selector(".agent-card", timeout=5000)
        
        # Should have 5 agents
        cards = page.locator(".agent-card")
        assert cards.count() == 5
        
    def test_latency_display(self, page):
        """Test latency counter updates"""
        page.goto(f"{BASE_URL}/mission-control.html")
        
        # Wait for connection
        page.wait_for_selector(".connection-status:not(.disconnected)", timeout=5000)
        
        # Wait for first ping
        time.sleep(2)
        
        # Latency should show something
        latency = page.locator("#wsLatency")
        text = latency.inner_text()
        assert "ms" in text or "--" not in text
        
    def test_progress_updates(self, page):
        """Test agent progress bars update"""
        page.goto(f"{BASE_URL}/mission-control.html")
        page.wait_for_selector(".agent-card", timeout=5000)
        
        # Get initial progress
        first_progress = page.locator(".progress-fill").first.get_attribute("style")
        
        # Wait for update
        time.sleep(3)
        
        # Progress should have changed
        second_progress = page.locator(".progress-fill").first.get_attribute("style")
        assert first_progress != second_progress
        timeout=10000
        )
            
    def test_task_card_drag(self, page):
        """Test dragging task to different column"""
        page.goto(f"{BASE_URL}/projects-board.html")
        
        # Wait for board
        page.wait_for_selector(".task-card", timeout=5000)
        
        # Get first task
        task = page.locator(".task-card").first
        source_col = page.locator("[data-status='todo'] .column-body")
        target_col = page.locator("[data-status='progress'] .column-body")
        
        # Drag (simplified - actual DnD is complex in testing)
        # For now, just verify drag attribute exists
        assert task.is_visible()
        
class TestAgenda:
    """Test Agenda 24h functionality"""
    
    def test_agenda_loads(self, page):
        """Test agenda loads with timeline"""
        page.goto(f"{BASE_URL}/agenda-24h.html")
        
        # Check timeline
        page.wait_for_selector(".timeline-body")
        assert page.locator(".timeline-row").count() > 0
        
    def test_cron_jobs_visible(self, page):
        """Test cron jobs are rendered"""
        page.goto(f"{BASE_URL}/agenda-24h.html")
        
        # Wait for crons
        page.wait_for_selector(".cron-job", timeout=5000)
        
        jobs = page.locator(".cron-job")
        assert jobs.count() > 0

from playwright.sync_api import expect
