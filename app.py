from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import cv2
import numpy as np
from pdf2image import convert_from_path
import tempfile
import os
import datetime
import pytesseract
import re
import base64
import io
from PIL import Image
import json

app = Flask(__name__)
CORS(app)

# Configuration
POPPLER_PATH = None  # Will try to find poppler automatically
TESSERACT_CMD = None  # Will try to find tesseract automatically

# Try to find tesseract automatically
try:
    import shutil
    tesseract_path = shutil.which("tesseract")
    if tesseract_path:
        TESSERACT_CMD = tesseract_path
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
        print(f"Found Tesseract at: {TESSERACT_CMD}")
    else:
        print("Warning: Tesseract not found in PATH")
except Exception as e:
    print(f"Error finding Tesseract: {e}")

# Try to find poppler automatically
try:
    import shutil
    poppler_path = shutil.which("pdftoppm")
    if poppler_path:
        # Extract directory from pdftoppm path
        POPPLER_PATH = os.path.dirname(poppler_path)
        print(f"Found Poppler at: {POPPLER_PATH}")
    else:
        print("Warning: Poppler not found in PATH")
except Exception as e:
    print(f"Error finding Poppler: {e}")

BLUR_THRESHOLD = 0.75  # normalized
CONTRAST_THRESHOLD = 0.30  # normalized

def normalize_blur(lap_var):
    return min(lap_var / 1000.0, 1.0)

