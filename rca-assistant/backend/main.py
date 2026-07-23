"""
main.py
FastAPI backend for the RCA Assistant.

Endpoints:
- POST /chat          -> send conversation history, get the next coaching message
- POST /generate-report -> send full conversation, get a structured summary + PDF path
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Literal
import os

from rca_engine import get_next_response, extract_structured_summary
from report_generator import build_pdf_report

app = FastAPI(title="RCA Assistant API")

# Allow the Streamlit frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    conversation: List[Message]
    method: Literal["5 Whys", "Fishbone"]


class ChatResponse(BaseModel):
    reply: str


class ReportRequest(BaseModel):
    conversation: List[Message]


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        history = [m.dict() for m in req.conversation]
        reply = get_next_response(history, req.method)
        return ChatResponse(reply=reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-report")
def generate_report(req: ReportRequest):
    try:
        history = [m.dict() for m in req.conversation]
        summary = extract_structured_summary(history)
        pdf_path = build_pdf_report(summary)
        return {"summary": summary, "pdf_path": pdf_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}
