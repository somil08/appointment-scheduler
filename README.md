# AI-Powered Appointment Scheduler Assistant

A backend service that parses natural language or document-based appointment requests and converts them into structured scheduling data using Gemini AI.

## Features

- **OCR/Text Extraction**: Handles both typed text and image inputs (scanned notes, emails)
- **Entity Extraction**: Extracts date, time, and department information using Gemini AI
- **Normalization**: Converts natural language to ISO date/time format in Asia/Kolkata timezone
- **Guardrails**: Validates inputs and handles ambiguous requests

## Setup

1. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

4. Run the service:
```bash
python app.py
```

The service will start on `http://localhost:8080`

## API Endpoints

### Health Check
```
GET /health
```

### Step 1 - OCR/Text Extraction
```
POST /api/step1/ocr
Body: {
  "input_type": "text" | "image",
  "input_data": "text string or base64 encoded image"
}
```

**Response:**
```json
{
  "raw_text": "Book dentist next Friday at 3pm",
  "confidence": 0.90
}
```

### Step 2 - Entity Extraction
```
POST /api/step2/entities
Body: {
  "text": "Book dentist next Friday at 3pm"
}
```

**Response:**
```json
{
  "entities": {
    "date_phrase": "next Friday",
    "time_phrase": "3pm",
    "department": "dentist"
  },
  "entities_confidence": 0.85
}
```

### Step 3 - Normalization
```
POST /api/step3/normalize
Body: {
  "entities": {
    "date_phrase": "next Friday",
    "time_phrase": "3pm",
    "department": "dentist"
  }
}
```

**Response:**
```json
{
  "normalized": {
    "date": "2025-09-26",
    "time": "15:00",
    "tz": "Asia/Kolkata"
  },
  "normalization_confidence": 0.90
}
```

### Step 4 - Final Appointment (Complete Pipeline)
```
POST /api/appointment/parse
Body: {
  "input_type": "text" | "image",
  "input_data": "text string or base64 encoded image"
}
```

**Response:**
```json
{
  "appointment": {
    "department": "Dentistry",
    "date": "2025-09-26",
    "time": "15:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}
```

### Parse Appointment (Generic)
```
POST /api/appointment/parse
Body: {
  "input_type": "text" | "image",
  "input_data": "text string or base64 encoded image"
}
```

### Parse Text
```
POST /api/appointment/parse-text
Body: {
  "text": "Book dentist next Friday at 3pm"
}
```

### Parse Image
```
POST /api/appointment/parse-image
Body: {
  "image": "base64_encoded_image_data"
}
```

## Example Responses

### Success Response
```json
{
  "appointment": {
    "department": "Dentistry",
    "date": "2025-09-26",
    "time": "15:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}
```

### Ambiguity Response
```json
{
  "status": "needs_clarification",
  "message": "Ambiguous date/time or department. Please provide more specific details."
}
```

## Testing

### Quick Test Suite
Run a quick test with common scenarios:
```bash
python test_quick.py
```

### Comprehensive Test Suite
Run the complete test suite with all test cases:
```bash
python test_steps.py
```

This will test all 4 steps with multiple scenarios:
1. Step 1: OCR/Text Extraction
2. Step 2: Entity Extraction
3. Step 3: Normalization
4. Step 4: Final Appointment

### Test Options
```bash
# Run main test suite (default)
python test_steps.py

# Run edge case tests only
python test_steps.py --edge

# Run individual step tests only
python test_steps.py --individual

# Run all tests (main + edge + individual)
python test_steps.py --all
```

### Test Cases Covered
- **Basic scenarios**: Next Friday, tomorrow, next week, today
- **Time formats**: 12-hour (3pm), 24-hour (15:00), relative (morning/evening)
- **Departments**: Dentist, cardiologist, dermatologist, GP, etc.
- **Edge cases**: Missing fields, ambiguous inputs, empty inputs
- **Formats**: Casual language, formal requests, short forms

## Project Structure

- `app.py` - Main Flask application with API endpoints
- `appointment_service.py` - Core service orchestrating the pipeline
- `ocr_extractor.py` - Handles OCR and text extraction
- `entity_extractor.py` - Extracts entities using Gemini AI
- `normalizer.py` - Normalizes dates, times, and departments
- `guardrails.py` - Validation and ambiguity checking
- `config.py` - Configuration and environment variables
- `test_steps.py` - Comprehensive test suite with multiple test cases
- `test_quick.py` - Quick test suite for common scenarios
- `test_gemini.py` - Test script to verify Gemini API connection

