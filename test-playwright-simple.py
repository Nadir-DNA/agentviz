#!/usr/bin/env python3
"""
Simple Playwright E2E Test for AgentViz
Tests: Navigation, WebSocket, Village Animation
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys

BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

def test_suite():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1280, 'height': 720})
        
        results = []
        
        # Test 1: Hub loads
        print("🧪 Test 1: Hub page loads")
        page.goto(f"{BASE_URL}/hub.html")
        page.wait_for_load_state("networkidle")
        
        if "AgentViz Village" in page.title():
            results.append(("Hub loads", "✅ PASS"))
            print("   ✅ Hub loads correctly")
        else:
            results.append(("Hub loads", "❌ FAIL"))
            print("   ❌ Hub failed to load")
        
        # Test 2: Hamburger menu
        print("🧪 Test 2: Hamburger menu")
        menu_btn = page.locator(".hamburger-btn")
        if menu_btn.is_visible():
            menu_btn.click()
            page.wait_for_timeout(500)
            
            nav = page.locator(".nav-menu")
            if nav.is_visible():
                results.append(("Menu opens", "✅ PASS"))
                print("   ✅ Menu opens")
            else:
                results.append(("Menu opens", "❌ FAIL"))
                print("   ❌ Menu not visible")
        else:
            results.append(("Menu button", "❌ FAIL"))
            print("   ❌ Menu button not found")
        
        # Test 3: Canvas exists
        print("🧪 Test 3: Village canvas")
        canvas = page.locator("canvas#villageMap")
        if canvas.is_visible():
            results.append(("Canvas visible", "✅ PASS"))
            print("   ✅ Canvas visible")
        else:
            results.append(("Canvas visible", "❌ FAIL"))
            print("   ❌ Canvas not found")
        
        # Test 4: Mission Control
        print("🧪 Test 4: Mission Control loads")
        page.goto(f"{BASE_URL}/mission-control.html")
        page.wait_for_load_state("networkidle")
        
        if "Mission Control" in page.title():
            results.append(("Mission Control", "✅ PASS"))
            print("   ✅ Mission Control loads")
            
            # Wait for WebSocket
            print("   ⏳ Waiting for WebSocket...")
            import time
            time.sleep(3)
            
            conn_status = page.locator("#connStatus")
            if conn_status.is_visible():
                status_class = conn_status.get_attribute("class")
                if "disconnected" not in status_class:
                    results.append(("WebSocket connected", "✅ PASS"))
                    print("   ✅ WebSocket connected")
                else:
                    results.append(("WebSocket", "⚠️ CHECK"))
                    print("   ⚠️ WebSocket may need backend")
            else:
                results.append(("WebSocket", "❌ FAIL"))
                print("   ❌ Status not found")
        else:
            results.append(("Mission Control", "❌ FAIL"))
            print("   ❌ Mission Control failed")
        
        # Test 5: Kanban
        print("🧪 Test 5: Kanban loads")
        page.goto(f"{BASE_URL}/projects-board.html")
        page.wait_for_load_state("networkidle")
        
        kanban = page.locator(".kanban-board")
        if kanban.is_visible():
            cards = page.locator(".task-card").count()
            results.append(("Kanban loads", f"✅ PASS ({cards} tasks)"))
            print(f"   ✅ Kanban loads ({cards} tasks)")
        else:
            results.append(("Kanban loads", "❌ FAIL"))
            print("   ❌ Kanban not found")
        
        # Test 6: Agenda
        print("🧪 Test 6: Agenda loads")
        page.goto(f"{BASE_URL}/agenda-24h.html")
        page.wait_for_load_state("networkidle")
        
        timeline = page.locator(".timeline-body")
        if timeline.is_visible():
            results.append(("Agenda loads", "✅ PASS"))
            print("   ✅ Agenda loads")
        else:
            results.append(("Agenda loads", "❌ FAIL"))
            print("   ❌ Agenda not found")
        
        browser.close()
        
        # Summary
        print("\n" + "="*50)
        print("📊 TEST RESULTS")
        print("="*50)
        for test, result in results:
            print(f"{test:.<30} {result}")
        
        passed = sum(1 for _, r in results if "PASS" in r)
        print(f"\n✅ {passed}/{len(results)} tests passed")
        
        return passed == len(results)

if __name__ == "__main__":
    success = test_suite()
    sys.exit(0 if success else 1)
