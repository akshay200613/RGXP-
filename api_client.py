import requests
import threading
from config import API_USERNAME, API_PASSWORD

def _send_update(data):
    try:
        requests.post("http://127.0.0.1:8000/api/update_state", json=data, auth=(API_USERNAME, API_PASSWORD), timeout=1)
    except Exception as e:
        print(f"⚠️ API Error: {e}")

def update_backend(character=None, mood=None, activity=None, last_user_input=None, last_ai_response=None):
    """
    Sends an update to the backend in a separate thread to avoid blocking.
    """
    data = {}
    if character: data["character"] = character
    if mood: data["mood"] = mood
    if activity: data["activity"] = activity
    if last_user_input: data["last_user_input"] = last_user_input
    if last_ai_response: data["last_ai_response"] = last_ai_response
    
    if data:
        threading.Thread(target=_send_update, args=(data,), daemon=True).start()

def check_pending_input():
    """
    Checks if there is any pending input from the web interface.
    Returns text or None.
    """
    try:
        response = requests.get("http://127.0.0.1:8000/api/consume_input", timeout=1, auth=(API_USERNAME, API_PASSWORD))
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                return data.get("input")
    except:
        pass
    return None
