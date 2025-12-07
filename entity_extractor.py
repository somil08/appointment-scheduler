import google.generativeai as genai
import json
import re
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

def extract_entities(text):
    model = None
    for model_name in ['models/gemini-2.5-flash', 'models/gemini-flash-latest', 'models/gemini-pro-latest']:
        try:
            model = genai.GenerativeModel(model_name)
            break
        except:
            continue
    
    if not model:
        return {
            "entities": {
                "date_phrase": None,
                "time_phrase": None,
                "department": None
            },
            "entities_confidence": 0.0,
            "error": "Could not initialize any Gemini model"
        }
    
    prompt = f"""Extract appointment-related entities from the following text: "{text}"

Return a JSON object with the following structure:
{{
  "date_phrase": "extracted date phrase or null",
  "time_phrase": "extracted time phrase or null",
  "department": "extracted department/service name or null"
}}

Rules:
- Extract date phrases like "next Friday", "tomorrow", "Monday", "next week", etc.
- Extract time phrases like "3pm", "15:00", "3:00 PM", "afternoon", etc.
- Extract department/service names like "dentist", "doctor", "cardiology", etc.
- If any entity is not found, use null
- Return ONLY valid JSON, no additional text"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            try:
                entities = json.loads(json_str)
            except json.JSONDecodeError:
                json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text, re.DOTALL)
                if json_match:
                    try:
                        entities = json.loads(json_match.group(0))
                    except:
                        entities = {"date_phrase": None, "time_phrase": None, "department": None}
                else:
                    entities = {"date_phrase": None, "time_phrase": None, "department": None}
        else:
            entities = {"date_phrase": None, "time_phrase": None, "department": None}
        
        if entities.get("date_phrase") == "null" or entities.get("date_phrase") == "" or entities.get("date_phrase") is None:
            entities["date_phrase"] = None
        if entities.get("time_phrase") == "null" or entities.get("time_phrase") == "" or entities.get("time_phrase") is None:
            entities["time_phrase"] = None
        if entities.get("department") == "null" or entities.get("department") == "" or entities.get("department") is None:
            entities["department"] = None
        
        has_entities = any(entities.get(key) for key in ["date_phrase", "time_phrase", "department"])
        confidence = 0.85 if has_entities else 0.0
        
        return {
            "entities": entities,
            "entities_confidence": confidence
        }
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            error_msg = "API quota exceeded. Please check your Gemini API plan."
        return {
            "entities": {
                "date_phrase": None,
                "time_phrase": None,
                "department": None
            },
            "entities_confidence": 0.0,
            "error": error_msg
        }

