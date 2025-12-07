import google.generativeai as genai

# 1. Setup (Use your actual API key)
from config import API_KEY
genai.configure(api_key=API_KEY)

print("--- Available Models for Chat/Text ---")

# 2. Loop through all models
for m in genai.list_models():
    # 3. Filter only models that can "generateContent" (Chat models)
    # We skip 'embedding' models which are for math/vectors only
    if 'generateContent' in m.supported_generation_methods:
        print(f"Name: {m.name}")
        # print(f"   - Desc: {m.description}") # Uncomment to see what they do