from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import datetime
import asyncio
from typing import List

from core.database import engine, Base, get_db
from models import Transaction
from agents.ocr_agent import OCRAgent
from agents.llm_agent import ExtractionAgent
from agents.analysis_agent import AnalysisAgent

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

# Shared state for agents
agents = {}
initialization_error = None

@app.on_event("startup")
async def startup_event():
    global initialization_error
    try:
        print("Initializing Agents in background...")
        agents["ocr"] = OCRAgent()
        agents["llm"] = ExtractionAgent()
        agents["analysis"] = AnalysisAgent()
        print("Agents initialized successfully.")
    except Exception as e:
        print(f"Failed to initialize agents: {e}")
        initialization_error = str(e)

@app.get("/")
async def root():
    return {"status": "ok", "message": "API is online"}

@app.post("/upload")
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if "ocr" not in agents:
        if initialization_error:
            raise HTTPException(status_code=500, detail=f"Agent initialization failed: {initialization_error}")
        raise HTTPException(status_code=503, detail="Agents are still initializing. Please wait a few seconds.")

    contents = await file.read()
    print(f"File uploaded: {file.filename}")
    
    if "ocr" not in agents:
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
