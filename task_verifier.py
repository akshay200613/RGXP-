from audio_io import speak
from database_sql import get_last_task, update_task_status, modify_points
import google.generativeai as genai

# -------------------------
# SET UP AI
# -------------------------
from config import configure_ai

# -------------------------
# SET UP AI
# -------------------------
model = configure_ai()

# -------------------------
# COMPLETE TASK → GIVE POINTS
# -------------------------
def handle_task_completed():
    last = get_last_task()
    if not last:
        speak("No tasks found.")
        return

    task_id = last[0]
    update_task_status(task_id, "completed")

    pts = modify_points(10)
    speak(f"Great! You earned 10 points. Total your total points are: {pts}")


def analyze_session(image_paths, task_text):
    if not image_paths:
        return "No images captured.", 0

    speak("Analyzing your session images...")
    
    uploaded_files = []
    for path in image_paths:
        try:
            uploaded_files.append(genai.upload_file(path=path))
        except Exception as e:
            print(f"Error uploading {path}: {e}")

    if not uploaded_files:
        return "Could not upload images.", 0

    prompt = [
        "You are verifying if a user completed a task.",
        f"TASK: {task_text}",
        "Here are photos taken while the user was doing the task.",
        "Did they complete it properly?",
        "If yes, say 'COMPLETED'. If partially or wrong, say 'PARTIAL'.",
        "Then provide a short motivating sentence."
    ]
    prompt.extend(uploaded_files)

    try:
        response = model.generate_content(prompt)
        text = response.text
        
        points = 0
        if "COMPLETED" in text.upper():
            points = 10
            modify_points(10)
        else:
            points = 5
            modify_points(5)
            
        return text, points

    except Exception as e:
        print(f"Analysis error: {e}")
        return "I couldn't verify the task, but good effort!", 5