def generate_heatmap(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    lap_var = lap.var()
    heatmap = cv2.normalize(np.abs(lap), None, 0, 255, cv2.NORM_MINMAX)
    heatmap = cv2.applyColorMap(heatmap.astype(np.uint8), cv2.COLORMAP_JET)
    return heatmap, lap_var

def extract_document_data(image):
    tmp_path = os.path.join(tempfile.gettempdir(), "ocr_temp.jpg")
    cv2.imwrite(tmp_path, image)
    text = pytesseract.image_to_string(tmp_path)
    os.remove(tmp_path)
    print("OCR Extracted Text:\n", text)

    patterns = {
        "expiry_date": r"(?:Expiry Date|Exp\. Date)[:\s]([\d]{4}-[\d]{2}-[\d]{2})|Date of Birth[:\s]([\d]{2}/[\d]{2}/[\d]{4})|Year of Birth[:\s]*([\d]{4})",
        "country_code": r"Country Code[:\s]*([A-Z]{2})|IND",
        "name_match_score": r"Name Match Score[:\s]([\d.]+)|Name[:\s]([A-Za-z ]+)",
        "watchlist_match_score": r"Watchlist Match Score[:\s]*([\d.]+)",
        "manual_escalation": r"Manual Escalation[:\s]*(TRUE|FALSE)"
    }
    data = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            if key == "expiry_date":
                for group in match.groups():
                    if group:
                        data[key] = group
                        break
            elif key == "country_code":
                if match.group(1):
                    data[key] = match.group(1)
                else:
                    data[key] = "IND"
            elif key in ["name_match_score", "watchlist_match_score"]:
                try:
                    val = match.group(1) if match.group(1) else 1.0
                    data[key] = float(val)
                except:
                    data[key] = 1.0
            elif key == "manual_escalation":
                data[key] = match.group(1).strip().upper() == "TRUE"
            else:
                data[key] = match.group(1)
        else:
            data[key] = None if key not in ["name_match_score", "watchlist_match_score", "manual_escalation"] else 0.0
    return data

def check_text_blur(image):
    # Check blurriness and contrast for the whole text region (entire image)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    blur_score = normalize_blur(lap_var)
    contrast_score = np.std(gray) / 255.0
    reasons = []
    if blur_score > BLUR_THRESHOLD:
        reasons.append(f"Blurry text detected (score={blur_score:.2f})")
    if contrast_score < CONTRAST_THRESHOLD:
        reasons.append(f"Low contrast detected (score={contrast_score:.2f})")
    return blur_score, contrast_score, reasons

def check_risk_rules(document, text_blur_reasons):
    today = datetime.date.today()
    messages = []
    status = "Verified"
    score = 0

    expiry_date = document.get("expiry_date")
    if expiry_date:
        try:
            if len(expiry_date) == 4:  # Aadhaar DOB
                pass
            elif "/" in expiry_date:   # PAN DOB
                pass
            else:
                expiry = datetime.datetime.strptime(expiry_date, "%Y-%m-%d").date()
                if expiry < today:
                    messages.append("R001: Document expired. Status: Rejected. Score: 0")
                    status = "Rejected"
                    score = 0
                    return status, score, messages
        except Exception:
            messages.append("R001: Invalid expiry date format.")

    if document.get("country_code") in ["IR", "KP", "SY", "RU"]:
        messages.append("R002: In risky country. +20 points.")
        score += 20

    if text_blur_reasons:
        for reason in text_blur_reasons:
            messages.append(f"R003: {reason} +15 points.")
            score += 15

    if document.get("name_match_score", 1) < 0.6:
        messages.append("R004: Name mismatch. +25 points.")
        score += 25

    if document.get("watchlist_match_score", 0) > 0.5:
        messages.append("R005: Watchlist match. +30 points.")
        score += 30

    if document.get("tamper_detected"):
        messages.append("R006: Tamper detected. Status: Rejected. Score: 0")
        status = "Rejected"
        score = 0
        return status, score, messages

    if document.get("manual_escalation"):
        messages.append("R007: Flagged for manual review (escalate).")
        status = "Flagged"

    if status == "Verified":
        if score <= 30:
            tier = "Low"
        elif 31 <= score <= 70:
            tier = "Medium"
            status = "Flagged"
        else:
            tier = "High"
            status = "Rejected"
        messages.append(f"Final status: {status}, Tier: {tier}, Score: {score}")

    return status, score, messages

def validate_card(image, document):
    height, width = image.shape[:2]
    heatmap, lap_var = generate_heatmap(image)
    blur_score, contrast_score, text_blur_reasons = check_text_blur(image)
    document["blur_score"] = blur_score
    document["contrast_score"] = contrast_score

    # Tamper detection: check if photo region is out of bounds or missing
    x1, y1, x2, y2 = 600, 100, 800, 300
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(width, x2), min(height, y2)
    print(f"Photo region coordinates: x1={x1}, y1={y1}, x2={x2}, y2={y2}")
    if x2 <= x1 or y2 <= y1:
        document["tamper_detected"] = True
        return False, "Photo region out of bounds", heatmap, text_blur_reasons
    photo_crop = image[y1:y2, x1:x2]
    photo_gray = cv2.cvtColor(photo_crop, cv2.COLOR_BGR2GRAY)
    non_zero = cv2.countNonZero(photo_gray)
    if non_zero < 500:
        document["tamper_detected"] = True
        return False, "Photo missing", heatmap, text_blur_reasons

    document["tamper_detected"] = False
    return True, "Valid card (no face check)", heatmap, text_blur_reasons

def load_image_from_base64(base64_string):
    """Load image from base64 string"""
    try:
        # Remove data URL prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)
        
        # Convert to PIL Image
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Convert to OpenCV format
        opencv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        return opencv_image
    except Exception as e:
        print(f"Error loading image from base64: {e}")
        return None

def image_to_base64(image):
    """Convert OpenCV image to base64 string"""
    try:
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(rgb_image)
        
        # Convert to base64
        buffer = io.BytesIO()
        pil_image.save(buffer, format='JPEG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/jpeg;base64,{img_str}"
    except Exception as e:
        print(f"Error converting image to base64: {e}")
        return None

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Backend is running"})

@app.route('/api/process-document', methods=['POST'])
def process_document():
    try:
        data = request.get_json()
        
        if 'image' not in data:
            return jsonify({"error": "No image data provided"}), 400
        
        # Load image from base64
        image = load_image_from_base64(data['image'])
        if image is None:
            return jsonify({"error": "Failed to load image"}), 400
        
        print("Image shape:", image.shape)
        
        # Extract document data
        document = extract_document_data(image)
        
        # Set default values for testing
        document.setdefault("expiry_date", "2024-09-01")
        document.setdefault("country_code", "SY")
        document.setdefault("name_match_score", 0.5)
        document.setdefault("watchlist_match_score", 0.6)
        document.setdefault("manual_escalation", False)
        document["tamper_detected"] = False
        
        # Validate card
        valid, msg, heatmap, text_blur_reasons = validate_card(image, document)
        
        # Check risk rules
        status, score, messages = check_risk_rules(document, text_blur_reasons)
        
        # Convert heatmap to base64 for frontend
        heatmap_base64 = None
        if heatmap is not None:
            heatmap_base64 = image_to_base64(heatmap)
        
        # Determine risk tier
        if score <= 30:
            risk_tier = "Low"
        elif 31 <= score <= 70:
            risk_tier = "Medium"
        else:
            risk_tier = "High"
        
        result = {
            "success": True,
            "validation": {
                "valid": valid,
                "message": msg,
                "tamper_detected": document.get("tamper_detected", False)
            },
            "risk_analysis": {
                "status": status,
                "score": score,
                "tier": risk_tier,
                "messages": messages
            },
            "document_data": document,
            "image_quality": {
                "blur_score": document.get("blur_score", 0),
                "contrast_score": document.get("contrast_score", 0),
                "text_blur_reasons": text_blur_reasons
            },
            "heatmap": heatmap_base64
        }
        
        return jsonify(result)
        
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
        
        # Process PDF to image
        if file.filename.lower().endswith('.pdf'):
            try:
                if POPPLER_PATH:
                    pages = convert_from_path(temp_path, dpi=200, first_page=1, last_page=1, poppler_path=POPPLER_PATH)
                else:
                    pages = convert_from_path(temp_path, dpi=200, first_page=1, last_page=1)
                
                if pages:
                    # Convert PIL image to OpenCV format
                    pil_image = pages[0]
                    opencv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                    
                    # Convert to base64 for response
                    image_base64 = image_to_base64(opencv_image)
                    
                    # Clean up temp file
                    os.remove(temp_path)
                    
                    return jsonify({
                        "success": True,
                        "filename": file.filename,
                        "image": image_base64,
                        "message": "File processed successfully"
                    })
                else:
                    os.remove(temp_path)
                    return jsonify({"error": "Failed to convert PDF to image"}), 500
            except Exception as e:
                os.remove(temp_path)
                return jsonify({
                    "error": f"PDF processing failed: {str(e)}. Please install Poppler or use image files instead.",
                    "suggestion": "Try uploading a JPG or PNG image file instead of PDF"
                }), 500
        else:
            # Handle other image formats
            image = cv2.imread(temp_path)
            if image is not None:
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
                return jsonify({"error": "Failed to load image"}), 500
                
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
    app.run(debug=True, host='0.0.0.0', port=5000)
