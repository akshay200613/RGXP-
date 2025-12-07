import time
import os
import open_cv
from audio_io import speak
from task_verifier import analyze_session
from ai_logic import generate_mode_transition_question

def handle_monitoring_mode(state, user_input):
    """
    Handles the logic when the AI is in MONITORING mode.
    Returns True if the main loop should 'continue' (skip other logic), False otherwise.
    """
    
    # Check completion
    if user_input and any(w in user_input for w in ["completed", "done", "finished"]):
        state.monitoring_active = False
        state.current_mode = "COMPLETION" # Temporary internal state
        
        # Analyze
        result_text, points = analyze_session(state.session_images, state.current_task)
        speak(result_text)
        speak(f"You earned {points} points!")
        
        # Cleanup
        for img in state.session_images:
            if os.path.exists(img):
                os.remove(img)
        state.session_images = []
        
        # Transition to Fun/Conversation
        state.current_mode = "FUN"
        speak(generate_mode_transition_question("FUN"))
        return True # Continue loop

    # Capture Image
    if time.time() - state.last_capture_time > 2: # 2 seconds interval
        print("📸 Monitoring...")
        filename = f"monitor_{int(time.time())}.jpg"
        saved_path = open_cv.capture_image_file(filename)
        if saved_path:
            state.session_images.append(saved_path)
        state.last_capture_time = time.time()
    
    return True # Continue loop (skip interactive logic)
