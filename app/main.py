import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .brain import reply as brain_reply
from .db import init_db, save, history, stats
from .llm import llm_reply

app = FastAPI(title="Bangla AI Voice Agent", version="1.0.0",
              description="Bangla+English voice support assistant. Browser Web Speech STT/TTS; FastAPI chat brain. Demo/sample data.")
init_db()
STATIC = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.isdir(STATIC):
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    session_id: str = Field(default="demo-session", max_length=100)
    language: str | None = Field(default=None, pattern="^(bn|en)$")

@app.get("/")
def root():
    index = os.path.join(STATIC, "index.html")
    if os.path.exists(index):
        return FileResponse(index)
    return {"service": "Bangla AI Voice Agent", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "bangla-ai-voice-agent", "demo": True}

@app.post("/api/v1/chat")
def chat(body: ChatIn):
    result = brain_reply(body.message, body.language)
    llm_text = llm_reply(body.message, result["language"])
    if llm_text:
        result["reply"] = llm_text
        result["source"] = "llm"
    else:
        result["source"] = "rules"
    save(body.session_id, "user", body.message, result["language"], result["intent"])
    save(body.session_id, "assistant", result["reply"], result["language"], result["intent"])
    return result

@app.get("/api/v1/history/{session_id}")
def get_history(session_id: str):
    return {"session_id": session_id, "messages": history(session_id)}

@app.get("/api/v1/stats")
def get_stats():
    return stats()
