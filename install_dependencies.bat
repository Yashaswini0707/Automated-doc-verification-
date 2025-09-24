@echo off
echo ========================================
echo SafeCheck Dependencies Installation
echo ========================================
echo.

echo Step 1: Installing Tesseract OCR...
echo Please download and install Tesseract from:
echo https://github.com/UB-Mannheim/tesseract/wiki
echo.
echo After installation, add this to your PATH:
echo C:\Program Files\Tesseract-OCR\
echo.

echo Step 2: Installing Poppler...
echo Please download Poppler from:
echo https://github.com/oschwartz10612/poppler-windows/releases
echo.
echo Extract to C:\poppler\ and add to PATH:
echo C:\poppler\bin\
echo.

echo Step 3: Adding to PATH...
echo 1. Press Win + R, type sysdm.cpl
echo 2. Click Environment Variables
echo 3. Edit Path variable
echo 4. Add both paths above
echo 5. Restart command prompt
echo.

echo Step 4: Testing installation...
echo After installation, run this command to test:
echo tesseract --version
echo pdftoppm -h
echo.

pause
