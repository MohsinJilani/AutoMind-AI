from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from api.app import create_app
from support.service import SupportBot


def make_client(tmp_path):
    app = create_app(database_path=tmp_path / "support_logs.sqlite3")
    return TestClient(app)


def test_known_faq_returns_answer_and_logs(tmp_path):
    client = make_client(tmp_path)

    response = client.post("/ask", json={"message": "Where is my order?", "customer_id": "cust-1"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["response"]["intent"] == "order_status"
    assert payload["response"]["escalated"] is False
    assert "order" in payload["response"]["answer"].lower()

    logs = client.get("/log")
    assert logs.status_code == 200
    assert len(logs.json()["items"]) == 1


def test_low_confidence_query_triggers_escalation(tmp_path):
    client = make_client(tmp_path)

    response = client.post("/ask", json={"message": "qwerty zxcv unknown support signal"})

    assert response.status_code == 200
    payload = response.json()["response"]
    assert payload["escalated"] is True
    assert payload["confidence"] < 0.55


def test_escalate_endpoint_creates_ticket(tmp_path):
    client = make_client(tmp_path)

    response = client.post(
        "/escalate",
        json={"message": "I need a human agent", "reason": "unresolved after FAQ"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "escalated"
    assert payload["ticket_id"].startswith("TKT-")
    assert payload["reason"] == "unresolved after FAQ"


def test_case_independent_queries_cover_other_service_domains():
    bot = SupportBot()

    healthcare_response = bot.respond("Can I reschedule my appointment?")
    banking_response = bot.respond("My debit card is lost, please block it")

    assert healthcare_response.intent == "appointment_reschedule"
    assert banking_response.intent == "card_block"


def test_concurrent_requests_are_logged(tmp_path):
    client = make_client(tmp_path)

    questions = [
        "Where is my order?",
        "What is your refund policy?",
        "I need a prescription refill",
        "My debit card is lost",
        "Can I reschedule my appointment?",
    ]

    def ask(question: str) -> int:
        result = client.post("/ask", json={"message": question})
        assert result.status_code == 200
        return result.json()["log_id"]

    with ThreadPoolExecutor(max_workers=5) as executor:
        log_ids = list(executor.map(ask, questions))

    assert len(set(log_ids)) == len(questions)
    logs = client.get("/log").json()["items"]
    assert len(logs) == len(questions)
