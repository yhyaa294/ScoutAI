from fastapi.testclient import TestClient
from backend.main import app
import json

client = TestClient(app)

def test_brain():
    print("Testing 'The Brain' Endpoint...")
    
    # Case 1: E-commerce Search
    payload1 = {"query": "Carikan harga laptop gaming di Tokopedia"}
    response1 = client.post("/analyze", json=payload1)
    print(f"\nInput: {payload1['query']}")
    print(f"Output: {json.dumps(response1.json(), indent=2)}")
    
    # Case 2: News Monitoring
    payload2 = {"query": "Pantau berita politik hari ini"}
    response2 = client.post("/analyze", json=payload2)
    print(f"\nInput: {payload2['query']}")
    print(f"Output: {json.dumps(response2.json(), indent=2)}")

if __name__ == "__main__":
    test_brain()
