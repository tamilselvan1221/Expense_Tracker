import os
from groq import Groq
import json
import re
from dotenv import load_dotenv

load_dotenv()

class ExtractionAgent:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        self.client = Groq(api_key=self.api_key)

    def clean_ocr_text(self, text):
        """
        Minor cleaning before sending to LLM.
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def extract_transactions(self, raw_text):
        """
        Uses Groq LLM to extract structured transaction data from raw OCR text.
        """
        prompt = f"""
        You are an expert financial assistant. Your task is to extract transaction details from the following raw OCR text of a receipt or invoice.
        
        Raw OCR Text:
        ---
        {raw_text}
        ---
        
        Extract the following fields for each transaction found:
        - date: The date of the transaction (format: YYYY-MM-DD). If year is missing, assume 2024.
        - merchant: The name of the store, company, or service provider.
        - amount: The total numerical amount paid (as a float).
        - category: Categorize the expense (e.g., Food, Groceries, Utilities, Transport, Shopping, Healthcare, Others).
        - type: Set to "debit" for expenses or "credit" for refunds/income.
        
        Strictly output ONLY valid JSON in the following format:
        {{
          "transactions": [
            {{
              "date": "YYYY-MM-DD",
              "merchant": "string",
              "amount": number,
              "category": "string",
              "type": "debit/credit"
            }}
          ]
        }}
        
        If you cannot find specific information, provide your best guess or omit if completely unclear.
        """
        
        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=1024,
                top_p=1,
                stream=False,
                response_format={"type": "json_object"}
            )
            
            response_content = completion.choices[0].message.content
            data = json.loads(response_content)
            return data
        except Exception as e:
            print(f"LLM Extraction Error: {str(e)}")
            return {"transactions": []}

if __name__ == "__main__":
    # Test block
    agent = ExtractionAgent()
    print("Extraction Agent Initialized")
