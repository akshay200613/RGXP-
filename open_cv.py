import cv2
import google.generativeai as genai
import time
import os
from database_sql import add_task


# --- CONFIGURATION ---
# REPLACE THIS WITH YOUR ACTUAL API KEY
from config import configure_ai

# --- CONFIGURATION ---
model = configure_ai() 

def main():
    # 1. Setup Camera
    # Use 0 for default webcam, 1 for external
    cap = cv2.VideoCapture(0) 
    
    if not cap.isOpened():
        print("Could not open webcam. Try changing VideoCapture(0) to (1).")
        return

    print("System Ready.")
    print("Commands:")
    print("  [q] - Press inside Video Window to Exit")
    print("  [Ctrl+C] - Press inside Terminal to Exit")

    try:
        while True:
            # --- START COUNTDOWN ---
            start_time = time.time()
            capture_interval = 6 # Seconds
            captured_frame = None

            print(f"\n--- Starting {capture_interval}s timer ---")

            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error reading frame")
                    break

                # Calculate timing
                elapsed_time = time.time() - start_time
                remaining_time = capture_interval - int(elapsed_time)

                # Visuals
                if remaining_time > 0:
                    text = f"Snap in: {remaining_time}"
                    color = (0, 255, 0) # Green
                else:
                    text = "Capturing..."
                    color = (0, 0, 255) # Red

                cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                            1, color, 2)
                
                cv2.imshow('Continuous AI Camera', frame)

                # Check for exit key 'q' inside the window
                # We raise KeyboardInterrupt to unify the exit logic with Ctrl+C
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    raise KeyboardInterrupt 

                # Time is up
                if remaining_time <= 0:
                    captured_frame = frame
                    break # Exit the video loop to process the image

            # --- PROCESS IMAGE ---
            if captured_frame is not None:
                print("Capturing image...")
                image_path = "auto_capture.jpg"
                cv2.imwrite(image_path, captured_frame)

                print("Sending to AI...")
                
                # We put the API call inside a try block too, in case you Ctrl+C while it's loading
                try:
                    sample_file = genai.upload_file(path=image_path, display_name="Auto Image")
                    response = model.generate_content(["Describe this image briefly.", sample_file])
                    
                    print("\n" + "="*30)
                    print(f"AI DESCRIPTION ({time.strftime('%H:%M:%S')}):")
                    print("="*30)
                    print(response.text)
                    '''task_prompt = (
                        "You are a helpful assistant. "
                        "Based on the following image description, create ONE creative task the user can do. "
                        "Keep the task short and actionable.\n\n"
                        f"IMAGE DESCRIPTION: {response.text}"
                        )
                    
                    task_response = model.generate_content(task_prompt)
                    print("\nTASK TO DO:")
                    print(task_response.text)
                    task_id = add_task(response.text,task_response.text)
                    print(f"Task saved! ID = {task_id}")'''

                    print("-" * 30)

                    # Optional: Delete file from cloud to save space
                    # sample_file.delete()

                except Exception as e:
                    print(f"AI Error: {e}")

    # --- EXIT HANDLER ---
    except KeyboardInterrupt:
        # This block runs when you press Ctrl+C in the terminal
        # OR when you press 'q' in the window (because we raised it manually above)
        print("\n\nUser interrupted! Closing system...")
        
    finally:
        # This always runs, even if there is an error
        cap.release()
        cv2.destroyAllWindows()
        if os.path.exists("auto_capture.jpg"):
             os.remove("auto_capture.jpg") # Clean up local file
        print("Camera closed. Goodbye.")

def capture_image_once():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    ret, frame = cap.read()
    if not ret:
        cap.release()
        return None

    image_path = "captured_once.jpg"
    cv2.imwrite(image_path, frame)

    cap.release()
    cv2.destroyAllWindows()
    return image_path


def capture_image_file(filename="captured_image.jpg"):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    ret, frame = cap.read()
    if not ret:
        cap.release()
        return None

    cv2.imwrite(filename, frame)

    cap.release()
    cv2.destroyAllWindows()
    return filename


if __name__ == "__main__":
    main()