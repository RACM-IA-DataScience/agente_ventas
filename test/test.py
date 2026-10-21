import google.generativeai as genai
import os
from dotenv import load_dotenv

_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(dotenv_path=_env_path) if os.path.exists(_env_path) else load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

print("Modelos disponibles para tu API Key:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)