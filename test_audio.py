import pygame
from ai_logic import ask_venom_brain
from audio_io import speak, listen

def speak_with_me():
    # Initial greeting
    speak("System Online. I am listening.")

    try:
        while True:
            # A. Get Input
            user_input = listen()
            
            # CHECK FOR CTRL+C SIGNAL FROM LISTEN FUNCTION
            if user_input == "EXIT_SIGNAL":
                raise KeyboardInterrupt # Trigger the shutdown block below

            # B. Decide Response
            if user_input:
                
                # 1. Check for Voice Exit command
                if "exit" in user_input or "stop" in user_input:
                    speak("Shutting down.")
                    break

                # 2. Get the answer from the AI
                ai_response = ask_venom_brain(user_input) 
                
                # 3. Say the answer
                speak(ai_response) 

    # --- THE CLEAN EXIT BLOCK ---
    except KeyboardInterrupt:
        print("\n\n👋 User forced exit (Ctrl+C).")
        speak("Goodbye for now.")
    
    finally:
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        print("System safely closed.")

if __name__ == "__main__":
    speak_with_me()