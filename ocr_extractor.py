import google.generativeai as genai
from PIL import Image
import io
import base64
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

def extract_text_from_image(image_data):
    try:
        if isinstance(image_data, str):
            if image_data.startswith('data:image'):
                header, encoded = image_data.split(',', 1)
                image_bytes = base64.b64decode(encoded)
            else:
                image_bytes = base64.b64decode(image_data)
        else:
            image_bytes = image_data
        
        image = Image.open(io.BytesIO(image_bytes))
        
        try:
            model = genai.GenerativeModel('models/gemini-2.5-flash')
        except:
            try:
                model = genai.GenerativeModel('models/gemini-flash-latest')
            except:
                model = genai.GenerativeModel('models/gemini-2.0-flash')
        
        prompt = "Extract all text from this image. Return only the raw text without any formatting or interpretation."
        
        response = model.generate_content([prompt, image])
        extracted_text = response.text.strip()
        
        confidence = 0.90 if extracted_text else 0.0
        
        return {
            "raw_text": extracted_text,
            "confidence": confidence
        }
    except Exception as e:
        return {
            "raw_text": "",
            "confidence": 0.0,
            "error": str(e)
        }

def extract_text_from_string(text_input):
    return {
        "raw_text": text_input.strip(),
        "confidence": 0.90
    }

def process_input(input_data, input_type="text"):
    if input_type == "image":
        return extract_text_from_image(input_data)
    else:
        return extract_text_from_string(input_data)

