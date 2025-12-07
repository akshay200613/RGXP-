import google.generativeai as genai

# Centralized Configuration
API_KEY = "AIzaSyDuWG5d48Eg5eLM1n77C_VjPH-SsSiwuO8"
MODEL_NAME = "gemini-2.5-flash-lite"
MIC_INDEX = None # Set to None to use default, or an integer index (e.g., 1)

# API Credentials
API_USERNAME = "admin"
API_PASSWORD = "password123"

def configure_ai():
    """Configures the Gemini AI with the stored API key."""
    genai.configure(api_key=API_KEY)
    return genai.GenerativeModel(MODEL_NAME)
