import pyttsx3
import speech_recognition as sr
import platform
import threading


mic_lock = threading.Lock()

def speak_text(text):
    """
    Convert text to speech using pyttsx3.
    """
    if platform.system() == "Emscripten":
        return "Text-to-speech is not supported in this environment."

    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 175)  
        engine.setProperty('volume', 0.9)  
        voices = engine.getProperty('voices')
        for voice in voices:
            if "en-US" in voice.id: 
                engine.setProperty('voice', voice.id)
                break
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Text-to-speech error: {str(e)}")
        return f"Text-to-speech error: {str(e)}"

def recognize_speech(timeout=10, phrase_time_limit=15):
    if platform.system() == "Emscripten":
        print("Emscripten detected, speech recognition not supported.")
        return "Speech recognition is not supported in this environment."
    
    recognizer = sr.Recognizer()
    print("Attempting to acquire mic_lock...")
    with mic_lock:
        print("mic_lock acquired.")
        try:
            with sr.Microphone(device_index=0) as source:  
                if source.stream is None:
                    print("Error: Failed to initialize audio stream. The stream is None.")
                    return "Microphone error: Failed to initialize audio stream."
                print("Listening...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                try:

                    text = recognizer.recognize_google(audio)
                    print("Speech recognized (Google):", text)
                    return text
                except sr.UnknownValueError:
                    print("UnknownValueError (Google): Could not understand audio.")
                    
                    try:
                        text = recognizer.recognize_sphinx(audio)
                        print("Speech recognized (Sphinx):", text)
                        return text
                    except sr.UnknownValueError:
                        print("UnknownValueError (Sphinx): Could not understand audio.")
                        return "Sorry, I could not understand what you said."
                except sr.RequestError as e:
                    print(f"RequestError (Google): {e}")
                   
                    try:
                        text = recognizer.recognize_sphinx(audio)
                        print("Speech recognized (Sphinx):", text)
                        return text
                    except sr.UnknownValueError:
                        print("UnknownValueError (Sphinx): Could not understand audio.")
                        return "Sorry, I could not understand what you said."
                    except Exception as e:
                        print(f"Fallback error (Sphinx): {e}")
                        return f"Could not request results from Google; fallback to Sphinx failed. Error: {e}"
        except sr.WaitTimeoutError:
            print("WaitTimeoutError: Listening timed out.")
            return "Listening timed out; no speech detected."
        except OSError as e:
            print(f"OSError: {e}")
            return f"Microphone error: {str(e)}. Please check if your microphone is connected."
        except Exception as e:
            print(f"Unexpected error: {e}")
            return f"Unexpected error during speech recognition: {str(e)}"
        finally:
            print("mic_lock released.")