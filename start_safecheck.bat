@echo off
echo ========================================
echo    SafeCheck Application Startup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Check if required files exist
if not exist "app_working.py" (
    echo ❌ Error: app_working.py not found!
    echo Make sure you're in the correct directory.
    pause
    exit /b 1
)

if not exist "merged.html" (
    echo ❌ Error: merged.html not found!
    echo Make sure you're in the correct directory.
    pause
    exit /b 1
)

echo ✅ All required files found
echo.

REM Kill any existing Python processes
echo 🧹 Cleaning up existing processes...
taskkill /f /im python.exe >nul 2>&1

REM Start the server
echo 🚀 Starting SafeCheck Backend Server...
echo.
echo ========================================
echo    Server Information
echo ========================================
echo 🌐 Backend URL: http://localhost:5000
echo 📱 Frontend: Open merged.html in your browser
echo 📊 Features: Mock OCR, Risk Analysis, Pie Charts
echo.
echo 🎯 How to use:
echo 1. Open merged.html in your web browser
echo 2. Upload documents (PDF, JPG, PNG)
echo 3. View risk analysis with pie chart visualizations
echo 4. See document type detection and scoring
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python app_working.py

echo.
echo 🛑 Server stopped
pause
