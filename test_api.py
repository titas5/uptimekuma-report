import requests
import time

def test_api():
    base_url = "http://localhost:8000/api"
    try:
        print("Testing /monitors...")
        r = requests.get(f"{base_url}/monitors")
        print(f"Status: {r.status_code}")
        print(f"Content: {r.text[:200]}")
        
        print("\nTesting /downtime...")
        r = requests.get(f"{base_url}/downtime?days=30")
        print(f"Status: {r.status_code}")
        print(f"Content: {r.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    time.sleep(2) # Wait for server
    test_api()
