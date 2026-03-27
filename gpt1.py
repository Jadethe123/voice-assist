import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import pyttsx3
import json
import datetime
import sys

# ==============================
# SETUP
# ==============================

# Load Vosk speech model (make sure "model" folder exists)
model = Model("model")
recognizer = KaldiRecognizer(model, 16000)

# Queue to store audio data
audio_queue = queue.Queue()

# Text-to-speech engine
tts_engine = pyttsx3.init()

# Optional: adjust voice speed
tts_engine.setProperty('rate', 170)

# ==============================
# AUDIO CALLBACK
# ==============================

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    audio_queue.put(bytes(indata))

# ==============================
# SPEAK FUNCTION
# ==============================

def speak(text):
    print("Assistant:", text)
    tts_engine.say(text)
    tts_engine.runAndWait()

# ==============================
# QUERY PROCESSING
# ==============================

def process_query(query):
    query = query.lower()

    if "time" in query:
        now = datetime.datetime.now().strftime("%H:%M")
        return f"The current time is {now}."

    elif "date" in query:
        today = datetime.datetime.now().strftime("%B %d, %Y")
        return f"Today's date is {today}."

    elif "hello" in query or "hi" in query:
        return "Hello! How can I help you?"

    elif "how are you" in query:
        return "I'm doing well. Thanks for asking!"

    elif "your name" in query:
        return "I am your voice assistant."

    elif "what can you do" in query:
        return "I can tell time, date, and respond to simple questions."

    elif "exit" in query or "stop" in query:
        speak("Goodbye!")
        sys.exit()

    else:
        # 👇 DEBUG LINE (VERY IMPORTANT)
        return f"You said: {query}, but I don't know how to respond yet."

# ==============================
# MAIN LOOP
# ==============================

print("🎤 Listening... (say 'exit' to stop)")

with sd.RawInputStream(samplerate=16000,
                       blocksize=8000,
                       dtype='int16',
                       channels=1,
                       callback=callback):

    while True:
        data = audio_queue.get()

        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")

            if text:
                print("You said:", text)
                response = process_query(text)
                speak(response)