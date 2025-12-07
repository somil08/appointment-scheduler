import requests
import json

BASE_URL = "http://localhost:8080"

def test_text_parsing():
    response = requests.post(
        f"{BASE_URL}/api/appointment/parse-text",
        json={"text": "Book dentist next Friday at 3pm"}
    )
    print("Text Parsing Result:")
    print(json.dumps(response.json(), indent=2))
    print("\n")

def test_generic_parse():
    response = requests.post(
        f"{BASE_URL}/api/appointment/parse",
        json={
            "input_type": "text",
            "input_data": "Book dentist next Friday at 3pm"
        }
    )
    print("Generic Parse Result:")
    print(json.dumps(response.json(), indent=2))
    print("\n")

if __name__ == "__main__":
    test_text_parsing()
    test_generic_parse()

