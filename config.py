# ============================================================
#  Moon — Configuration
#  Edit this file to set your API key and preferences.
# ============================================================

# --- AI Provider: choose "gemini" or "groq" ---
AI_PROVIDER = "groq"                          # <-- change to "gemini" if you fix the Gemini key

import os

# --- Gemini API ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "your_gemini_api_key_here")
GEMINI_MODEL   = "gemini-2.0-flash-lite"

# --- Groq API (free at console.groq.com) ---
GROQ_API_KEY   = os.environ.get("GROQ_API_KEY", "your_groq_api_key_here")
GROQ_MODEL     = "llama-3.3-70b-versatile"   # Fast, smart, free

# --- Voice Settings ---
# Microphone index: use check_mic.py to find the right number.
# Set to None to use the system default.
# Recommended: use your headset mic if available (better quality).
#   [1]  = Intel Smart Sound (laptop built-in)
#   [10] = boAt Rockerz 255 Pro+ headset (if connected)
#   [16] = Realtek HD Audio Mic input
VOICE_MIC_INDEX  = None          # None = system default
VOICE_LANGUAGE   = "en-IN"       # Language for speech recognition

MEMORY_FILE  = "data/memory.json"
HISTORY_FILE = "data/history.json"

# --- Conversation ---
MAX_HISTORY = 20          # Max messages kept in rolling history

# --- Assistant Identity ---
ASSISTANT_NAME = "Moon"
USER_NAME      = "You"
