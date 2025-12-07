from datetime import datetime, timedelta
import pytz
from dateutil import parser
import re
from config import TIMEZONE

kolkata_tz = pytz.timezone(TIMEZONE)

DEPARTMENT_MAPPING = {
    "dentist": "Dentistry",
    "dental": "Dentistry",
    "cardiology": "Cardiology",
    "cardiac": "Cardiology",
    "orthopedic": "Orthopedics",
    "ortho": "Orthopedics",
    "neurology": "Neurology",
    "dermatology": "Dermatology",
    "dermatologist": "Dermatology",
    "pediatrics": "Pediatrics",
    "pediatric": "Pediatrics",
    "general": "General Medicine",
    "gp": "General Medicine",
    "doctor": "General Medicine"
}

def normalize_department(department_phrase):
    if not department_phrase:
        return None
    
    department_lower = department_phrase.lower().strip()
    
    for key, value in DEPARTMENT_MAPPING.items():
        if key in department_lower:
            return value
    
    return department_phrase.title()

def parse_time_phrase(time_phrase):
    if not time_phrase:
        return None
    
    time_phrase = time_phrase.lower().strip()
    
    time_patterns = [
        (r'(\d{1,2})\s*(?:am|pm)', lambda m: parse_12_hour(m.group(1), m.group(0))),
        (r'(\d{1,2}):(\d{2})\s*(?:am|pm)?', lambda m: parse_24_hour(m.group(1), m.group(2), m.group(0))),
        (r'(\d{1,2})\s*(?:am|pm)?', lambda m: parse_simple_time(m.group(1), time_phrase)),
    ]
    
    for pattern, handler in time_patterns:
        match = re.search(pattern, time_phrase)
        if match:
            try:
                return handler(match)
            except:
                continue
    
    if "morning" in time_phrase:
        return "09:00"
    elif "afternoon" in time_phrase:
        return "14:00"
    elif "evening" in time_phrase:
        return "18:00"
    elif "night" in time_phrase:
        return "20:00"
    
    return None

def parse_12_hour(hour_str, full_match):
    hour = int(hour_str)
    is_pm = "pm" in full_match.lower()
    
    if is_pm and hour != 12:
        hour += 12
    elif not is_pm and hour == 12:
        hour = 0
    
    return f"{hour:02d}:00"

def parse_24_hour(hour_str, minute_str, full_match):
    hour = int(hour_str)
    minute = int(minute_str)
    
    if "pm" in full_match.lower() and hour < 12:
        hour += 12
    elif "am" in full_match.lower() and hour == 12:
        hour = 0
    
    return f"{hour:02d}:{minute:02d}"

def parse_simple_time(hour_str, context):
    hour = int(hour_str)
    
    if "pm" in context and hour < 12:
        hour += 12
    
    return f"{hour:02d}:00"

def parse_date_phrase(date_phrase):
    if not date_phrase:
        return None
    
    date_phrase = date_phrase.lower().strip()
    today = datetime.now(kolkata_tz).date()
    
    if "today" in date_phrase:
        return today.isoformat()
    
    if "tomorrow" in date_phrase:
        return (today + timedelta(days=1)).isoformat()
    
    if "next week" in date_phrase:
        return (today + timedelta(days=7)).isoformat()
    
    if "next" in date_phrase:
        day_match = re.search(r'(monday|tuesday|wednesday|thursday|friday|saturday|sunday)', date_phrase)
        if day_match:
            target_day = day_match.group(1)
            days_ahead = get_next_weekday(target_day)
            return (today + timedelta(days=days_ahead)).isoformat()
    
    day_match = re.search(r'(monday|tuesday|wednesday|thursday|friday|saturday|sunday)', date_phrase)
    if day_match:
        target_day = day_match.group(1)
        days_ahead = get_next_weekday(target_day)
        return (today + timedelta(days=days_ahead)).isoformat()
    
    try:
        parsed_date = parser.parse(date_phrase, default=datetime.now(kolkata_tz))
        return parsed_date.date().isoformat()
    except:
        pass
    
    return None

def get_next_weekday(day_name):
    days = {
        'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3,
        'friday': 4, 'saturday': 5, 'sunday': 6
    }
    target = days[day_name.lower()]
    today = datetime.now(kolkata_tz).weekday()
    days_ahead = target - today
    
    if days_ahead <= 0:
        days_ahead += 7
    
    return days_ahead

def normalize_entities(entities):
    date_phrase = entities.get("date_phrase")
    time_phrase = entities.get("time_phrase")
    department_phrase = entities.get("department")
    
    normalized_date = parse_date_phrase(date_phrase)
    normalized_time = parse_time_phrase(time_phrase)
    normalized_department = normalize_department(department_phrase)
    
    all_normalized = normalized_date and normalized_time and normalized_department
    confidence = 0.90 if all_normalized else 0.0
    
    return {
        "normalized": {
            "date": normalized_date,
            "time": normalized_time,
            "tz": TIMEZONE,
            "department": normalized_department
        },
        "normalization_confidence": confidence
    }

