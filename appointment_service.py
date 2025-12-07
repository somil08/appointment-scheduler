from ocr_extractor import process_input
from entity_extractor import extract_entities
from normalizer import normalize_entities
from guardrails import check_ambiguity, validate_appointment_data

def get_step1_output(input_data, input_type="text"):
    ocr_result = process_input(input_data, input_type)
    return {
        "raw_text": ocr_result.get("raw_text", ""),
        "confidence": ocr_result.get("confidence", 0.0)
    }

def get_step2_output(text):
    entity_result = extract_entities(text)
    entities = entity_result.get("entities", {})
    return {
        "entities": {
            "date_phrase": entities.get("date_phrase"),
            "time_phrase": entities.get("time_phrase"),
            "department": entities.get("department")
        },
        "entities_confidence": entity_result.get("entities_confidence", 0.0)
    }

def get_step3_output(entities):
    normalization_result = normalize_entities(entities)
    normalized = normalization_result.get("normalized", {})
    return {
        "normalized": {
            "date": normalized.get("date"),
            "time": normalized.get("time"),
            "tz": normalized.get("tz")
        },
        "normalization_confidence": normalization_result.get("normalization_confidence", 0.0)
    }

def process_appointment_request(input_data, input_type="text"):
    ocr_result = process_input(input_data, input_type)
    
    if not ocr_result.get("raw_text"):
        return {
            "status": "needs_clarification",
            "message": "Could not extract text from input"
        }
    
    entity_result = extract_entities(ocr_result["raw_text"])
    normalization_result = normalize_entities(entity_result["entities"])
    
    guardrail_check = check_ambiguity(ocr_result, entity_result, normalization_result)
    if guardrail_check:
        return guardrail_check
    
    appointment_data = {
        "department": normalization_result["normalized"]["department"],
        "date": normalization_result["normalized"]["date"],
        "time": normalization_result["normalized"]["time"],
        "tz": normalization_result["normalized"]["tz"]
    }
    
    if not validate_appointment_data(appointment_data):
        return {
            "status": "needs_clarification",
            "message": "Invalid appointment data. Please provide valid date, time, and department."
        }
    
    return {
        "appointment": appointment_data,
        "status": "ok"
    }

