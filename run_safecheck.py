#!/usr/bin/env python3
"""
SafeCheck Application Startup Script
===================================

This script starts the SafeCheck backend server with all features enabled.
The application provides document processing, risk analysis, and pie chart visualizations.

Features:
- Mock OCR and PDF processing (works without Tesseract/Poppler)
- Full risk analysis with pie chart visualizations
- Document type detection (passport, driving license, ID card)
- Real-time risk scoring and tier classification
- Interactive web interface

Usage:
    python run_safecheck.py

The server will start on http://localhost:5000
Open merged.html in your browser to access the frontend.
"""

import sys
import os
import subprocess
import time
import requests
from pathlib import Path

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = [
        'flask', 'flask_cors', 'opencv-python', 'numpy', 
        'pdf2image', 'pillow', 'pytesseract'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'opencv-python':
                import cv2
            elif package == 'flask_cors':
                import flask_cors
            elif package == 'pdf2image':
                import pdf2image
            elif package == 'pillow':
                import PIL
            elif package == 'pytesseract':
                import pytesseract
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def check_server_health():
    """Check if the server is already running"""
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=2)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Server is already running: {data['message']}")
            return True
    except:
        pass
    return False

def start_server():
    """Start the SafeCheck backend server"""
    print("🚀 Starting SafeCheck Backend Server...")
    print("=" * 50)
    
    # Check if app_working.py exists
    if not os.path.exists('app_working.py'):
        print("❌ Error: app_working.py not found!")
        print("   Make sure you're in the correct directory.")
        return False
    
    try:
        # Start the server
        process = subprocess.Popen([
            sys.executable, 'app_working.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait a moment for server to start
        time.sleep(3)
        
        # Check if server started successfully
        if check_server_health():
            print("✅ SafeCheck Backend Server is running!")
            print("🌐 Server URL: http://localhost:5000")
            print("📱 Frontend: Open merged.html in your browser")
            print("📊 Features: Mock OCR, Risk Analysis, Pie Charts")
            print("\n" + "=" * 50)
            print("🎯 How to use:")
            print("1. Open merged.html in your web browser")
            print("2. Upload documents (PDF, JPG, PNG)")
            print("3. View risk analysis with pie chart visualizations")
            print("4. See document type detection and scoring")
            print("\nPress Ctrl+C to stop the server")
            
            # Keep the server running
            try:
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping server...")
                process.terminate()
                print("✅ Server stopped")
            
            return True
        else:
            print("❌ Server failed to start properly")
            process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return False

def main():
    """Main function"""
    print("SafeCheck Application Startup")
    print("=" * 30)
    
    # Check if we're in the right directory
    if not os.path.exists('merged.html'):
        print("❌ Error: merged.html not found!")
        print("   Make sure you're in the SafeCheck project directory.")
        return
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check if server is already running
    if check_server_health():
        print("✅ Server is already running!")
        print("🌐 Server URL: http://localhost:5000")
        print("📱 Frontend: Open merged.html in your browser")
        return
    
    # Start the server
    start_server()

if __name__ == "__main__":
    main()
