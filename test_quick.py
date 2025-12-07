import requests
import json

BASE_URL = "http://localhost:8080"

def quick_test(test_name, text):
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"Input: {text}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/appointment/parse-text",
            json={"text": text},
            timeout=10
        )
        result = response.json()
        print(json.dumps(result, indent=2))
        
        if result.get("status") == "ok":
            print("✓ PASSED")
            return True
        else:
            print(f"⚠ {result.get('status', 'unknown')}: {result.get('message', '')}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("QUICK TEST SUITE")
    print("="*60)
    
    tests = [
        ("Basic Appointment", "Book dentist next Friday at 3pm"),
        ("Tomorrow", "Schedule cardiologist tomorrow at 2:30 PM"),
        ("Next Week", "I need to see dermatologist next week Monday at 10am"),
        ("Today", "Book GP today at 4:00 PM"),
        ("Weekday", "Appointment with orthopedic doctor on Wednesday at 14:00"),
        ("Evening", "Book dentist next Friday evening at 6pm"),
        ("24-Hour Format", "Book appointment next Friday at 15:30"),
        ("Casual", "gotta see the doc next friday @ 3pm"),
        ("Short Form", "dentist friday 3pm"),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, text in tests:
        if quick_test(test_name, text):
            passed += 1
    
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed}/{total} tests passed")
    print(f"{'='*60}\n")

