from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.chat_service import ChatResponse, ChatService
from utils.logger import logger


class AskRequest(BaseModel):
    query: str | None = None
    message: str | None = None
    customer_id: str | None = None
    channel: str = "web"


class EscalateRequest(BaseModel):
    query: str | None = None
    message: str | None = None
    reason: str | None = None
    customer_id: str | None = None
    channel: str = "web"


def create_app(database_path: str | None = None) -> FastAPI:
    app = FastAPI(title="AutoMind AI", version="3.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    service = ChatService(database_path=database_path)
    app.state.chat_service = service

    def _resolve_query(request: AskRequest | EscalateRequest) -> str:
        return (request.query or request.message or "").strip()

    def _serialize_response(result: ChatResponse, log_id: int | None = None) -> dict[str, Any]:
        payload = result.to_dict()
        payload["response"] = payload["ai_response"]
        if log_id is not None:
            payload["log_id"] = log_id
        return payload

    @app.get("/")
    def home() -> dict[str, Any]:
        return {
            "status": "running",
            "service": "AutoMind AI",
            "endpoints": ["/ask", "/chat", "/escalate", "/log"],
        }

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "healthy"}

    @app.post("/ask")
    def ask(request: AskRequest) -> dict[str, Any]:
        query = _resolve_query(request)
        result = service.answer(query, customer_id=request.customer_id, channel=request.channel)
        log_id = service.log(result, customer_id=request.customer_id, channel=request.channel)
        logger.info("Handled query type=%s confidence=%.3f", result.type, result.confidence or 0.0)
        return _serialize_response(result, log_id=log_id)

    @app.post("/chat")
    def chat(request: AskRequest) -> dict[str, Any]:
        return ask(request)

    @app.post("/escalate")
    def escalate(request: EscalateRequest) -> dict[str, Any]:
        query = _resolve_query(request)
        ticket = service.escalate(query, reason=request.reason, customer_id=request.customer_id, channel=request.channel)
        result = service.answer(query, customer_id=request.customer_id, channel=request.channel)
        result.ai_response = {
            "answer": ticket["instructions"],
            "ticket_id": ticket["ticket_id"],
            "reason": ticket["reason"],
            "intent": ticket["intent"],
            "domain": ticket["domain"],
            "confidence": ticket["confidence"],
            "escalated": True,
        }
        result.type = "fallback"
        result.escalated = True
        result.domain = ticket["domain"]
        result.confidence = ticket["confidence"]
        log_id = service.log(result, customer_id=request.customer_id, channel=request.channel)
        payload = _serialize_response(result, log_id=log_id)
        payload.update(ticket)
        return payload

    @app.post("/log")
    def log(payload: dict[str, Any]) -> dict[str, Any]:
        result = ChatResponse(
            status=payload.get("status", "logged"),
            query=payload.get("query", payload.get("message", "")),
            ai_response=payload.get("ai_response", {}),
            cars=payload.get("cars", []),
            type=payload.get("type", payload.get("response_type", "fallback")),
            intent=payload.get("intent"),
            domain=payload.get("domain"),
            confidence=payload.get("confidence"),
            escalated=bool(payload.get("escalated", False)),
        )
        log_id = service.log_store.log_interaction(
            payload | {"query": result.query, "ai_response": result.ai_response, "cars": result.cars, "type": result.type}
        )
        return {"status": result.status, "log_id": log_id}

    @app.get("/log")
    def get_logs(limit: int = 50) -> dict[str, Any]:
        return {"items": service.list_logs(limit=limit)}

    return app


app = create_app()
