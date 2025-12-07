import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY", "")
print(f"API Key found: {'Yes' if api_key else 'No'}")

if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env file")
    exit(1)

genai.configure(api_key=api_key)

print("\nListing available models...")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")

print("\nTrying different model names...")
model_names = ['gemini-1.5-flash', 'gemini-1.5-pro-latest', 'gemini-pro-latest', 'models/gemini-1.5-flash', 'models/gemini-pro']

for model_name in model_names:
    try:
        print(f"\nTrying: {model_name}")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say hello in one word")
        print(f"✓ SUCCESS with {model_name}: {response.text}")
        break
    except Exception as e:
        print(f"✗ Failed: {str(e)[:100]}")

