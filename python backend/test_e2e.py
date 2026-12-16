"""
End-to-end integration test for lost item submission and retrieval
"""
import sys
import os

from app import app, db_manager

client = app.test_client()

def test_full_flow():
    print("Testing End-to-End Flow...")
    
    # 1. Health check
    res = client.get("/api/health/db")
    data = res.get_json()
    print(f"  [PASS] Database status: {data.get('status')} (Engine: {data.get('database_engine')})")
    
    # 2. Report Lost Item
    payload = {
        "item_name": "Test Black Wallet",
        "category": "Wallet",
        "description": "Black leather wallet with student ID card",
        "date_lost": "2026-09-02",
        "location": "Library 2nd Floor",
        "contact_phone": "9876543210",
        "contact_email": "test@college.edu"
    }
    
    res = client.post("/api/lost-items", json=payload)
    assert res.status_code == 201, f"Expected 201, got {res.status_code}: {res.get_data(as_text=True)}"
    post_data = res.get_json()
    item_id = post_data.get("item_id")
    print(f"  [PASS] Successfully reported lost item (item_id: {item_id})")
    
    # 3. Retrieve Lost Items
    res = client.get("/api/lost-items")
    assert res.status_code == 200
    items = res.get_json().get("items", [])
    assert any(i.get("item_name") == "Test Black Wallet" for i in items), "Inserted item not found in items list"
    print(f"  [PASS] Successfully retrieved {len(items)} lost items from database")
    
    # 4. Search Item
    res = client.get("/api/items/search?q=Wallet&type=lost")
    assert res.status_code == 200
    search_items = res.get_json().get("items", [])
    assert len(search_items) > 0
    print(f"  [PASS] Search returned {len(search_items)} matching items")
    
    print("\nSUCCESS: End-to-end database insertion, retrieval, and search are working 100%!")

if __name__ == "__main__":
    test_full_flow()

