from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import datetime
import asyncio
from typing import List

from core.database import engine, Base, get_db
from models import Transaction
from pydantic import BaseModel
import importlib

# Lazy agent imports to handle missing dependencies
def get_agent(module_path, class_name):
    try:
        module = importlib.import_module(module_path)
        return getattr(module, class_name)()
    except Exception as e:
        print(f"Warning: Could not initialize {class_name} from {module_path}: {e}")
        return None

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Agentic AI Expense Tracker")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# Shared state for agents
agents = {}
initialization_error = None

@app.on_event("startup")
async def startup_event():
    global initialization_error
    print("Initializing Agents in background...")
    
    agents["ocr"] = get_agent("agents.ocr_agent", "OCRAgent")
    agents["llm"] = get_agent("agents.llm_agent", "ExtractionAgent")
    agents["analysis"] = get_agent("agents.analysis_agent", "AnalysisAgent")
    agents["chat"] = get_agent("agents.chat_agent", "ChatAgent")
    
    if not agents["chat"]:
        initialization_error = "Chat agent failed to load. Check your GROQ_API_KEY and dependencies."
    else:
        print("Essential agents initialized.")

@app.get("/")
async def root():
    return {"status": "ok", "message": "API is online"}

@app.post("/upload")
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=500, 
            detail="GROQ_API_KEY is missing. Please create a .env file in the backend directory and add your key: GROQ_API_KEY=your_key"
        )

    if not agents.get("ocr"):
        raise HTTPException(
            status_code=503, 
            detail="OCR Agent (Groq Vision) is not initialized. Please wait a few seconds or check your API key."
        )

    contents = await file.read()
    print(f"File uploaded: {file.filename}")
    
    if "ocr" not in agents or not agents["ocr"]:
        if initialization_error:
            raise HTTPException(status_code=500, detail=f"Agent initialization failed: {initialization_error}")
        raise HTTPException(status_code=503, detail="Agents are still initializing. Please wait a few seconds.")

    # 1. OCR Agent
    raw_text = agents["ocr"].extract_text(contents)
    print(f"Extracted Raw Text (length {len(raw_text)}):")
    print(f"--- RAW TEXT START ---\n{raw_text}\n--- RAW TEXT END ---")
    
    if not raw_text or len(raw_text.strip()) < 5:
        raise HTTPException(status_code=400, detail="OCR could not find enough text in the image. Please use a clearer photo.")
    
    # 2. LLM Agent
    if not agents.get("llm"):
         raise HTTPException(status_code=500, detail="LLM Extraction Agent is unavailable. Check your API key.")

    extracted_data = agents["llm"].extract_transactions(raw_text)
    print(f"AI Extracted Data: {extracted_data}")
    
    transactions_list = extracted_data.get("transactions", [])
    if not transactions_list:
        print("Warning: LLM found 0 transactions in the text.")
    
    saved_transactions = []
    for t_data in transactions_list:
        try:
            date_str = t_data.get("date")
            try:
                date_obj = datetime.datetime.strptime(str(date_str), "%Y-%m-%d").date()
            except:
                date_obj = datetime.date.today()
                
            new_transaction = Transaction(
                date=date_obj,
                merchant=t_data.get("merchant", "Unknown"),
                amount=float(t_data.get("amount", 0)),
                category=t_data.get("category", "Others"),
                type=t_data.get("type", "debit"),
                raw_text=raw_text
            )
            db.add(new_transaction)
            db.commit()
            db.refresh(new_transaction)
            saved_transactions.append(new_transaction)
            print(f"Saved transaction: {new_transaction.merchant} - RM {new_transaction.amount}")
        except Exception as e:
            print(f"Error saving transaction: {e}")
            db.rollback()
            
    return {
        "raw_text": raw_text,
        "extracted_data": extracted_data,
        "saved_count": len(saved_transactions)
    }

@app.get("/transactions")
async def get_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(Transaction.date.desc()).all()

@app.get("/analysis")
async def get_analysis(db: Session = Depends(get_db)):
    transactions = db.query(Transaction).all()
    tx_dicts = [
        {
            "amount": tx.amount,
            "category": tx.category,
            "merchant": tx.merchant,
            "type": tx.type
        } for tx in transactions
    ]
    if "analysis" not in agents:
        # Simple fallback analyzer
        total = sum(t['amount'] for t in tx_dicts)
        return {"total_spending": total, "count": len(tx_dicts), "category_breakdown": {}, "top_merchants": []}
        
    return agents["analysis"].analyze(tx_dicts)

@app.post("/chat")
async def chat_with_last_transaction(request: ChatRequest, db: Session = Depends(get_db)):
    if "chat" not in agents:
        raise HTTPException(status_code=503, detail="Chat agent is not initialized.")
    
    # Get the latest transaction
    last_transaction = db.query(Transaction).order_by(Transaction.created_at.desc()).first()
    
    if not last_transaction:
        return {"response": "No transactions found. Please upload a receipt first!"}
    
    raw_text = last_transaction.raw_text or "No text extracted for this transaction."
    
    response = agents["chat"].answer_question(raw_text, request.message)
    
    return {"response": response, "transaction_id": last_transaction.id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
