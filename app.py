from flask import Flask, request, jsonify
from flask_cors import CORS
from appointment_service import process_appointment_request, get_step1_output, get_step2_output, get_step3_output
import base64

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/step1/ocr', methods=['POST'])
def step1_ocr():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "status": "error",
                "message": "No input data provided"
            }), 400
        
        input_type = data.get("input_type", "text")
        input_data = data.get("input_data")
        
        if not input_data:
            return jsonify({
                "status": "error",
                "message": "input_data is required"
            }), 400
        
        result = get_step1_output(input_data, input_type)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/step2/entities', methods=['POST'])
def step2_entities():
    try:
        data = request.get_json()
        text = data.get("text", "")
        
        if not text:
            return jsonify({
                "status": "error",
                "message": "Text input is required"
            }), 400
        
        result = get_step2_output(text)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/step3/normalize', methods=['POST'])
def step3_normalize():
    try:
        data = request.get_json()
        entities = data.get("entities", {})
        
        if not entities:
            return jsonify({
                "status": "error",
                "message": "entities object is required"
            }), 400
        
        result = get_step3_output(entities)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/appointment/parse', methods=['POST'])
def parse_appointment():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "status": "error",
                "message": "No input data provided"
            }), 400
        
        input_type = data.get("input_type", "text")
        input_data = data.get("input_data")
        
        if not input_data:
            return jsonify({
                "status": "error",
                "message": "input_data is required"
            }), 400
        
        result = process_appointment_request(input_data, input_type)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/appointment/parse-text', methods=['POST'])
def parse_text():
    try:
        data = request.get_json()
        text = data.get("text", "")
        
        if not text:
            return jsonify({
                "status": "error",
                "message": "Text input is required"
            }), 400
        
        result = process_appointment_request(text, "text")
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/appointment/parse-image', methods=['POST'])
def parse_image():
    try:
        data = request.get_json()
        image_data = data.get("image")
        
        if not image_data:
            return jsonify({
                "status": "error",
                "message": "Image data is required (base64 encoded)"
            }), 400
        
        result = process_appointment_request(image_data, "image")
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)

