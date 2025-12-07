import requests
import json
import sys

BASE_URL = "http://localhost:8080"

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_step1(input_data, input_type="text", test_name=""):
    print_section(f"STEP 1: OCR/Text Extraction - {test_name}")
    try:
        response = requests.post(
            f"{BASE_URL}/api/step1/ocr",
            json={
                "input_type": input_type,
                "input_data": input_data
            },
            timeout=10
        )
        result = response.json()
        print(json.dumps(result, indent=2))
        assert "raw_text" in result, "Missing raw_text in response"
        assert "confidence" in result, "Missing confidence in response"
        print("✓ Step 1 passed")
        return result.get("raw_text")
    except Exception as e:
        print(f"✗ Step 1 failed: {e}")
        return None

def test_step2(text, test_name=""):
    print_section(f"STEP 2: Entity Extraction - {test_name}")
    try:
        response = requests.post(
            f"{BASE_URL}/api/step2/entities",
            json={"text": text},
            timeout=10
        )
        result = response.json()
        print(json.dumps(result, indent=2))
        assert "entities" in result, "Missing entities in response"
        assert "entities_confidence" in result, "Missing entities_confidence in response"
        print("✓ Step 2 passed")
        return result.get("entities")
    except Exception as e:
        print(f"✗ Step 2 failed: {e}")
        return None

def test_step3(entities, test_name=""):
    print_section(f"STEP 3: Normalization - {test_name}")
    try:
        response = requests.post(
            f"{BASE_URL}/api/step3/normalize",
            json={"entities": entities},
            timeout=10
        )
        result = response.json()
        print(json.dumps(result, indent=2))
        assert "normalized" in result, "Missing normalized in response"
        assert "normalization_confidence" in result, "Missing normalization_confidence in response"
        print("✓ Step 3 passed")
        return result.get("normalized")
    except Exception as e:
        print(f"✗ Step 3 failed: {e}")
        return None

def test_step4(text, test_name=""):
    print_section(f"STEP 4: Final Appointment - {test_name}")
    try:
        response = requests.post(
            f"{BASE_URL}/api/appointment/parse-text",
            json={"text": text},
            timeout=10
        )
        result = response.json()
        print(json.dumps(result, indent=2))
        assert "status" in result, "Missing status in response"
        print("✓ Step 4 passed")
        return result
    except Exception as e:
        print(f"✗ Step 4 failed: {e}")
        return None

def test_complete_pipeline(text, test_name):
    print(f"\n{'#' * 70}")
    print(f"# TEST CASE: {test_name}")
    print(f"{'#' * 70}")
    
    raw_text = test_step1(text, "text", test_name)
    if not raw_text:
        return False
    
    entities = test_step2(raw_text, test_name)
    if not entities:
        return False
    
    normalized = test_step3(entities, test_name)
    if not normalized:
        return False
    
    result = test_step4(text, test_name)
    if not result:
        return False
    
    return True

def run_test_suite():
    print("\n" + "=" * 70)
    print("  COMPREHENSIVE TEST SUITE FOR APPOINTMENT SCHEDULER")
    print("=" * 70)
    
    test_cases = [
        {
            "name": "Basic Test - Next Friday",
            "input": "Book dentist next Friday at 3pm"
        },
        {
            "name": "Tomorrow Appointment",
            "input": "Schedule appointment with cardiologist tomorrow at 2:30 PM"
        },
        {
            "name": "Next Week Appointment",
            "input": "I need to see a dermatologist next week Monday at 10am"
        },
        {
            "name": "Today Appointment",
            "input": "Book GP today at 4:00 PM"
        },
        {
            "name": "Specific Weekday",
            "input": "Appointment with orthopedic doctor on Wednesday at 14:00"
        },
        {
            "name": "Evening Appointment",
            "input": "Book dentist next Friday evening at 6pm"
        },
        {
            "name": "Morning Appointment",
            "input": "Schedule neurology appointment Monday morning at 9:30"
        },
        {
            "name": "Afternoon Appointment",
            "input": "Need to see pediatrician next Tuesday afternoon at 3:15 PM"
        },
        {
            "name": "24-Hour Time Format",
            "input": "Book appointment with doctor next Friday at 15:30"
        },
        {
            "name": "Multiple Departments Mentioned",
            "input": "Schedule dentist appointment next Friday at 3pm, not cardiology"
        },
        {
            "name": "Casual Language",
            "input": "gotta see the doc next friday @ 3pm"
        },
        {
            "name": "Formal Request",
            "input": "I would like to schedule an appointment with the dentistry department for next Friday at 3:00 PM"
        },
        {
            "name": "Short Form",
            "input": "dentist friday 3pm"
        },
        {
            "name": "With Additional Context",
            "input": "Please book me an appointment with the dentist next Friday at 3pm for a routine checkup"
        }
    ]
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n\n[TEST {i}/{len(test_cases)}]")
        success = test_complete_pipeline(test_case["input"], test_case["name"])
        if success:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("=" * 70)
    
    return failed == 0

def run_edge_case_tests():
    print("\n" + "=" * 70)
    print("  EDGE CASE TESTS")
    print("=" * 70)
    
    edge_cases = [
        {
            "name": "Missing Time",
            "input": "Book dentist next Friday",
            "expected_status": "needs_clarification"
        },
        {
            "name": "Missing Date",
            "input": "Book dentist at 3pm",
            "expected_status": "needs_clarification"
        },
        {
            "name": "Missing Department",
            "input": "Book next Friday at 3pm",
            "expected_status": "needs_clarification"
        },
        {
            "name": "Empty Input",
            "input": "",
            "expected_status": "error"
        },
        {
            "name": "Very Long Input",
            "input": "I would like to schedule an appointment with the dentistry department for next Friday at 3:00 PM because I have been experiencing some tooth pain and need to get it checked out as soon as possible",
            "expected_status": "ok"
        }
    ]
    
    for test_case in edge_cases:
        print(f"\n[EDGE CASE] {test_case['name']}")
        result = test_step4(test_case["input"], test_case["name"])
        if result:
            status = result.get("status", "unknown")
            print(f"Expected: {test_case['expected_status']}, Got: {status}")

def run_individual_step_tests():
    print("\n" + "=" * 70)
    print("  INDIVIDUAL STEP TESTS")
    print("=" * 70)
    
    print("\n[STEP 1 TESTS]")
    test_step1("Book dentist next Friday at 3pm", "text", "Basic Text")
    test_step1("book dentist nxt Friday @ 3 pm", "text", "Noisy Text")
    
    print("\n[STEP 2 TESTS]")
    test_step2("Book dentist next Friday at 3pm", "Basic Entities")
    test_step2("Schedule cardiology appointment tomorrow at 14:00", "Different Format")
    
    print("\n[STEP 3 TESTS]")
    test_step3({
        "date_phrase": "next Friday",
        "time_phrase": "3pm",
        "department": "dentist"
    }, "Basic Normalization")
    
    test_step3({
        "date_phrase": "tomorrow",
        "time_phrase": "2:30 PM",
        "department": "cardiology"
    }, "Different Format Normalization")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--edge":
            run_edge_case_tests()
        elif sys.argv[1] == "--individual":
            run_individual_step_tests()
        elif sys.argv[1] == "--all":
            run_test_suite()
            run_edge_case_tests()
            run_individual_step_tests()
        else:
            print("Usage: python test_steps.py [--edge|--individual|--all]")
            print("  --edge: Run edge case tests only")
            print("  --individual: Run individual step tests only")
            print("  --all: Run all tests")
            print("  (no args): Run main test suite")
    else:
        success = run_test_suite()
        sys.exit(0 if success else 1)
