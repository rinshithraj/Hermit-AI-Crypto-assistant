"""
FastAPI Server for Hermit AI
Exposes the Python engine to the Flutter UI via localhost HTTP.
"""
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from backend.ai_engine.hermit_engine import get_hermit_ai_engine, shutdown_engine

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Hermit AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = get_hermit_ai_engine(enable_voice=False)

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

@app.get("/api/status")
def status():
    return engine.get_status()

@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        response = engine.process_user_input(req.message, use_voice_output=False, session_id=req.session_id)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sessions")
def sessions():
    return engine.get_conversation_history(limit=30)

@app.get("/api/session/{session_id}")
def get_session(session_id: str):
    session = engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@app.delete("/api/session/{session_id}")
def delete_session(session_id: str):
    if engine.db.delete_conversation(session_id):
        return {"status": "deleted"}
    raise HTTPException(status_code=500, detail="Failed to delete")

@app.get("/api/crypto/search")
def search_crypto(q: str):
    return engine.search_crypto(q)

@app.on_event("shutdown")
def shutdown():
    shutdown_engine()

if __name__ == "__main__":
    print("Hermit AI API server running on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
