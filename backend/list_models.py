import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY_1") or os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("No API key found in .env!")
    exit(1)

genai.configure(api_key=api_key)

print("Available models for this API key:")
try:
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            print(f" - {m.name.replace('models/', '')}")
except Exception as e:
    print(f"Error listing models: {e}")
