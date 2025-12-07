from config import DEFAULT_CONFIDENCE_THRESHOLD

def check_ambiguity(ocr_result, entity_result, normalization_result):
    ocr_confidence = ocr_result.get("confidence", 0.0)
    entity_confidence = entity_result.get("entities_confidence", 0.0)
    norm_confidence = normalization_result.get("normalization_confidence", 0.0)
    
    if ocr_confidence < DEFAULT_CONFIDENCE_THRESHOLD:
        return {
            "status": "needs_clarification",
            "message": "Could not extract text clearly from input. Please provide clearer text or image."
        }
    
    if entity_result.get("error"):
        error_msg = entity_result.get("error", "Unknown error")
        return {
            "status": "needs_clarification",
            "message": f"Entity extraction failed: {error_msg}"
        }
    
    entities = entity_result.get("entities", {})
    date_phrase = entities.get("date_phrase")
    time_phrase = entities.get("time_phrase")
    department = entities.get("department")
    
    missing_fields = []
    if not date_phrase:
        missing_fields.append("date")
    if not time_phrase:
        missing_fields.append("time")
    if not department:
        missing_fields.append("department")
    
    if missing_fields:
        return {
            "status": "needs_clarification",
            "message": f"Ambiguous or missing information: {', '.join(missing_fields)}. Please provide complete appointment details."
        }
    
    normalized = normalization_result.get("normalized", {})
    normalized_date = normalized.get("date")
    normalized_time = normalized.get("time")
    normalized_department = normalized.get("department")
    
    if not normalized_date or not normalized_time or not normalized_department:
        return {
            "status": "needs_clarification",
            "message": "Ambiguous date/time or department. Could not normalize the provided information."
        }
    
    if norm_confidence < DEFAULT_CONFIDENCE_THRESHOLD:
        return {
            "status": "needs_clarification",
            "message": "Ambiguous date/time or department. Please provide more specific details."
        }
    
    return None

def validate_appointment_data(appointment_data):
    date = appointment_data.get("date")
    time = appointment_data.get("time")
    department = appointment_data.get("department")
    
    if not all([date, time, department]):
        return False
    
    try:
        from datetime import datetime
        datetime.strptime(date, "%Y-%m-%d")
        datetime.strptime(time, "%H:%M")
        return True
    except:
        return False

