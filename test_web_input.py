import requests
import time

BASE_URL = "http://127.0.0.1:8000/api"

def test_web_input_flow():
    print("Testing Web Input Flow...")
    
    # 1. Send Input (Simulate Frontend)
    print("Sending input: 'Hello from test script'")
    r = requests.post(f"{BASE_URL}/send_input", json={"text": "Hello from test script"})
    assert r.status_code == 200
    print("Send success.")
    
    # 2. Consume Input (Simulate Python Assistant)
    print("Consuming input...")
    r = requests.get(f"{BASE_URL}/consume_input")
    data = r.json()
    print(f"Consumed: {data}")
    assert data["status"] == "success"
    assert data["input"] == "Hello from test script"
    
    # 3. Verify Cleared
    print("Verifying cleared...")
    r = requests.get(f"{BASE_URL}/consume_input")
    data = r.json()
    print(f"Result: {data}")
    assert data["status"] == "empty"
    
    print("Web Input Flow Verification Successful!")

if __name__ == "__main__":
    test_web_input_flow()
