"""
Quick diagnostic — lists all Gemini models available with your API key.
Run with: python check_models.py
"""
import sys
sys.path.insert(0, ".")

from google import genai
from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

print("\nAvailable models for your API key:\n")
for model in client.models.list():
    print(" -", model.name)
print()
