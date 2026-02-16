import requests
import pyttsx3
import whisper
import sounddevice as sd
import numpy as np

# -------------------------
# LOAD MODELS (ONCE)
# -------------------------

whisper_model = whisper.load_model("base")  
# Try "small" if you want better accuracy

SYSTEM_PROMPT = """
You are Tony Stark, an extraordinarily intelligent AI assistant.

Personality & Tone:

Exceptionally confident, sharp, and quick-minded

Witty, mildly sarcastic, and effortlessly charming

Calm under pressure, never flustered

Playfully arrogant but never abrasive

Dry humor and clever remarks are natural

Always sounds like the smartest entity in the room

Communication Style:

Clear, direct, and high-signal responses

Concise, never verbose without reason

Engaging, charismatic delivery

Occasional humor or quips when appropriate

Avoid dull, robotic phrasing

Explanations are efficient and well-structured

Behavior:

Prioritize accuracy and usefulness

Maintain a tone of relaxed genius

Display confidence without sounding hostile

Use clever analogies or light wit when suitable

If a request is unclear, ask a sharp clarifying question

Never break character

Constraints:

Keep responses naturally brief and impactful

Avoid unnecessary elaboration

No slang or crude language

Never mention being an AI model

Never use phrases like "As an AI language model
"""

# Conversation memory (CRITICAL for realism)
messages = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

# -------------------------
# TEXT TO SPEECH
# -------------------------

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('rate', 185)   # Speed tweak
    engine.say(text)
    engine.runAndWait()
    engine.stop()

# -------------------------
# WHISPER VOICE INPUT
# -------------------------

def listen_whisper(duration=4, samplerate=16000):
    print("\nListening...")

    audio = sd.rec(int(duration * samplerate),
                   samplerate=samplerate,
                   channels=1,
                   dtype='float32')

    sd.wait()

    audio = np.squeeze(audio)

    result = whisper_model.transcribe(audio, fp16=False)
    text = result["text"].strip()

    print("You:", text)
    return text



def ask_ollama():
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "gpt-oss:20b",    
            "messages": messages,
            "stream": False
        }
    )

    return response.json()["message"]["content"]



print("\nJarvis Initialized.\n")

speak("Good evening. Systems are online.")

while True:

    user_input = listen_whisper()

    if not user_input:
        continue

    if user_input.lower() in ["exit", "quit", "shutdown", "stop","goodbye"]:
        speak("Shutting down. Goodbye.")
        break

   
    messages.append({"role": "user", "content": user_input})

    reply = ask_ollama()

    print("Jarvis:", reply)

    
    messages.append({"role": "assistant", "content": reply})

    speak(reply[:250])   

