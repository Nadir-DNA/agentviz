"""
Tests API avec serveur - Tests d'intégration pour l'API AgentViz
Nécessite le serveur backend démarré (port 8765)

Usage:
    # Démarrer le serveur d'abord
    python -m uvicorn api.main:app --host 0.0.0.0 --port 8765
    
    # Puis lancer les tests
    python tests/test_api.py
    
    # Ou via Makefile
    make test-api
"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:8765"


def test_health():
    """Test /api/health endpoint"""
    print("\n🔍 Testing /api/health...")
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data.get("status") == "ok", "Status should be 'ok'"
        assert "version" in data, "Response should include version"
        print(f"   ✓ Health check passed (version: {data.get('version')})")
        return True
    except Exception as e:
        print(f"   ✗ Health check failed: {e}")
        return False


def test_agents_list():
    """Test /api/agents endpoint"""
    print("\n🔍 Testing /api/agents...")
    try:
        response = requests.get(f"{BASE_URL}/api/agents", timeout=5)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert isinstance(data, dict), "Response should be a dict"
        
        # Check for expected agents
        expected_agents = ["main", "builder", "neo", "hunter", "madmen", "architect", "vision"]
        agents = data.get("agents", {})
        
        for agent_id in expected_agents:
            assert agent_id in agents, f"Agent {agent_id} should be present"
            agent = agents[agent_id]
            assert "name" in agent, f"Agent {agent_id} should have a name"
            assert "icon" in agent, f"Agent {agent_id} should have an icon"
            assert "level" in agent, f"Agent {agent_id} should have a level"
            assert "state" in agent, f"Agent {agent_id} should have a state"
        
        print(f"   ✓ All {len(expected_agents)} agents present and valid")
        return True
    except Exception as e:
        print(f"   ✗ Agents list test failed: {e}")
        return False


def test_agent_detail():
    """Test /api/agents/{agent_id} endpoint"""
    print("\n🔍 Testing /api/agents/{agent_id}...")
    try:
        response = requests.get(f"{BASE_URL}/api/agents/main", timeout=5)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data.get("id") == "main", "Should return agent with id 'main'"
        assert "name" in data, "Agent should have a name"
        assert "icon" in data, "Agent should have an icon"
        print(f"   ✓ Agent detail retrieved: {data.get('name')} {data.get('icon')}")
        
        # Test 404
        response = requests.get(f"{BASE_URL}/api/agents/nonexistent", timeout=5)
        assert response.status_code == 404, "Should return 404 for unknown agent"
        print("   ✓ 404 handling correct for unknown agent")
        
        return True
    except Exception as e:
        print(f"   ✗ Agent detail test failed: {e}")
        return False


def test_efficiency():
    """Test /api/efficiency endpoint"""
    print("\n🔍 Testing /api/efficiency...")
    try:
        response = requests.get(f"{BASE_URL}/api/efficiency", timeout=5)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "efficiency" in data, "Response should include efficiency"
        efficiency = data["efficiency"]
        assert 0 <= efficiency <= 100, "Efficiency should be between 0 and 100"
        print(f"   ✓ Efficiency score: {efficiency}%")
        return True
    except Exception as e:
        print(f"   ✗ Efficiency test failed: {e}")
        return False


def test_docs_available():
    """Test that API docs are available"""
    print("\n🔍 Testing API documentation...")
    try:
        # Swagger UI
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        assert response.status_code == 200, "Swagger UI should be available"
        print("   ✓ Swagger UI (/docs) available")
        
        # ReDoc
        response = requests.get(f"{BASE_URL}/redoc", timeout=5)
        assert response.status_code == 200, "ReDoc should be available"
        print("   ✓ ReDoc (/redoc) available")
        
        return True
    except Exception as e:
        print(f"   ✗ Documentation test failed: {e}")
        return False


def test_cors():
    """Test CORS headers"""
    print("\n🔍 Testing CORS headers...")
    try:
        response = requests.get(f"{BASE_URL}/api/health", headers={
            "Origin": "http://localhost:3000"
        }, timeout=5)
        assert "access-control-allow-origin" in response.headers, "CORS header missing"
        print("   ✓ CORS headers present")
        return True
    except Exception as e:
        print(f"   ✗ CORS test failed: {e}")
        return False


def run_all_tests():
    """Run all API tests"""
    print("="*60)
    print("🧪 AgentViz API Integration Tests")
    print("="*60)
    print(f"\nBase URL: {BASE_URL}")
    print("Ensure server is running: python -m uvicorn api.main:app --port 8765")
    
    # Check if server is running
    try:
        requests.get(f"{BASE_URL}/api/health", timeout=2)
    except requests.exceptions.ConnectionError:
        print("\n❌ Server not running!")
        print("   Start with: python -m uvicorn api.main:app --port 8765")
        return False
    
    tests = [
        ("Health Check", test_health),
        ("Agents List", test_agents_list),
        ("Agent Detail", test_agent_detail),
        ("Efficiency", test_efficiency),
        ("Documentation", test_docs_available),
        ("CORS", test_cors),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            results.append((name, test_func()))
        except Exception as e:
            print(f"   ✗ Unexpected error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Results")
    print("="*60)
    
    passed = sum(1 for _, r in results if r)
    failed = sum(1 for _, r in results if not r)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {name}")
    
    print("-" * 60)
    print(f"   Total: {passed} passed, {failed} failed
    ")
    
    if failed == 0:
        print("🎉 All tests passed!")
        return True
    else:
        print(f"⚠️  {failed} test(s) failed")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
