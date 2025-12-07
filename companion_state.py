# -------------------------
# MODE DEFINITIONS
# -------------------------
MODES = [
    "CONVERSATION",
    "TASK",
    "MONITORING",
    "CONSOLING",
    "MOTIVATION",
    "FUN",
    "SUGGESTION",
    "CORRECTING",
    "ORDERING"
]

# -------------------------
# MOOD DEFINITIONS
# -------------------------
MOODS = [
    "NEUTRAL",
    "HAPPY",
    "SAD",
    "ENERGETIC",
    "CALM",
    "CONCERNED",
    "MOTIVATED",
    "SUPPORTIVE",
    "OPTIMISTIC"
]

# -------------------------
# CHARACTER DEFINITIONS
# -------------------------
CHARACTERS = [
    "FRIEND",
    "MOTHER",
    "FATHER",
    "MENTOR"
]

class CompanionState:
    def __init__(self):
        self.current_mode = "CONVERSATION"
        self.current_mood = "NEUTRAL"
        self.current_character = "FRIEND" # New Character Persona
        self.current_task = None
        self.session_images = []
        self.last_capture_time = 0
        self.monitoring_active = False
        self.user_problem = None
        self.conversation_turns = 0 # Track turns for task reminder
        self.session_history = [] # Track session for memory

# Global state instance
state = CompanionState()
