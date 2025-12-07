import requests
import time
import sys
from config import API_USERNAME, API_PASSWORD

def test_api():
    base_url = "http://127.0.0.1:8000/api"
    
    # Wait for server
    print("Waiting for server...")
    for _ in range(10):
        try:
            requests.get(f"{base_url}/status")
            break
        except:
            time.sleep(1)
    
    print("Testing GET /status (Public)...")
    try:
        r = requests.get(f"{base_url}/status")
        print(r.json())
        assert r.status_code == 200
    except Exception as e:
        print(f"GET failed: {e}")
        return

    print("Testing POST /character (Protected - No Auth)...")
    try:
        r = requests.post(f"{base_url}/character", json={"character": "MOTHER"})
        print(f"Status: {r.status_code}")
        assert r.status_code == 401
    except Exception as e:
        print(f"POST failed: {e}")
        return

    print("Testing POST /character (Protected - With Auth)...")
    try:
        r = requests.post(f"{base_url}/character", json={"character": "MOTHER"}, auth=(API_USERNAME, API_PASSWORD))
        print(r.json())
        assert r.status_code == 200
        assert r.json()["character"] == "MOTHER"
    except Exception as e:
        print(f"POST Auth failed: {e}")
        return

    print("Backend Auth verification successful!")

if __name__ == "__main__":
    test_api()
