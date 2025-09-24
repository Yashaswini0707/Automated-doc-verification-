from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import tempfile
import os
import datetime
import base64
import io
from PIL import Image, ImageDraw, ImageFont
import json

app = Flask(__name__)
CORS(app)

# Configuration
BLUR_THRESHOLD = 0.75  # normalized
CONTRAST_THRESHOLD = 0.30  # normalized

def generate_mock_analysis(image):
    """Generate mock analysis results for demonstration"""
    # Simulate document data extraction
    document_data = {
        "expiry_date": "2025-12-31",
        "country_code": "US",
        "name_match_score": 0.85,
        "watchlist_match_score": 0.15,
        "manual_escalation": False
    }
    
    # Simulate image quality analysis
    image_quality = {
        "blur_score": 0.25,
        "contrast_score": 0.75,
        "text_blur_reasons": []
    }
    
    # Simulate risk analysis
    score = 0
    messages = []
    status = "Verified"
    
    # Mock risk rules
    if document_data["country_code"] in ["IR", "KP", "SY", "RU"]:
        score += 20
        messages.append("R002: In risky country. +20 points.")
    
    if image_quality["blur_score"] > BLUR_THRESHOLD:
        score += 15
        messages.append("R003: Blurry text detected. +15 points.")
    
    if document_data["name_match_score"] < 0.6:
        score += 25
        messages.append("R004: Name mismatch. +25 points.")
    
    if document_data["watchlist_match_score"] > 0.5:
        score += 30
        messages.append("R005: Watchlist match. +30 points.")
    
    # Determine final status
    if score <= 30:
        tier = "Low"
    elif 31 <= score <= 70:
        tier = "Medium"
        status = "Flagged"
    else:
        tier = "High"
        status = "Rejected"
    
    messages.append(f"Final status: {status}, Tier: {tier}, Score: {score}")
    
    return {
        "validation": {
            "valid": True,
            "message": "Document processed successfully",
            "tamper_detected": False
        },
        "risk_analysis": {
            "status": status,
            "score": score,
            "tier": tier,
            "messages": messages
        },
        "document_data": document_data,
        "image_quality": image_quality
    }

def image_to_base64(image):
    """Convert PIL image to base64 string"""
    try:
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/jpeg;base64,{img_str}"
    except Exception as e:
        print(f"Error converting image to base64: {e}")
        return None

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Backend is running (Simplified Mode)"})

@app.route('/api/process-document', methods=['POST'])
def process_document():
    try:
        data = request.get_json()
        
        if 'image' not in data:
            return jsonify({"error": "No image data provided"}), 400
        
        # Load image from base64
        try:
            if ',' in data['image']:
                base64_string = data['image'].split(',')[1]
            else:
                base64_string = data['image']
            
            image_data = base64.b64decode(base64_string)
            image = Image.open(io.BytesIO(image_data))
            
            # Generate mock analysis
            analysis_result = generate_mock_analysis(image)
            
            result = {
                "success": True,
                "validation": analysis_result["validation"],
                "risk_analysis": analysis_result["risk_analysis"],
                "document_data": analysis_result["document_data"],
                "image_quality": analysis_result["image_quality"],
                "heatmap": None  # No heatmap in simplified mode
            }
            
            return jsonify(result)
            
        except Exception as e:
            return jsonify({"error": f"Image processing failed: {str(e)}"}), 500
        
    except Exception as e:
        print(f"Error processing document: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/upload-file', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Save file temporarily
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, file.filename)
        file.save(temp_path)
        
        try:
            # Process image file
            if file.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                image = Image.open(temp_path)
                image_base64 = image_to_base64(image)
                
                os.remove(temp_path)
                
                return jsonify({
                    "success": True,
                    "filename": file.filename,
                    "image": image_base64,
                    "message": "File processed successfully"
                })
            else:
                os.remove(temp_path)
                return jsonify({
                    "error": "Only JPG and PNG files are supported in simplified mode",
                    "suggestion": "Please convert your PDF to JPG/PNG or install Poppler for PDF support"
                }), 400
                
        except Exception as e:
            os.remove(temp_path)
            return jsonify({
                "error": f"File processing failed: {str(e)}",
                "suggestion": "Please ensure the file is a valid image format"
            }), 500
                
    except Exception as e:
        print(f"Error uploading file: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/documents', methods=['GET'])
def get_documents():
    """Get list of sample documents for the frontend"""
    sample_documents = [
        {
            "id": 1,
            "name": "AU-Liam Nguyen.pdf",
            "type": "Passport",
            "country": "Australia",
            "status": "Verified",
            "risk_score": 15,
            "risk_tier": "Low"
        },
        {
            "id": 2,
            "name": "BR-Mariana Silva.pdf",
            "type": "ID Card",
            "country": "Brazil",
            "status": "Flagged",
            "risk_score": 65,
            "risk_tier": "Medium"
        },
        {
            "id": 3,
            "name": "CA-Sophie Levesque.pdf",
            "type": "Passport",
            "country": "Canada",
            "status": "Verified",
            "risk_score": 25,
            "risk_tier": "Low"
        },
        {
            "id": 4,
            "name": "GB-Oliver Smith.pdf",
            "type": "Driving License",
            "country": "United Kingdom",
            "status": "Pending",
            "risk_score": 45,
            "risk_tier": "Medium"
        },
        {
            "id": 5,
            "name": "IN-Arjun Mehta.pdf",
            "type": "Aadhaar",
            "country": "India",
            "status": "Verified",
            "risk_score": 10,
            "risk_tier": "Low"
        }
    ]
    
    return jsonify({
        "success": True,
        "documents": sample_documents
    })

if __name__ == '__main__':
    print("Starting SafeCheck Backend (Simplified Mode)")
    print("Note: This version works without Tesseract and Poppler")
    print("For full OCR functionality, install Tesseract and Poppler")
    app.run(debug=True, host='0.0.0.0', port=5000)
