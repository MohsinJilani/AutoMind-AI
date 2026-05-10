from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from ai.ranking_engine.recommendation_ranker import RecommendationRanker
from ai.recommendation_engine.fallback_recommender import FallbackRecommender
from ai.recommendation_engine.intent_engine import IntentEngine
from api.app import create_app
from services.chat_service import ChatService


def make_client(tmp_path):
    app = create_app(database_path=str(tmp_path / "chat_logs.sqlite3"))
    return TestClient(app)


def backup_cars():
    return [
        {
            "title": "Toyota Corolla Altis 2021",
            "price": 2800000,
            "mileage": 40000,
            "year": 2021,
            "city": "Islamabad",
            "url": "https://www.pakwheels.com",
        },
        {
            "title": "Honda Civic 2020",
            "price": 3000000,
            "mileage": 50000,
            "year": 2020,
            "city": "Lahore",
            "url": "https://www.pakwheels.com",
        },
        {
            "title": "Suzuki Alto VXR 2022",
            "price": 1800000,
            "mileage": 25000,
            "year": 2022,
            "city": "Karachi",
            "url": "https://www.pakwheels.com",
        },
    ]


def test_intent_classification_extracts_budget_and_brand():
    intent = IntentEngine().extract("Need a Honda under 30 lakh for family use")

    assert intent["brand"] == "Honda"
    assert intent["budget"] == 3000000
    assert intent["type"] == "family"


def test_ranker_orders_cars_by_score():
    cars = backup_cars()
    ranked = RecommendationRanker().rank_cars(cars)

    assert len(ranked) == 3
    assert ranked[0]["score"] >= ranked[1]["score"] >= ranked[2]["score"]


def test_fallback_recommender_returns_family_defaults():
    cars = FallbackRecommender().recommend({"type": "family", "budget": 3000000})

    assert cars
    assert cars[0]["title"] == "Toyota Corolla Altis"


def test_api_response_validation_for_ask(tmp_path, monkeypatch):
    monkeypatch.setattr(ChatService, "_fetch_cars", lambda self, intent: backup_cars())
    monkeypatch.setattr(ChatService, "_reason_about_cars", lambda self, cars: "Ranked car recommendations are ready.")

    client = make_client(tmp_path)
    response = client.post("/ask", json={"message": "Need a Honda under 30 lakh"})

    assert response.status_code == 200
    payload = response.json()
    assert set(["status", "query", "ai_response", "cars", "type"]).issubset(payload)
    assert payload["type"] == "recommendation"
    assert payload["ai_response"]["answer"]
    assert len(payload["cars"]) >= 3
    assert all("honda" in car["title"].lower() for car in payload["cars"])


def test_chat_alias_matches_ask(tmp_path, monkeypatch):
    monkeypatch.setattr(ChatService, "_fetch_cars", lambda self, intent: backup_cars())
    monkeypatch.setattr(ChatService, "_reason_about_cars", lambda self, cars: "Ranked car recommendations are ready.")

    client = make_client(tmp_path)
    ask_response = client.post("/ask", json={"message": "Need a Honda under 30 lakh"})
    chat_response = client.post("/chat", json={"message": "Need a Honda under 30 lakh"})

    assert ask_response.status_code == 200
    assert chat_response.status_code == 200
    assert ask_response.json()["type"] == chat_response.json()["type"]
    assert ask_response.json()["query"] == chat_response.json()["query"]


def test_escalate_endpoint_creates_ticket(tmp_path):
    client = make_client(tmp_path)
    response = client.post("/escalate", json={"message": "I need a human agent", "reason": "manual review"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "escalated"
    assert payload["ticket_id"].startswith("TKT-")
    assert payload["escalated"] is True


def test_database_logging_integrity(tmp_path, monkeypatch):
    monkeypatch.setattr(ChatService, "_fetch_cars", lambda self, intent: backup_cars())
    monkeypatch.setattr(ChatService, "_reason_about_cars", lambda self, cars: "Ranked car recommendations are ready.")

    client = make_client(tmp_path)
    client.post("/ask", json={"message": "Need a Honda under 30 lakh", "customer_id": "user-1"})

    logs = client.get("/log").json()["items"]
    assert len(logs) == 1
    entry = logs[0]
    assert entry["query"] == "Need a Honda under 30 lakh"
    assert entry["ai_response"]["answer"]
    assert entry["cars"]
    assert entry["customer_id"] == "user-1"


def test_case_independence_validation(tmp_path):
    client = make_client(tmp_path)

    car_response = client.post("/ask", json={"message": "Need a Honda under 30 lakh"}).json()
    faq_response = client.post("/ask", json={"message": "What is your refund policy?"}).json()
    vague_response = client.post("/ask", json={"message": "Help me with something unclear"}).json()

    assert car_response["type"] in {"recommendation", "fallback"}
    assert faq_response["ai_response"]["domain"] in {"ecommerce", "healthcare", "banking"}
    assert vague_response["type"] in {"faq", "fallback"}


def test_concurrent_requests_under_target(tmp_path, monkeypatch):
    monkeypatch.setattr(ChatService, "_fetch_cars", lambda self, intent: backup_cars())
    monkeypatch.setattr(ChatService, "_reason_about_cars", lambda self, cars: "Ranked car recommendations are ready.")

    client = make_client(tmp_path)
    questions = ["Need a Honda under 30 lakh" for _ in range(100)]

    start = time.perf_counter()

    def ask(question: str):
        response = client.post("/ask", json={"message": question})
        assert response.status_code == 200
        return response.json()

    with ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(ask, questions))

    elapsed = time.perf_counter() - start

    assert len(results) == 100
    assert elapsed < 2.0
