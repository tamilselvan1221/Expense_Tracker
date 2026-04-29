import easyocr
import cv2
import numpy as np
from PIL import Image
import io

class OCRAgent:
    def __init__(self):
        self.reader = easyocr.Reader(['en'])
        
    def preprocess_image(self, image_bytes):
        """
        Preprocess the image for better OCR accuracy.
        - Grayscale conversion
        - Thresholding
        """
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Could not decode image")

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding (Otsu's thresholding)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return thresh

    def extract_text(self, image_bytes):
        """
        Run OCR on the preprocessed image.
        """
        try:
            processed_img = self.preprocess_image(image_bytes)
            
            # EasyOCR can take numpy arrays
            results = self.reader.readtext(processed_img)
            
            # Combine results into a single string
            extracted_text = " ".join([res[1] for res in results])
            return extracted_text
        except Exception as e:
            print(f"OCR Error: {str(e)}")
            return ""

if __name__ == "__main__":
    agent = OCRAgent()
    print("OCR Agent Initialized")
