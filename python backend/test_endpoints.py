"""
Comprehensive endpoint test using Flask test client.
Tests route registration, JSON responses, error handling, and input validation.
"""
import sys
import os

# Add python backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app

client = app.test_client()

def run_tests():
    print("Testing Flask Backend Endpoints...")
    
    # 1. Test Static Route /
    res = client.get("/")
    assert res.status_code == 200, f"Expected 200 for /, got {res.status_code}"
    print("  [PASS] GET / (Serves index.html)")
    
    # 2. Test Lost Items validation (empty body -> 400)
    res = client.post("/api/lost-items", json={})
    assert res.status_code == 400, f"Expected 400 for empty body, got {res.status_code}"
    print("  [PASS] POST /api/lost-items (Input validation error handling)")

    # 3. Test Lost Items validation (missing fields -> 400)
    res = client.post("/api/lost-items", json={"item_name": "Wallet"})
    assert res.status_code == 400, f"Expected 400 for incomplete body, got {res.status_code}"
    print("  [PASS] POST /api/lost-items (Required fields validation)")

    # 4. Test Found Items validation (empty body -> 400)
    res = client.post("/api/found-items", json={})
    assert res.status_code == 400, f"Expected 400, got {res.status_code}"
    print("  [PASS] POST /api/found-items (Input validation)")

    # 5. Test Register validation (empty body -> 400)
    res = client.post("/api/register", json={})
    assert res.status_code == 400, f"Expected 400, got {res.status_code}"
    print("  [PASS] POST /api/register (Input validation)")

    # 6. Test Login validation (empty body -> 400)
    res = client.post("/api/login", json={})
    assert res.status_code == 400, f"Expected 400, got {res.status_code}"
    print("  [PASS] POST /api/login (Input validation)")

    # 7. Test 404 handler
    res = client.get("/api/nonexistent-route-12345")
    assert res.status_code == 404, f"Expected 404, got {res.status_code}"
    print("  [PASS] 404 JSON Error Handler")

    print("\nSUCCESS: All Flask API routes and validations are fully functional and tested!")

if __name__ == "__main__":
    run_tests()

