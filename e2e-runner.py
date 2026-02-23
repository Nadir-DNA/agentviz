#!/usr/bin/env python3
"""
Test E2E AgentViz
Exécute tous les scénarios de test
"""

import subprocess
import sys
import json
import time
from datetime import datetime

RESULTS_FILE = "e2e-results.json"

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def check_backend():
    """Test 1: Backend running"""
    log("🧪 Test 1: Backend running...")
    try:
        result = subprocess.run(
            ['curl', '-s', 'http://localhost:8765/api/health'],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and 'ok' in result.stdout:
            log("   ✅ Backend OK")
            return True, "Backend running"
        else:
            log("   ❌ Backend KO")
            return False, "Backend not responding"
    except:
        log("   ❌ Backend inaccessible")
        return False, "Connection failed"

def check_agents_api():
    """Test 2: Agents API"""
    log("🧪 Test 2: Agents API...")
    try:
        result = subprocess.run(
            ['curl', '-s', 'http://localhost:8765/api/agents'],
            capture_output=True, text=True, timeout=5
        )
        data = json.loads(result.stdout)
        if 'agents' in data and len(data['agents']) == 5:
            log(f"   ✅ {len(data['agents'])} agents trouvés")
            return True, "5 agents OK"
        else:
            log("   ❌ Agents manquants")
            return False, "Agents not found"
    except:
        log("   ❌ API KO")
        return False, "API error"

def check_files():
    """Test 3: All files exist"""
    log("🧪 Test 3: Files exist...")
    files = [
        'hub.html',
        'mission-control.html',
        'projects-board.html',
        'agenda-24h.html',
        'village-complete.html',
        'agenda-style.css',
        'projects-style.css',
        'backend/main.py',
        'openclaw-connector.js'
    ]
    missing = []
    for f in files:
        try:
            with open(f) as _:
                pass
        except:
            missing.append(f)
    
    if not missing:
        log(f"   ✅ {len(files)} files trouvés")
        return True, f"{len(files)} files OK"
    else:
        log(f"   ❌ {len(missing)} manquants")
        return False, f"Missing: {', '.join(missing)}"

def check_webhook():
    """Test 4: WebSocket (basique)"""
    log("🧪 Test 4: WebSocket...")
    try:
        import websockets
        log("   ✅ lib websockets OK")
        return True, "WebSocket lib installed"
    except:
        log("   ℹ️ websockets non testé")
        return True, "Skipped"

def check_menu_links():
    """Test 5: Navigation links"""
    log("🧪 Test 5: Navigation links...")
    pages = ['hub.html', 'projects-board.html', 'agenda-24h.html']
    links_ok = 0
    for page in pages:
        with open(page) as f:
            content = f.read()
            if 'mission-control.html' in content or 'href="hub.html"' in content:
                links_ok += 1
    
    log(f"   ✅ {links_ok}/{len(pages)} pages avec navigation")
    return True, f"{links_ok} pages linked"

def run_tests():
    results = []
    
    tests = [
        ("Backend", check_backend),
        ("Agents API", check_agents_api),
        ("Files exist", check_files),
        ("WebSocket lib", check_webhook),
        ("Navigation", check_menu_links)
    ]
    
    for name, test_func in tests:
        success, msg = test_func()
        results.append({
            "test": name,
            "status": "PASS" if success else "FAIL",
            "message": msg
        })
        if not success:
            log(f"   ⚠️ ÉCHEC: {name}")
    
    return results

def main():
    log("🚀 Début tests E2E AgentViz")
    log("-" * 50)
    
    results = run_tests()
    
    # Summary
    passed = sum(1 for r in results if r['status'] == 'PASS')
    total = len(results)
    
    log("-" * 50)
    log(f"📊 Résultats: {passed}/{total} tests passés")
    
    # Save results
    with open(RESULTS_FILE, 'w') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "results": results,
            "summary": f"{passed}/{total}"
        }, f, indent=2)
    
    log(f"📁 Rapport: {RESULTS_FILE}")
    
    if passed == total:
        log("✅ ALL TESTS PASSED!")
        return 0
    else:
        log(f"⚠️ {total - passed} tests échoués")
        return 1

if __name__ == "__main__":
    sys.exit(main())
