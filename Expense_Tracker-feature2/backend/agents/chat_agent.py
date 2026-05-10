import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class ChatAgent:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        self.client = Groq(api_key=self.api_key)

    def answer_question(self, raw_text: str, question: str, history: list = None):
        """
        Uses Groq LLM to answer questions based on the raw OCR text of a transaction.
        """
        if history is None:
            history = []

        system_prompt = f"""
        You are a helpful financial assistant for an Expense Tracker app.
        You have access to the raw OCR text of the user's most recent uploaded invoice or receipt.
        
        Raw OCR Text:
        ---
        {raw_text}
        ---
        
        Your goal is to answer the user's questions about this specific document accurately. 
        Even if the OCR text is messy or contains errors, try to infer the meaning. 
        If the user asks about specific letters, words, or numbers, refer strictly to the raw text provided.
        Be concise and helpful.
        """
        
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add history if needed (currently we only do one-off questions for simplicity, 
        # but the structure allows for multi-turn chat if we pass history)
        for msg in history:
            messages.append(msg)
            
        messages.append({"role": "user", "content": question})
        
        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.3,
                max_tokens=1024,
                top_p=1,
                stream=False
            )
            
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Chat Agent Error: {str(e)}")
            return "I'm sorry, I encountered an error while processing your request."

if __name__ == "__main__":
    agent = ChatAgent()
    print("Chat Agent Initialized")
