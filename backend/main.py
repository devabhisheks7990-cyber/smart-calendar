"""
FastAPI backend for the Intelligent Calendar Assistant.
"""

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from agent import CalendarAgent
from tools import calendar_service
import os

load_dotenv()

app = FastAPI(title="Calendar Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv('FRONTEND_URL', 'http://localhost:5173')],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = CalendarAgent()


class ChatRequest(BaseModel):
    message: str
    history: list = []


class ChatResponse(BaseModel):
    response: str
    steps: list = []
    events: list = []


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = agent.run(request.message, request.history)
    return ChatResponse(
        response=result["response"],
        steps=result["steps"],
        events=result["events"]
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/events")
def get_events(days: int = Query(default=7)):
    events = calendar_service.list_events(days)
    return events
