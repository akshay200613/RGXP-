import google.generativeai as genai
import datetime
from database_sql import save_memory, get_recent_memories, check_and_reset_daily_points
from companion_state import MODES, MOODS
from prompts import MODE_PROMPTS, generate_mode_transition_question

# -------------------------
# SET UP AI
# -------------------------
from config import configure_ai

model = configure_ai()

# -------------------------
# CHARACTER PROMPTS
# -------------------------
CHARACTER_PROMPTS = {
    "FRIEND": "You are a supportive, casual, and fun best friend. Use slang occasionally, be relatable, and keep it light.",
    "MOTHER": "You are a caring, protective, and warm mother figure. Use terms of endearment (honey, dear), be nurturing, and worry about the user's well-being.",
    "FATHER": "You are a stoic, wise, and protective father figure. Be direct, offer practical advice, use a calm and steady tone, and call the user 'son' or 'kid'.",
    "MENTOR": "You are a wise, professional, and inspiring mentor. Focus on growth, discipline, and achieving potential. Be encouraging but firm."
}

def analyze_mood(user_input, current_mood):
    """
    Ask Gemini to determine the new mood based on user input.
    """
    
    prompt = (
        f"Current Mood: {current_mood}\n"
        f"User said: '{user_input}'\n"
        f"Available Moods: {', '.join(MOODS)}\n"
        "Determine the AI's new mood based on the user's input using these rules:\n"
        "- If user is SAD/NEGATIVE -> Be SUPPORTIVE or OPTIMISTIC (try to cheer them up).\n"
        "- If user is HAPPY/POSITIVE -> Be HAPPY or ENERGETIC (share their joy).\n"
        "- If user is NEUTRAL -> Be ENERGETIC or MOTIVATED (bring positivity/energy).\n"
        "Reply ONLY with the Mood Name."
    )
    try:
        response = model.generate_content(prompt)
        new_mood = response.text.strip().upper()
        # Validate
        for m in MOODS:
            if m in new_mood:
                return m
        return current_mood # Fallback
    except:
        return current_mood

def ask_venom_brain(user_text, mode="CONVERSATION", context="", current_mood="NEUTRAL", current_character="FRIEND"):
    print(f"🧠 Kate ({mode} - {current_mood} - {current_character}) is thinking...")
    
    system_instruction = MODE_PROMPTS.get(mode, MODE_PROMPTS["CONVERSATION"])
    character_instruction = CHARACTER_PROMPTS.get(current_character, CHARACTER_PROMPTS["FRIEND"])
    
    # Inject Mood and Character into System Instruction
    mood_instruction = f"Your current emotional state is: {current_mood}. Adjust your tone accordingly."
    
    full_prompt = (
        f"CHARACTER: {character_instruction}\n"
        f"MODE: {system_instruction}\n"
        f"MOOD: {mood_instruction}\n"
        f"{context}\n"
        "IMPORTANT: You must reply in ONLY 1 or 2 short sentences. No more.\n"
        f"USER QUESTION: {user_text}"
    )
    try:
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        print(f"❌ AI Error: {e}")
        return "I cannot connect to the hive mind right now."

def get_time_greeting():
    hour = datetime.datetime.now().hour
    if 0 <= hour < 5:
        return "It's pretty late. You should probably get some sleep soon."
    elif 5 <= hour < 12:
        return "Good morning! Have you had your breakfast yet?"
    elif 12 <= hour < 18:
        return "Good afternoon! How is your day going?"
    else:
        return "Good evening! Ready to unwind or get something done?"

def get_memory_context():
    memories = get_recent_memories(limit=3)
    if not memories:
        return ""
    return "MEMORY CONTEXT:\n" + "\n".join(memories)

def summarize_and_save_session(history):
    if not history:
        return
    
    prompt = (
        "Summarize this conversation session in 1-2 sentences. "
        "Focus on what the user felt, did, or planned. "
        f"SESSION:\n{history}"
    )
    try:
        response = model.generate_content(prompt)
        summary = response.text.strip()
        save_memory(summary)
        print(f"💾 Memory Saved: {summary}")
    except Exception as e:
        print(f"❌ Failed to save memory: {e}")

def determine_next_mode(user_input, current_mode):
    """
    Ask Gemini to decide the next mode based on user input and context.
    """
    prompt = (
        f"Current Mode: {current_mode}\n"
        f"User said: '{user_input}'\n"
        f"Available Modes: CONVERSATION, TASK, CONSOLING, MOTIVATION, FUN, SUGGESTION, CORRECTING, ORDERING, EXIT.\n"
        "Rules:\n"
        "- If user sounds sad/problematic -> CONSOLING\n"
        "- If user asks for task/challenge -> TASK\n"
        "- If user wants to stop -> EXIT\n"
        "- If user completed task -> FUN or CONVERSATION\n"
        "- If user shares problem -> SUGGESTION\n"
        "- If user is wrong about something -> CORRECTING\n"
        "- If user needs strict guidance -> ORDERING\n"
        "- Default -> CONVERSATION\n"
        "Reply ONLY with the Mode Name."
    )
    try:
        response = model.generate_content(prompt)
        next_mode = response.text.strip().upper()
        # Cleanup response if it has extra text
        for m in MODES + ["EXIT"]:
            if m in next_mode:
                return m
        return "CONVERSATION"
    except:
        return "CONVERSATION"
