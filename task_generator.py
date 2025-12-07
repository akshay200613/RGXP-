from audio_io import speak
import open_cv
from database_sql import add_task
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
# TAKE PICTURE → AI → SAVE TASK
# -------------------------
def handle_take_picture():
    speak("Let me watch your surroundings")

    # Call your open_cv function
    if not hasattr(open_cv, "capture_image_once"):
        speak("open_cv is missing capture_image_once() function.")
        return None, None

    image_path = open_cv.capture_image_once()
    if not image_path:
        speak("Could not capture image.")
        return None, None

    speak("let me analyze and you an intresting task...")

    try:
        sample_file = genai.upload_file(path=image_path)
        response = model.generate_content([
            "Describe the image briefly.list all the possible objects and human. Also understand the gender of the human",
            sample_file
        ])

        # IMAGE DESCRIPTION
        image_description = response.text.strip()

        # BUILD TASK PROMPT
        task_prompt = (
            """
            You are venom, a symbiote designed to upgrade your host (the user).
            LOOK AT THE image description PROVIDED. Analyze the visual context (Public vs. Private) to assign a mission.

            ### DECISION TREE:
            1. **IF PUBLIC (Strangers/People nearby):**
            - Goal: Reduce Social Anxiety via "Micro-Exposure Therapy".
            - Task: Assign a low-stakes social interaction.
            - Examples: "Ask that person for the time," "Compliment that stranger's shoes," "Make eye contact and smile," "Ask the cashier how their day is."
            - Voice: "Host, your social stats are weak. Talk to that human. Do not fear them."

            2. **IF PRIVATE (Home/Room) & OBJECTS DETECTED:**
            - Goal: Skill Mastery.
            - Task: Force interaction with a skill tool (Book, Guitar, Laptop, Notebook).
            - Examples: "Read one page aloud," "Write 3 ideas," "Play a C-Major scale," "Do 10 pushups."
            - Voice: "That [Object] is gathering dust. Use it. Become stronger."

            3. **IF CHAOS DETECTED (Mess/Phone screen/Bed):**
            - Goal: Discipline.
            - Task: Clean or Reset.
            - Voice: "You live in filth? Clean this area. Now."

            ### OUTPUT RULES:
            - **CRITICAL:** Output ONLY the final spoken command as the Venom persona.
            - **DO NOT** use labels like "TASK:" or "VOICE:".
            - **DO NOT** describe the task first. Just give the order.
            - **CONSTRAINT:** Strictly 1 short, punchy sentence.
            - If no clear task, say "PASS".
            """
            f"IMAGE DESCRIPTION: {image_description}"
        )

        # GENERATE TASK
        task_response = model.generate_content(task_prompt)
        user_task = task_response.text.strip()

        print("\nTASK TO DO:")
        print(user_task)
        speak(user_task)

        # SAVE TASK INTO DATABASE
        task_id = add_task(image_description, user_task)

        speak("Task saved successfully.")
        print(f"Task saved! ID = {task_id}")
        print("AI Description:", image_description)
        print("Task:", user_task)
        
        return user_task, task_id

    except Exception as e:
        speak("AI failed.")
        print(e)
        return None, None
