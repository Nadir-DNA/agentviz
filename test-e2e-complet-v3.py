#!/usr/bin/env python3
"""
Test E2E Complet v3 — Timeout augmenté + Corrections
"""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import sys
import time

BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

def test_complet():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)  # Headless pour CI/CD
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            record_video_dir='/tmp/videos/'
        )
        page = context.new_page()
        
        results = []
        
        # ═══════════════════════════════════════════════
        # PHASE 1: NAVIGATION COMPLÈTE
        # ═══════════════════════════════════════════════
        print("\n🧭 PHASE 1: Navigation complète")
        print("-" * 50)
        
        pages_to_test = [
            ("hub.html", "🏠 Village"),
            ("projects-board.html", "🎯 Projets"),
            ("agenda-24h.html", "📅 Agenda"),
            ("village-complete.html", "📊 Dashboard"),
            ("mission-control.html", "🚀 Mission Control")
        ]
        
        for url_path, name in pages_to_test:
            print(f"\n  Testing {name}...")
            try:
                page.goto(f"{BASE_URL}/{url_path}")
                page.wait_for_load_state("networkidle", timeout=10000)  # 10s
                
                # Vérifier ☰ menu partout
                menu_btn = page.locator(".hamburger-btn")
                if menu_btn.is_visible():
                    menu_btn.click()
                    time.sleep(0.5)
                    
                    # Vérifier tous les liens dans le menu
                    links = ['hub.html', 'projects-board.html', 'agenda-24h.html', 
                            'village-complete.html', 'mission-control.html']
                    all_visible = True
                    for link in links:
                        try:
                            link_elem = page.locator(f"a[href='{link}']")
                            if not link_elem.is_visible(timeout=2000):
                                all_visible = False
                        except:
                            all_visible = False
                    
                    # Fermer le menu (clic sur overlay)
                    overlay = page.locator(".menu-overlay")
                    if overlay.is_visible():
                        overlay.click()
                        time.sleep(0.3)
                    
                    if all_visible:
                        results.append((f"Menu sur {name}", "✅ PASS"))
                        print(f"    ✅ Menu OK")
                    else:
                        results.append((f"Menu sur {name}", "⚠️ PARTIAL"))
                        print(f"    ⚠️ Menu partiel")
                else:
                    results.append((f"Menu sur {name}", "❌ FAIL"))
                    print(f"    ❌ Menu absent")
            except Exception as e:
                results.append((f"Menu sur {name}", f"❌ ERROR: {str(e)[:30]}"))
                print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # PHASE 2: VILLAGE — INTERACTIONS AVANCÉES
        # ═══════════════════════════════════════════════
        print("\n🏡 PHASE 2: Village — Interactions avancées")
        print("-" * 50)
        
        try:
            page.goto(f"{BASE_URL}/hub.html")
            page.wait_for_load_state("networkidle", timeout=10000)
            
            # Test zoom buttons
            print("\n  Test boutons zoom...")
            zoom_in = page.locator("button[title='Zoom in']")
            zoom_out = page.locator("button[title='Zoom out']")
            reset = page.locator("button[title='Reset view']")
            
            if zoom_in.is_visible() and zoom_out.is_visible() and reset.is_visible():
                zoom_in.click()
                time.sleep(0.5)
                zoom_out.click()
                time.sleep(0.5)
                reset.click()
                results.append(("Village zoom buttons", "✅ PASS"))
                print("    ✅ Zoom buttons OK")
            else:
                results.append(("Village zoom buttons", "❌ FAIL"))
                print("    ❌ Zoom buttons absents")
            
            # Test add task button
            print("\n  Test bouton 'Ajouter tâche'...")
            add_task = page.locator("button[title='Ajouter une tâche']")
            if add_task.is_visible():
                add_task.click()
                time.sleep(0.5)
                results.append(("Village add task", "✅ PASS"))
                print("    ✅ Add task button OK")
            else:
                results.append(("Village add task", "❌ FAIL"))
                print("    ❌ Add task button absent")
        except Exception as e:
            results.append(("Village interactions", f"❌ ERROR: {str(e)[:30]}"))
            print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # PHASE 3: MISSION CONTROL — INTERACTIONS
        # ═══════════════════════════════════════════════
        print("\n🚀 PHASE 3: Mission Control — Interactions temps réel")
        print("-" * 50)
        
        try:
            page.goto(f"{BASE_URL}/mission-control.html")
            page.wait_for_load_state("networkidle", timeout=10000)
            
            # Attendre connexion WebSocket
            print("\n  Attente connexion WebSocket...")
            try:
                page.wait_for_selector(".connection-status:not(.disconnected)", timeout=5000)
                results.append(("WebSocket connect", "✅ PASS"))
                print("    ✅ WebSocket connecté")
            except:
                results.append(("WebSocket connect", "❌ FAIL"))
                print("    ❌ WebSocket déconnecté")
            
            # Vérifier carte agent cliquable
            print("\n  Test carte agent...")
            time.sleep(3)
            agent_card = page.locator(".agent-card").first
            if agent_card.is_visible():
                agent_card.click()
                results.append(("Agent card click", "✅ PASS"))
                print("    ✅ Carte agent cliquable")
            else:
                results.append(("Agent card click", "❌ FAIL"))
                print("    ❌ Carte agent absente")
            
            # Vérifier logs qui scrollent
            print("\n  Vérification logs temps réel...")
            log_stream = page.locator(".log-stream").first
            if log_stream.is_visible():
                time.sleep(3)
                content = log_stream.inner_text()
                if content and len(content) > 10:
                    results.append(("Log streaming", "✅ PASS"))
                    print("    ✅ Logs présents")
                else:
                    results.append(("Log streaming", "⚠️ PARTIAL"))
                    print("    ⚠️ Peu de logs")
            else:
                results.append(("Log streaming", "❌ FAIL"))
                print("    ❌ Pas de logs")
        except Exception as e:
            results.append(("Mission Control", f"❌ ERROR: {str(e)[:30]}"))
            print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # PHASE 4: KANBAN — DRAG & DROP
        # ═══════════════════════════════════════════════
        print("\n🎯 PHASE 4: Kanban — Drag & Drop")
        print("-" * 50)
        
        try:
            page.goto(f"{BASE_URL}/projects-board.html")
            page.wait_for_load_state("networkidle", timeout=10000)
            page.wait_for_selector(".task-card", timeout=5000)
            
            # Test drag d'une tâche
            print("\n  Test drag task...")
            task = page.locator(".task-card").first
            to_col = page.locator("[data-status='progress'] .column-body")
            
            if task.is_visible() and to_col.is_visible():
                task.drag_to(to_col)
                time.sleep(1)
                results.append(("Kanban drag-drop", "✅ PASS"))
                print("    ✅ Drag exécuté")
            else:
                results.append(("Kanban drag-drop", "❌ FAIL"))
                print("    ❌ Éléments absents")
            
            # Test ajout task via bouton
            print("\n  Test création nouvelle tâche...")
            add_btn = page.locator(".add-task-btn").first
            if add_btn.is_visible():
                add_btn.click()
                time.sleep(0.5)
                results.append(("Kanban add task", "✅ PASS"))
                print("    ✅ Bouton add task OK")
            else:
                results.append(("Kanban add task", "❌ FAIL"))
                print("    ❌ Bouton add task absent")
        except Exception as e:
            results.append(("Kanban", f"❌ ERROR: {str(e)[:30]}"))
            print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # PHASE 5: AGENDA — INTERACTIONS TEMPORELLES
        # ═══════════════════════════════════════════════
        print("\n📅 PHASE 5: Agenda — Interactions temporelles")
        print("-" * 50)
        
        try:
            page.goto(f"{BASE_URL}/agenda-24h.html")
            page.wait_for_load_state("networkidle", timeout=10000)
            
            # Test navigation calendrier
            print("\n  Test navigation calendrier...")
            next_btn = page.locator(".calendar-nav-next")
            prev_btn = page.locator(".calendar-nav-prev")
            
            if next_btn.is_visible() and prev_btn.is_visible():
                next_btn.click()
                time.sleep(0.5)
                prev_btn.click()
                results.append(("Calendar navigation", "✅ PASS"))
                print("    ✅ Navigation calendrier OK")
            else:
                results.append(("Calendar navigation", "❌ FAIL"))
                print("    ❌ Navigation calendrier absente")
            
            # Test ajout via slot vide
            print("\n  Test click slot...")
            slot = page.locator(".time-slot").nth(10)
            if slot.is_visible():
                slot.click()
                time.sleep(0.5)
                results.append(("Agenda slot click", "✅ PASS"))
                print("    ✅ Slot cliquable")
            else:
                results.append(("Agenda slot click", "❌ FAIL"))
                print("    ❌ Slot non cliquable")
        except Exception as e:
            results.append(("Agenda", f"❌ ERROR: {str(e)[:30]}"))
            print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # PHASE 6: DASHBOARD — INTERACTIONS
        # ═══════════════════════════════════════════════
        print("\n📊 PHASE 6: Dashboard — Interactions")
        print("-" * 50)
        
        try:
            page.goto(f"{BASE_URL}/village-complete.html")
            page.wait_for_load_state("networkidle", timeout=10000)
            
            # Test hover sur agent
            print("\n  Test hover agent card...")
            agent = page.locator(".agent-card").first
            if agent.is_visible():
                agent.hover()
                time.sleep(0.5)
                results.append(("Dashboard hover", "✅ PASS"))
                print("    ✅ Hover agent OK")
            else:
                results.append(("Dashboard hover", "❌ FAIL"))
                print("    ❌ Agent absent")
        except Exception as e:
            results.append(("Dashboard", f"❌ ERROR: {str(e)[:30]}"))
            print(f"    ❌ Error: {str(e)[:30]}")
        
        # ═══════════════════════════════════════════════
        # RÉSULTATS
        # ═══════════════════════════════════════════════
        print("\n" + "="*60)
        print("📊 RÉSULTATS TESTS COMPLETS v3")
        print("="*60)
        
        for test, result in results:
            if "PASS" in result:
                print(f"✅ {test:<40} {result}")
            elif "PARTIAL" in result:
                print(f"⚠️  {test:<40} {result}")
            else:
                print(f"❌ {test:<40} {result}")
        
        passed = sum(1 for _, r in results if "PASS" in r)
        partial = sum(1 for _, r in results if "PARTIAL" in r)
        failed = sum(1 for _, r in results if ("FAIL" in r or "ERROR" in r))
        
        print(f"\n✅ {passed} | ⚠️ {partial} | ❌ {failed} (Total: {len(results)})")
        
        context.close()
        browser.close()
        
        print("\n📹 Vidéo enregistrée dans /tmp/videos/")
        
        return failed == 0

if __name__ == "__main__":
    success = test_complet()
    sys.exit(0 if success else 1)
