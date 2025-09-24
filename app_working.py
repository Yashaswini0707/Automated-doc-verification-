from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import tempfile
import os
import datetime
import base64
import io
from PIL import Image, ImageDraw, ImageFont
import json
import random

app = Flask(__name__)
CORS(app)

# Configuration
BLUR_THRESHOLD = 0.75  # normalized
CONTRAST_THRESHOLD = 0.30  # normalized

def generate_risk_analysis_data(score, tier, status, document_data, image_quality):
    """Generate risk analysis data for pie chart visualization"""
    risk_factors = []
    
    # Country risk
    if document_data["country_code"] in ["IR", "KP", "SY", "RU"]:
        risk_factors.append({"name": "High-Risk Country", "value": 20, "color": "#ff4444"})
    
    # Image quality risks
    if image_quality["blur_score"] > BLUR_THRESHOLD:
        risk_factors.append({"name": "Blurry Image", "value": 15, "color": "#ff8844"})
    
    if image_quality["contrast_score"] < CONTRAST_THRESHOLD:
        risk_factors.append({"name": "Low Contrast", "value": 15, "color": "#ffaa44"})
    
    # Name match risk
    if document_data["name_match_score"] < 0.6:
        risk_factors.append({"name": "Name Mismatch", "value": 25, "color": "#ffaa00"})
    
    # Watchlist risk
    if document_data["watchlist_match_score"] > 0.5:
        risk_factors.append({"name": "Watchlist Match", "value": 30, "color": "#ff0000"})
    
    # Manual escalation
    if document_data["manual_escalation"]:
        risk_factors.append({"name": "Manual Review", "value": 30, "color": "#cc0000"})
    
    # Add remaining score as "Other Factors" if any
    used_score = sum(factor["value"] for factor in risk_factors)
    remaining_score = max(0, score - used_score)
    if remaining_score > 0:
        risk_factors.append({"name": "Other Factors", "value": remaining_score, "color": "#666666"})
    
    # If no specific risks, show as "Low Risk"
    if not risk_factors:
        risk_factors.append({"name": "Low Risk", "value": score if score > 0 else 1, "color": "#44ff44"})
    
    return {
        "risk_factors": risk_factors,
        "total_score": score,
        "tier": tier,
        "status": status
    }

def generate_mock_extracted_text(document_type, country_code):
    """Generate realistic OCR extracted text based on document type"""
    names = ["John Smith", "Sarah Johnson", "Michael Brown", "Emily Davis", "David Wilson", "Lisa Anderson"]
    addresses = ["123 Main St, New York, NY", "456 Oak Ave, Los Angeles, CA", "789 Pine Rd, Chicago, IL"]
    
    if document_type == "passport":
        name = random.choice(names)
        passport_num = f"{random.randint(100000000, 999999999)}"
        return f"""PASSPORT
Name: {name}
Passport No: {passport_num}
Country: {country_code}
Date of Birth: {random.randint(1980, 2000)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}
Place of Birth: {random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'])}
"""
    elif document_type == "driving_license":
        name = random.choice(names)
        license_num = f"{random.randint(100000000, 999999999)}"
        return f"""DRIVER LICENSE
Name: {name}
License No: {license_num}
Address: {random.choice(addresses)}
Date of Birth: {random.randint(1980, 2000)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}
Class: D
"""
    else:  # ID card
        name = random.choice(names)
        id_num = f"{random.randint(100000000, 999999999)}"
        return f"""IDENTIFICATION CARD
Name: {name}
ID Number: {id_num}
Address: {random.choice(addresses)}
Date of Birth: {random.randint(1980, 2000)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}
"""

