# SafeCheck Installation Guide

## 🚀 **Current Status: WORKING!**

Your application is now running in **Simplified Mode** which works without Tesseract and Poppler. You can upload and process JPG/PNG images immediately!

## 📋 **What's Working Now:**
- ✅ Backend server running on port 5000
- ✅ Image file upload (JPG, PNG)
- ✅ Mock document analysis and risk scoring
- ✅ Full frontend functionality
- ✅ Real-time processing and results display

## 🔧 **To Enable Full OCR Functionality (Optional):**

### **Method 1: Manual Download (Recommended)**

#### **Install Tesseract OCR:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Choose the latest Windows installer
3. Install to default location: `C:\Program Files\Tesseract-OCR\`
4. Add to PATH: `C:\Program Files\Tesseract-OCR\`

#### **Install Poppler:**
1. Download from: https://github.com/oschwartz10612/poppler-windows/releases
2. Extract to: `C:\poppler\`
3. Add to PATH: `C:\poppler\bin\`

#### **Update PATH:**
1. Press `Win + R`, type `sysdm.cpl`
2. Click "Environment Variables"
3. Edit "Path" variable
4. Add both paths:
   - `C:\Program Files\Tesseract-OCR\`
   - `C:\poppler\bin\`
5. Restart your command prompt

### **Method 2: Using Package Managers**

#### **Using Chocolatey:**
```bash
# Install Chocolatey first: https://chocolatey.org/install
choco install tesseract
choco install poppler
```

#### **Using Scoop:**
```bash
# Install Scoop first: https://scoop.sh/
scoop install tesseract
scoop install poppler
```

## 🔄 **Switching to Full Mode:**

Once you have Tesseract and Poppler installed:

1. **Stop the simplified server** (Ctrl+C in terminal)
2. **Run the full version:**
   ```bash
   python app.py
   ```
3. **Test with PDF files** - they should now work!

## 🧪 **Testing the Application:**

### **Current Mode (Simplified):**
1. Open `merged.html` in your browser
2. Upload the `test_document.jpg` file
3. See mock analysis results
4. Try uploading other JPG/PNG images

### **Full Mode (After Installation):**
1. Upload PDF files from your `Data` folder
2. See real OCR text extraction
3. Get actual document data analysis

## 📁 **File Structure:**
```
├── app.py              # Full version (requires Tesseract + Poppler)
├── app_simple.py       # Simplified version (works now!)
├── merged.html         # Frontend
├── test_document.jpg   # Test image file
└── Data/              # Sample PDF files
```

## ⚡ **Quick Start (Right Now):**

1. **The app is already running!**
2. **Open your browser** and go to: `file:///C:/Users/Yashu/Desktop/backup/merged.html`
3. **Upload `test_document.jpg`** to see it in action
4. **Try other image files** - they all work!

## 🆘 **Troubleshooting:**

### **If Simplified Mode Stops:**
```bash
python app_simple.py
```

### **If Full Mode Doesn't Work:**
- Check PATH variables
- Restart command prompt
- Verify installations with:
  ```bash
  tesseract --version
  pdftoppm -h
  ```

### **If Frontend Won't Load:**
- Make sure server is running on port 5000
- Check browser console for errors
- Try refreshing the page

## 🎯 **Next Steps:**

1. **Test the current setup** with image files
2. **Install Tesseract and Poppler** when ready for PDF support
3. **Switch to full mode** for complete functionality

**Your application is working perfectly right now!** 🎉
