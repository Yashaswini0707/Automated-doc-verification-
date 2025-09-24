# SafeCheck - Document Verification Platform

A comprehensive document verification and risk assessment platform that combines computer vision, OCR, and risk analysis to validate identity documents.

## Features

- **Document Upload**: Support for PDF documents with drag-and-drop interface
- **OCR Processing**: Automatic text extraction using Tesseract OCR
- **Risk Analysis**: Multi-factor risk scoring based on various criteria
- **Image Quality Assessment**: Blur and contrast detection
- **Tamper Detection**: Basic photo region validation
- **Real-time Processing**: Instant document analysis and results
- **Interactive Dashboard**: Modern, responsive web interface
- **Authentication**: Firebase-based user authentication

## Prerequisites

Before running the application, ensure you have the following installed:

### Required Software
1. **Python 3.8+**
2. **Tesseract OCR**: Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)
3. **Poppler**: Download from [Poppler releases](https://github.com/oschwartz10612/poppler-windows/releases)

### Installation Paths
Update the paths in `app.py` to match your installation:

```python
POPPLER_PATH = r"C:\path\to\poppler\bin"
TESSERACT_CMD = r"C:\path\to\tesseract.exe"
```

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installations**:
   - Ensure Tesseract is accessible from command line
   - Ensure Poppler binaries are in the specified path

## Usage

### Quick Start
Run the startup script:
```bash
python start_app.py
```

This will:
- Check dependencies
- Start the Flask backend server
- Open the frontend in your browser

### Manual Start

1. **Start the backend server**:
   ```bash
   python app.py
   ```

2. **Open the frontend**:
   - Open `merged.html` in your web browser
   - Or serve it using a local web server

### Using the Application

1. **Login/Signup**: Use the authentication system to access the dashboard
2. **Upload Documents**: Drag and drop PDF files or click to browse
3. **View Results**: Click on uploaded files to see detailed analysis
4. **Review Risk Scores**: Check validation status and risk assessment
5. **Take Actions**: Approve, reject, or add comments to documents

## API Endpoints

The backend provides the following REST API endpoints:

- `GET /api/health` - Health check
- `POST /api/upload-file` - Upload and process PDF files
- `POST /api/process-document` - Process document images
- `GET /api/documents` - Get sample documents

## Risk Analysis Rules

The system applies the following risk scoring rules:

- **R001**: Document expiry validation
- **R002**: High-risk country detection (IR, KP, SY, RU)
- **R003**: Image quality issues (blur, low contrast)
- **R004**: Name mismatch detection
- **R005**: Watchlist matching
- **R006**: Tamper detection
- **R007**: Manual escalation flags

## Configuration

### Risk Thresholds
```python
BLUR_THRESHOLD = 0.75      # Normalized blur threshold
CONTRAST_THRESHOLD = 0.30  # Normalized contrast threshold
```

### Risk Tiers
- **Low Risk**: 0-30 points
- **Medium Risk**: 31-70 points  
- **High Risk**: 70+ points

## File Structure

```
├── app.py                 # Flask backend server
├── merged.html           # Frontend web application
├── requirements.txt      # Python dependencies
├── start_app.py         # Application startup script
├── README.md            # This file
└── Data/               # Sample documents
    ├── AU-Liam Nguyen.pdf
    ├── BR-Mariana Silva.pdf
    └── ...
```

## Troubleshooting

### Common Issues

1. **Tesseract not found**:
   - Ensure Tesseract is installed and path is correct
   - Check that `tesseract.exe` is accessible

2. **Poppler not found**:
   - Download Poppler for Windows
   - Update the `POPPLER_PATH` in `app.py`

3. **Backend connection failed**:
   - Ensure Flask server is running on port 5000
   - Check firewall settings
   - Verify no other service is using port 5000

4. **PDF processing errors**:
   - Ensure PDF files are not password protected
   - Check file size limits (10MB max)
   - Verify PDF is not corrupted

### Debug Mode

To run in debug mode:
```bash
python app.py
```

The server will start with debug logging enabled.

## Development

### Adding New Risk Rules

1. Modify the `check_risk_rules()` function in `app.py`
2. Add new pattern matching in `extract_document_data()`
3. Update the frontend to display new data

### Customizing the UI

1. Modify CSS styles in `merged.html`
2. Update JavaScript functions for new features
3. Add new API endpoints in `app.py`

## Security Notes

- This is a demonstration application
- Implement proper authentication for production use
- Add input validation and sanitization
- Use HTTPS in production environments
- Implement proper error handling and logging

## License

This project is for demonstration purposes. Please ensure you have appropriate licenses for all dependencies and comply with local regulations regarding document processing.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all dependencies are correctly installed
3. Check the console for error messages
4. Ensure file paths are correctly configured