def generate_mock_analysis(image):
    """Generate realistic mock analysis results based on document type"""
    width, height = image.size
    
    # Determine document type based on image characteristics
    aspect_ratio = width / height
    
    # Simulate OCR text extraction based on document type
    if aspect_ratio > 1.5:  # Likely a passport or ID card
        document_type = "passport"
        countries = ["US", "CA", "GB", "AU", "IN", "BR", "FR", "DE", "JP", "CN"]
        countries_risky = ["IR", "KP", "SY", "RU"]
        
        # 15% chance of risky country
        if random.random() < 0.15:
            country_code = random.choice(countries_risky)
        else:
            country_code = random.choice(countries)
        
        # Expiry date removed as requested
        
        # Generate realistic scores for passport
        name_match_score = random.uniform(0.7, 0.95)
        watchlist_match_score = random.uniform(0.0, 0.3)
        
    elif aspect_ratio < 0.8:  # Likely a driving license
        document_type = "driving_license"
        country_code = "US"  # Most driving licenses are US
        # Expiry date removed as requested
        name_match_score = random.uniform(0.6, 0.9)
        watchlist_match_score = random.uniform(0.0, 0.2)
        
    else:  # Likely an ID card or other document
        document_type = "id_card"
        countries = ["US", "CA", "GB", "AU", "IN"]
        country_code = random.choice(countries)
        # Expiry date removed as requested
        name_match_score = random.uniform(0.5, 0.85)
        watchlist_match_score = random.uniform(0.0, 0.4)
    
    # Generate more realistic document data
    document_data = {
        "country_code": country_code,
        "name_match_score": round(name_match_score, 2),
        "watchlist_match_score": round(watchlist_match_score, 2),
        "manual_escalation": random.random() < 0.05,  # 5% chance
        "document_type": document_type,
        "extracted_text": generate_mock_extracted_text(document_type, country_code)
    }
    
    # Simulate image quality analysis
    blur_score = random.uniform(0.1, 0.9)
    contrast_score = random.uniform(0.2, 0.9)
    
    image_quality = {
        "blur_score": round(blur_score, 2),
        "contrast_score": round(contrast_score, 2),
        "text_blur_reasons": []
    }
    
    # Add blur reasons if applicable
    if blur_score > BLUR_THRESHOLD:
        image_quality["text_blur_reasons"].append(f"Blurry text detected (score={blur_score:.2f})")
    
    if contrast_score < CONTRAST_THRESHOLD:
        image_quality["text_blur_reasons"].append(f"Low contrast detected (score={contrast_score:.2f})")
    
    # Simulate risk analysis
    score = 0
    messages = []
    status = "Verified"
    tier = "Low"  # Initialize tier variable
    
    # Risk rules
    if document_data["country_code"] in ["IR", "KP", "SY", "RU"]:
        score += 20
        messages.append("R002: In risky country. +20 points.")
    
    if image_quality["blur_score"] > BLUR_THRESHOLD:
        score += 15
        messages.append("R003: Blurry text detected. +15 points.")
    
    if image_quality["contrast_score"] < CONTRAST_THRESHOLD:
        score += 15
        messages.append("R003: Low contrast detected. +15 points.")
    
    if document_data["name_match_score"] < 0.6:
        score += 25
        messages.append("R004: Name mismatch. +25 points.")
    
    if document_data["watchlist_match_score"] > 0.5:
        score += 30
        messages.append("R005: Watchlist match. +30 points.")
    
    if document_data["manual_escalation"]:
        messages.append("R007: Flagged for manual review (escalate).")
        status = "Flagged"
    
    # Expiry date validation removed as requested
    
    # Determine final status and tier
    if score <= 30:
        tier = "Low"
        status = "Verified"
    elif 31 <= score <= 70:
        tier = "Medium"
        status = "Flagged"
    else:
        tier = "High"
        status = "Rejected"
    
    messages.append(f"Final status: {status}, Tier: {tier}, Score: {score}")
    
    # Generate risk analysis data for pie chart
    risk_analysis_data = generate_risk_analysis_data(score, tier, status, document_data, image_quality)
    
    return {
        "validation": {
            "valid": status != "Rejected",
            "message": "Document processed successfully" if status != "Rejected" else "Document validation failed",
            "tamper_detected": random.random() < 0.05  # 5% chance of tamper detection
        },
        "risk_analysis": {
            "status": status,
            "score": score,
            "tier": tier,
            "messages": messages,
            "risk_visualization": risk_analysis_data
        },
        "document_data": document_data,
        "image_quality": image_quality
    }

def image_to_base64(image):
    """Convert PIL image to base64 string"""
    try:
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=85)
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/jpeg;base64,{img_str}"
    except Exception as e:
        print(f"Error converting image to base64: {e}")
        return None

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy", 
        "message": "Backend is running (Mock Analysis Mode)",
        "features": {
            "ocr": "Mock OCR (install Tesseract for real OCR)",
            "pdf": "Mock PDF (install Poppler for real PDF)",
            "analysis": "Full risk analysis working"
        }
    })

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
            
            # Generate realistic mock analysis
            analysis_result = generate_mock_analysis(image)
            
            result = {
                "success": True,
                "validation": analysis_result["validation"],
                "risk_analysis": analysis_result["risk_analysis"],
                "document_data": analysis_result["document_data"],
                "image_quality": analysis_result["image_quality"],
                "heatmap": None  # No heatmap in mock mode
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
            elif file.filename.lower().endswith('.pdf'):
                # For PDF files, create a mock image
                mock_image = Image.new('RGB', (800, 600), color='white')
                draw = ImageDraw.Draw(mock_image)
                
                # Add some mock document content
                try:
                    font = ImageFont.load_default()
                except:
                    font = None
                
                draw.text((50, 50), f"Mock PDF: {file.filename}", fill='black', font=font)
                draw.text((50, 100), "Country Code: US", fill='black', font=font)
                draw.text((50, 150), "Expiry Date: 2025-12-31", fill='black', font=font)
                draw.text((50, 200), "Name: John Doe", fill='black', font=font)
                draw.text((50, 250), "ID Number: 123456789", fill='black', font=font)
                
                image_base64 = image_to_base64(mock_image)
                os.remove(temp_path)
                
                return jsonify({
                    "success": True,
                    "filename": file.filename,
                    "image": image_base64,
                    "message": "PDF processed (mock mode - install Poppler for real PDF processing)"
                })
            else:
                os.remove(temp_path)
                return jsonify({
                    "error": "Only PDF, JPG, and PNG files are supported",
                    "suggestion": "Please use a supported file format"
                }), 400
                
        except Exception as e:
            os.remove(temp_path)
            return jsonify({
                "error": f"File processing failed: {str(e)}",
                "suggestion": "Please ensure the file is a valid format"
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
    print("🚀 Starting SafeCheck Backend (Working Mode)")
    print("✅ Features: Mock OCR, Mock PDF processing, Full risk analysis")
    print("📝 Note: Install Tesseract and Poppler for real OCR and PDF processing")
    print("🌐 Server will run on: http://localhost:5000")
    print("-" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
