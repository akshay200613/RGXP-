from audio_io import listen, speak, list_microphones
from companion_state import state
from ai_logic import (
    get_time_greeting,
    get_memory_context,
    summarize_and_save_session,
    determine_next_mode,
    check_and_reset_daily_points
)
from monitoring_handler import handle_monitoring_mode
from interaction_handler import handle_interactive_mode

from api_client import check_pending_input, update_backend

def main():
    list_microphones()
    speak("System online.")
    
    # Check Daily Reset
    if check_and_reset_daily_points():
        speak("It's a new day! Your points have been reset. Let's start fresh.")
    
    # Load Memory
    memory_context = get_memory_context()
    if memory_context:
        print(memory_context)
        speak("It's good to see you again.")
    
    speak(get_time_greeting())
    
    # Initial Backend Sync
    update_backend(activity="Idle", mood=state.current_mood, character=state.current_character)

    while True:
        # 0. CHECK WEB INPUT
        web_input = check_pending_input()
        if web_input:
            print(f"Web Input received: {web_input}")
            user_input = web_input
        else:
            # 1. LISTEN
            timeout = 1 if state.current_mode == "MONITORING" else 10
            user_input = listen(timeout=timeout)

        # 2. MONITORING MODE
        if state.current_mode == "MONITORING":
            should_continue = handle_monitoring_mode(state, user_input)
            if should_continue:
                continue

        # 3. INTERACTIVE MODES
        should_exit = handle_interactive_mode(state, user_input, memory_context)
        if should_exit:
            break

if __name__ == "__main__":
    main()
