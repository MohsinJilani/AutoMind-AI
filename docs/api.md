# AutoMind AI API

Base URL: `http://localhost:8000`

## `POST /ask`

Main chatbot endpoint. Accepts `message` or `query`.

Example request:

```json
{
  "message": "Need a Honda under 30 lakh"
}
```

Example response:

```json
{
  "status": "success",
  "query": "Need a Honda under 30 lakh",
  "ai_response": {
    "answer": "...",
    "intent": {"budget": 3000000, "brand": "Honda", "type": "family"},
    "confidence": 0.91,
    "domain": "car",
    "escalated": false,
    "reasoning": "ranked_recommendations"
  },
  "cars": [],
  "type": "recommendation"
}
```

## `POST /chat`

Alias for `/ask`.

## `POST /escalate`

Creates a human support ticket and logs the escalation.

## `POST /log`

Stores a custom interaction payload in SQLite.

## `GET /log`

Returns the most recent stored interactions.
