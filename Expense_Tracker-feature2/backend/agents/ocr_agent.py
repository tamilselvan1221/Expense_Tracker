import os
import base64
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class OCRAgent:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        self.client = Groq(api_key=self.api_key)

    def extract_text(self, image_bytes):
        """
        Uses Groq Vision model (Llama 3.2) to extract text from image bytes.
        """
        try:
            # Convert bytes to base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            
            response = self.client.chat.completions.create(
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text", 
                                "text": "Please extract all the text from this receipt/invoice image. Return only the raw text found, maintaining the layout as much as possible."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                },
                            },
                        ],
                    }
                ],
                temperature=0.1,
                max_tokens=1024,
            )
            
            extracted_text = response.choices[0].message.content
            return extracted_text
        except Exception as e:
            print(f"Groq Vision OCR Error: {str(e)}")
            return ""

if __name__ == "__main__":
    agent = OCRAgent()
    print("Groq Vision OCR Agent Initialized")

