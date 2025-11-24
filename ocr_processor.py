from PIL import Image
import os

try:
    import pytesseract
    # Configure tesseract path for Windows
    if os.name == 'nt':  # Windows
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe'
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"Tesseract found at: {path}")
                break
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("pytesseract module not installed")

class TesseractOCR:
    def __init__(self):
        """Initialize Tesseract OCR processor"""
        self.tesseract_available = TESSERACT_AVAILABLE
        if not self.tesseract_available:
            print("Warning: pytesseract not installed. OCR functionality will be limited.")
    
    def extract_from_image(self, image_path):
        """Extract text from image using Tesseract OCR"""
        if not self.tesseract_available:
            return self._fallback_ocr(image_path)
        
        try:
            image = Image.open(image_path)
            # Use pytesseract to extract text
            text = pytesseract.image_to_string(image)
            if not text or not text.strip():
                return "[No text detected in image]"
            return text
        except FileNotFoundError:
            print("Tesseract executable not found. Please install Tesseract OCR.")
            print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")
            return self._fallback_ocr(image_path)
        except Exception as e:
            print(f"OCR Error: {str(e)}")
            return self._fallback_ocr(image_path)
    
    def extract_table(self, image_path):
        """Extract table data from image"""
        if not self.tesseract_available:
            return self._fallback_ocr(image_path)
        
        try:
            image = Image.open(image_path)
            # Use config optimized for tables
            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(image, config=custom_config)
            if not text or not text.strip():
                return "[No table data detected in image]"
            return text
        except Exception as e:
            print(f"Table OCR Error: {str(e)}")
            return self._fallback_ocr(image_path)
    
    def _fallback_ocr(self, image_path):
        """Fallback when Tesseract is not available"""
        return f"[Image uploaded: {os.path.basename(image_path)}. Tesseract OCR not installed - text extraction unavailable. Please install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki]"
