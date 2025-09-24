#!/usr/bin/env python3
"""
SafeCheck Application Startup Script
This script starts the Flask backend server for the SafeCheck document verification platform.
"""

import subprocess
import sys
import os
import webbrowser
import time
import threading

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import cv2
        import numpy
        import pdf2image
        import PIL
        import pytesseract
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please install dependencies using: pip install -r requirements.txt")
        return False

def start_backend():
    """Start the Flask backend server"""
    print("Starting SafeCheck backend server...")
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\nBackend server stopped")
    except Exception as e:
        print(f"Error starting backend: {e}")

def open_frontend():
    """Open the frontend in the default browser"""
    time.sleep(2)  # Wait for backend to start
    frontend_path = os.path.abspath("merged.html")
    webbrowser.open(f"file://{frontend_path}")

def main():
    print("SafeCheck Document Verification Platform")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check if required paths exist
    poppler_path = r"C:\Users\vidit\Downloads\Release-25.07.0-0\poppler-25.07.0\Library\bin"
    tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    
    if not os.path.exists(poppler_path):
        print(f"⚠️  Warning: Poppler path not found: {poppler_path}")
        print("   Please update the POPPLER_PATH in app.py")
    
    if not os.path.exists(tesseract_path):
        print(f"⚠️  Warning: Tesseract path not found: {tesseract_path}")
        print("   Please update the TESSERACT_CMD in app.py")
    
    print("\nStarting application...")
    print("Backend will run on: http://localhost:5000")
    print("Frontend will open in your default browser")
    print("Press Ctrl+C to stop the application")
    print("-" * 50)
    
    # Start frontend in a separate thread
    frontend_thread = threading.Thread(target=open_frontend)
    frontend_thread.daemon = True
    frontend_thread.start()
    
    # Start backend (this will block)
    start_backend()

if __name__ == "__main__":
    main()
