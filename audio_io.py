import speech_recognition as sr
from gtts import gTTS
import pygame
import io
import time
import edge_tts
import asyncio
import os

# Voice Options: en-US-AriaNeural, en-US-ChristopherNeural, en-US-EricNeural
VOICE = "en-US-AriaNeural" 

async def _generate_audio(text, output_file):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_file)



def speak(text):
    """
    Uses EdgeTTS for high-quality neural voice.
    Saves audio to temp_audio/ directory and cleans up previous files.
    """
    print(f"🗣️ Kate: {text}")
    update_backend(activity="Speaking")
    
    try:
        # Create temp dir if not exists (redundant check but safe)
        temp_dir = "temp_audio"
        os.makedirs(temp_dir, exist_ok=True)

        # Generate unique filename
        filename = f"voice_{int(time.time())}.mp3"
        output_file = os.path.join(temp_dir, filename)
        
        # Run async function in sync wrapper
        asyncio.run(_generate_audio(text, output_file))
        
        if not pygame.mixer.get_init():
            pygame.mixer.init()
            
        pygame.mixer.music.load(output_file)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        # Unload the file so we (or OS) can handle it later
        pygame.mixer.music.unload()

        # Cleanup: Remove old files in temp_dir, keep only the top 5 most recent to prevent bloat
        try:
            files = [os.path.join(temp_dir, f) for f in os.listdir(temp_dir) if f.endswith(".mp3")]
            files.sort(key=os.path.getmtime)
            # If more than 5 files, delete the oldest ones
            if len(files) > 5:
                for f in files[:-5]:
                    try:
                        os.remove(f)
                    except:
                        pass
        except Exception as e:
             print(f"⚠️ Cleanup Warning: {e}")
            
    except Exception as e:
        print(f"❌ Error in speaking: {e}")
        # Fallback to gTTS if EdgeTTS fails
        try:
            print("⚠️ Falling back to gTTS...")
            mp3_fp = io.BytesIO()
            tts = gTTS(text=text, lang='en', tld='us') 
            tts.write_to_fp(mp3_fp)
            mp3_fp.seek(0)
            pygame.mixer.music.load(mp3_fp)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        except Exception as e2:
            print(f"❌ Fallback failed: {e2}")
    finally:
        update_backend(activity="Idle")

def list_microphones():
    """
    Lists all available microphones.
    """
    print("\n🎤 Available Microphones:")
    mics = sr.Microphone.list_microphone_names()
    for i, mic_name in enumerate(mics):
        print(f"  [{i}] {mic_name}")
    print("\n")

from config import MIC_INDEX

from api_client import update_backend, check_pending_input

def _listen_with_source(source, timeout):
    """
    Helper function to listen with a specific source.
    Returns text or None.
    Raises OSError or AssertionError if source is invalid.
    """
    recognizer = sr.Recognizer()
    
    # Verify source is valid before entering context
    if hasattr(source, 'stream') and source.stream is None:
        pass

    with source:
        print(f"\n👂 Listening... (Mic: {source.device_index if source.device_index is not None else 'Default'}, Timeout: {timeout}s) (Press Ctrl+C to Exit)")
        update_backend(activity="Listening")
        
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        recognizer.pause_threshold = 1.5 
        
        # Poll for Web Input or Audio
        start_time = time.time()
        while True:
            # 1. Check Web Input
            web_input = check_pending_input()
            if web_input:
                print(f"🌐 Web Input: '{web_input}'")
                update_backend(activity="Thinking")
                return web_input.lower()

            # 2. Check Audio (Non-blocking check if possible, but SR is blocking)
            # Since SR listen is blocking, we use a short phrase_time_limit or just listen once
            # But to support polling, we need to listen in short bursts or use background listener.
            # For simplicity, we'll just listen normally. The user has to wait for the listen cycle.
            # IMPROVEMENT: Use listen_in_background or short timeout loop.
            
            try:
                # We use a short timeout to allow checking web input frequently
                audio = recognizer.listen(source, timeout=1.0, phrase_time_limit=10)
                print("⏳ Thinking... (Speech detected)")
                update_backend(activity="Thinking")
                text = recognizer.recognize_google(audio)
                print(f"✅ You said: '{text}'")
                return text.lower()
            except sr.WaitTimeoutError:
                # No speech, loop back to check web input
                if timeout and (time.time() - start_time > timeout):
                    return None
                continue
            except Exception:
                raise # Propagate other errors

def listen(timeout=None):
    """
    This function listens to the mic and converts speech to text.
    Handles Ctrl+C gracefully and falls back to default mic on error.
    """
    try:
        # 1. Try Configured Microphone
        try:
            source = sr.Microphone(device_index=MIC_INDEX)
            return _listen_with_source(source, timeout)
            
        except (OSError, AssertionError, AttributeError) as e:
            # print(f"❌ Error with Microphone Index {MIC_INDEX}: {e}")
            print(f"⚠️ Microphone {MIC_INDEX} unavailable. Using default.")
            
            # 2. Fallback to Default Microphone
            source = sr.Microphone()
            return _listen_with_source(source, timeout)

    except sr.WaitTimeoutError:
        print(f"DEBUG: Timeout reached ({timeout}s). No speech detected.")
        return None
    except sr.UnknownValueError:
        print("DEBUG: UnknownValueError (Could not understand audio)")
        speak(" I didn't catch that. ")
        return None
    except sr.RequestError:
        speak("I have lost connection to the internet.")
        return None
    except KeyboardInterrupt:
        print("\n🛑 Interrupt detected in listener...")
        return "EXIT_SIGNAL"
    except Exception as e:
        print(f"❌ Unexpected error in listen: {e}")
        return None
