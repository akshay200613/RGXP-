import random
import time
from audio_io import speak
from task_generator import handle_take_picture
from ai_logic import determine_next_mode, generate_mode_transition_question, summarize_and_save_session, ask_venom_brain, analyze_mood
from api_client import update_backend

def handle_interactive_mode(state, user_input, memory_context):
    """
    Handles user input for interactive modes (CONVERSATION, TASK, etc.).
    Returns True if the main loop should 'break' (exit app), False otherwise.
    """
    if not user_input:
        return False

    # Log for memory
    state.session_history.append(f"User: {user_input}")
    
    # Sync User Input
    update_backend(last_user_input=user_input, activity="Thinking")
    
    # Global Commands
    if any(w in user_input for w in ["exit", "stop", "pause", "shut down"]):
        speak("Stopping system. Saving memories...")
        summarize_and_save_session("\n".join(state.session_history))
        speak("Goodbye.")
        return True # Signal to exit app

    # -------------------------
    # MOOD ANALYSIS
    # -------------------------
    # Update mood based on input
    new_mood = analyze_mood(user_input, state.current_mood)
    if new_mood != state.current_mood:
        state.current_mood = new_mood
        update_backend(mood=state.current_mood)

    # -------------------------
    # CHARACTER SWITCHING
    # -------------------------
    lower_input = user_input.lower()
    if "switch to" in lower_input or "change character" in lower_input:
        from companion_state import CHARACTERS
        for char in CHARACTERS:
            if char.lower() in lower_input:
                state.current_character = char
                update_backend(character=state.current_character)
                speak(f"Switching to {char.lower()} mode.")
                return False # Continue loop

    # Check for Boredom/Passive State (Trigger for Task)
    is_bored = any(w in user_input.lower() for w in ["bored", "boring", "nothing to do", "tired", "lazy"])
    
    if is_bored and state.current_mode == "CONVERSATION":
        speak("You sound bored. Let's shake things up with a quick challenge. Ready?")
        # We don't force switch, just suggest. User can say "yes".
    
    # Explicitly handle "Yes" for task agreement
    if state.current_mode == "CONVERSATION" and any(w in user_input.lower() for w in ["yes", "sure", "okay", "ready", "do it"]):
        # If user says yes in conversation, assume they want a task (especially after reminder)
        next_mode = "TASK"
    else:
        # Decide next mode dynamically
        next_mode = determine_next_mode(user_input, state.current_mode)
    
    if next_mode == "EXIT":
        speak("Goodbye! Take care.")
        return True # Signal to exit app

    # If mode changes, ask transition question (unless it's just conversation flow)
    if next_mode != state.current_mode and next_mode != "CONVERSATION":
        state.current_mode = next_mode
        speak(generate_mode_transition_question(next_mode))
        return False # Continue loop, let user answer

    # EXECUTE MODE LOGIC
    response = ""
    if state.current_mode == "TASK":
        # If we are in task mode but not monitoring yet, generate task
        if not state.monitoring_active:
            task_text, task_id = handle_take_picture()
            if task_text:
                state.current_task = task_text
                state.monitoring_active = True
                state.current_mode = "MONITORING"
                state.last_capture_time = time.time()
                response = "I'll be right here with you. Good luck!"
            else:
                state.current_mode = "CONVERSATION"
                response = "Let's just chat instead."

    elif state.current_mode == "CONSOLING":
        response = ask_venom_brain(f"User is sad: {user_input}. Console them warmly.", mode="CONSOLING", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        state.user_problem = user_input # Remember problem

    elif state.current_mode == "SUGGESTION":
        response = ask_venom_brain(f"User problem was: {state.user_problem}. Suggest practical solutions.", mode="SUGGESTION", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        response += " I'm here with you. Everything will be alright."
        state.current_mode = "CONVERSATION" # Reset

    elif state.current_mode == "MOTIVATION":
        response = ask_venom_brain(f"User needs motivation about: {user_input}. Motivate them like a coach.", mode="MOTIVATION", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        state.current_mode = "TASK" # Push towards action
        response += " " + generate_mode_transition_question("TASK")

    elif state.current_mode == "FUN":
        response = ask_venom_brain(f"User wants fun: {user_input}. Be funny/witty.", mode="FUN", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        state.current_mode = "CONVERSATION"

    elif state.current_mode == "CORRECTING":
        response = ask_venom_brain(f"User is wrong about: {user_input}. Correct them gently but firmly.", mode="CORRECTING", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        state.current_mode = "CONVERSATION"

    elif state.current_mode == "ORDERING":
        response = ask_venom_brain(f"User needs guidance on: {user_input}. Give a strict but helpful order.", mode="ORDERING", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
        state.current_mode = "TASK" # Orders usually lead to action
        response += " " + generate_mode_transition_question("TASK")

    else: # CONVERSATION (Default)
        response = ask_venom_brain(user_input, mode="CONVERSATION", context=memory_context, current_mood=state.current_mood, current_character=state.current_character)
    
    if response:
        update_backend(last_ai_response=response)
        speak(response)

    return False
