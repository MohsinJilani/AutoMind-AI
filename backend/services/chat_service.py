from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any
import re

from ai.ollama_engine.reasoning_engine import ReasoningEngine
from ai.ranking_engine.recommendation_ranker import RecommendationRanker
from ai.recommendation_engine.car_filter_engine import CarFilterEngine
from ai.recommendation_engine.fallback_recommender import FallbackRecommender
from ai.recommendation_engine.intent_engine import IntentEngine
from database.db import InteractionLogStore
from scraper.pakwheels.url_builder import PakWheelsURLBuilder
from support.service import SupportBot
from utils.config import settings
from utils.whatsapp_helper import WhatsAppHelper

try:
    from scraper.pakwheels.pakwheels_service import PakWheelsService
except Exception:
    PakWheelsService = None


def _build_listing_url(title: str, brand: str, year: int, city: str, price: int = None, listing_id: str = None) -> str:
    """Build PakWheels search URL with filters for exact car match."""
    # Extract model name
    model_name = title.replace(brand, "").strip()
    model_slug = re.sub(r'[^a-z0-9]+', '-', model_name.lower()).strip('-')
    city_slug = re.sub(r'[^a-z0-9]+', '-', city.lower()).strip('-')
    
    # Build base search URL with model and city
    if not model_slug or not city_slug:
        return f"https://www.pakwheels.com/used-cars/{brand.lower()}/search"
    
    # Create title slug for direct listing search
    title_slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    
    # Use unique ID or year as identifier
    uid = listing_id or str(year)
    
    # Format: {title}-for-sale-in-{city}-{year/id}
    return f"https://www.pakwheels.com/used-cars/{title_slug}-for-sale-in-{city_slug}-{uid}"


CAR_BACKUP_DATA: list[dict[str, Any]] = [
    {
        "title": "Honda Civic 2020",
        "price": 3000000,
        "mileage": 50000,
        "year": 2020,
        "city": "Lahore",
        "url": _build_listing_url("Honda Civic 2020", "Honda", 2020, "Lahore", 3000000, "11234567"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 2223344",
    },
    {
        "title": "Honda City Aspire 2021",
        "price": 2650000,
        "mileage": 38000,
        "year": 2021,
        "city": "Islamabad",
        "url": _build_listing_url("Honda City Aspire 2021", "Honda", 2021, "Islamabad", 2650000, "11234568"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 2227788",
    },
    {
        "title": "Honda BR-V 2022",
        "price": 4200000,
        "mileage": 24000,
        "year": 2022,
        "city": "Karachi",
        "url": _build_listing_url("Honda BR-V 2022", "Honda", 2022, "Karachi", 4200000, "11234569"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 2229900",
    },
    {
        "title": "Toyota Corolla Altis 2021",
        "price": 2800000,
        "mileage": 40000,
        "year": 2021,
        "city": "Islamabad",
        "url": _build_listing_url("Toyota Corolla Altis 2021", "Toyota", 2021, "Islamabad", 2800000, "11470465"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 1112233",
    },
    {
        "title": "Toyota Yaris 2022",
        "price": 3100000,
        "mileage": 21000,
        "year": 2022,
        "city": "Lahore",
        "url": _build_listing_url("Toyota Yaris 2022", "Toyota", 2022, "Lahore", 3100000, "11470466"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 1115566",
    },
    {
        "title": "Toyota Vitz 2020",
        "price": 2500000,
        "mileage": 45000,
        "year": 2020,
        "city": "Multan",
        "url": _build_listing_url("Toyota Vitz 2020", "Toyota", 2020, "Multan", 2500000, "11470467"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 1118899",
    },
    {
        "title": "Suzuki Alto VXR 2022",
        "price": 1800000,
        "mileage": 25000,
        "year": 2022,
        "city": "Karachi",
        "url": _build_listing_url("Suzuki Alto VXR 2022", "Suzuki", 2022, "Karachi", 1800000, "11567890"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 3334455",
    },
    {
        "title": "Suzuki Wagon R 2021",
        "price": 2200000,
        "mileage": 32000,
        "year": 2021,
        "city": "Faisalabad",
        "url": _build_listing_url("Suzuki Wagon R 2021", "Suzuki", 2021, "Faisalabad", 2200000, "11567891"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 3337788",
    },
    {
        "title": "Suzuki Swift 2023",
        "price": 2900000,
        "mileage": 12000,
        "year": 2023,
        "city": "Islamabad",
        "url": _build_listing_url("Suzuki Swift 2023", "Suzuki", 2023, "Islamabad", 2900000, "11567892"),
        "seller": "PakWheels Verified Dealer",
        "phone": "+92 300 3339900",
    },
]

BRAND_CATALOG = {
    "honda": [car for car in CAR_BACKUP_DATA if car["title"].lower().startswith("honda")],
    "toyota": [car for car in CAR_BACKUP_DATA if car["title"].lower().startswith("toyota")],
    "suzuki": [car for car in CAR_BACKUP_DATA if car["title"].lower().startswith("suzuki")],
}

CAR_KEYWORDS = {
    "car",
    "cars",
    "vehicle",
    "buy",
    "purchase",
    "recommend",
    "recommendation",
    "budget",
    "price",
    "lakh",
    "sedan",
    "suv",
    "family",
    "sport",
    "honda",
    "toyota",
    "suzuki",
    "kia",
    "hyundai",
    "corolla",
    "civic",
    "city",
    "alto",
    "swift",
    "wagonr",
    "vezel",
}

SUPPORT_KEYWORDS = {
    "order",
    "refund",
    "delivery",
    "shipping",
    "payment",
    "checkout",
    "invoice",
    "account",
    "login",
    "card",
    "claim",
    "appointment",
    "prescription",
    "bank",
    "escalate",
}


@dataclass
class ChatResponse:
    status: str
    query: str
    ai_response: dict[str, Any]
    cars: list[dict[str, Any]] = field(default_factory=list)
    type: str = "fallback"
    intent: dict[str, Any] | None = None
    domain: str | None = None
    confidence: float | None = None
    escalated: bool = False

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        return payload


class ChatService:
    def __init__(self, database_path: str | None = None):
        self.intent_engine = IntentEngine()
        self.car_filter_engine = CarFilterEngine()
        self.ranker = RecommendationRanker()
        self.reasoner = ReasoningEngine()
        self.fallback_recommender = FallbackRecommender()
        self.support_bot = SupportBot(confidence_threshold=settings.SUPPORT_CONFIDENCE_THRESHOLD)
        self.url_builder = PakWheelsURLBuilder()
        self.scraper = PakWheelsService() if PakWheelsService else None
        try:
            from scraper.pakwheels.listing_detail_scraper import ListingDetailScraper

            self.detail_scraper = ListingDetailScraper()
        except Exception:
            self.detail_scraper = None
        self.whatsapp = WhatsAppHelper()
        self.log_store = InteractionLogStore(database_path or settings.CHAT_DB_PATH)

    def _is_car_query(self, query: str) -> bool:
        lowered = query.lower()
        if any(keyword in lowered for keyword in CAR_KEYWORDS):
            return True

        extracted = self.intent_engine.extract(query)
        return bool(extracted.get("brand") or extracted.get("budget"))

    def _is_support_query(self, query: str) -> bool:
        lowered = query.lower()
        return any(keyword in lowered for keyword in SUPPORT_KEYWORDS)

    def _backup_cars(self) -> list[dict[str, Any]]:
        return [car.copy() for car in CAR_BACKUP_DATA]

    def _brand_catalog(self, brand: str | None) -> list[dict[str, Any]]:
        if not brand:
            return []

        return [car.copy() for car in BRAND_CATALOG.get(brand.lower(), [])]

    def _dedupe_by_title(self, cars: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[str] = set()
        unique: list[dict[str, Any]] = []

        for car in cars:
            title = car.get("title", "")
            if title in seen:
                continue
            seen.add(title)
            unique.append(car)

        return unique

    def _normalize_car(self, car: dict[str, Any], intent: dict[str, Any], enforce_brand: bool = False) -> dict[str, Any] | None:
        brand = intent.get("brand")
        title = car.get("title", "")
        if enforce_brand and brand and brand.lower() not in title.lower():
            return None

        normalized = car.copy()
        normalized.setdefault("city", "N/A")
        normalized.setdefault("mileage", None)
        normalized.setdefault("year", None)
        normalized.setdefault("seller", "PakWheels Listing")
        normalized.setdefault("phone", "Hidden")
        normalized.setdefault("url", "https://www.pakwheels.com")
        return normalized

    def _filter_cars(self, cars: list[dict[str, Any]], intent: dict[str, Any]) -> list[dict[str, Any]]:
        filtered: list[dict[str, Any]] = []

        for car in cars:
            title = car.get("title", "").lower()

            brand = intent.get("brand")
            if brand and brand.lower() not in title:
                continue

            budget = intent.get("budget")
            if budget and car.get("price", 0) > budget:
                continue

            filtered.append(car)

        return filtered

    def _fetch_cars(self, intent: dict[str, Any]) -> list[dict[str, Any]]:
        cars: list[dict[str, Any]] = []

        if settings.ENABLE_LIVE_SCRAPING and self.scraper:
            try:
                url = self.url_builder.build(intent)
                cars = self.scraper.get_cars(url) or []
            except Exception:
                cars = []

        if not cars:
            cars = self._backup_cars()

        return cars

    def _enrich_car(self, car: dict[str, Any]) -> dict[str, Any]:
        enriched = car.copy()

        if self.detail_scraper and enriched.get("url"):
            try:
                enriched.update(self.detail_scraper.fetch_details(enriched["url"]))
            except Exception:
                pass

        message = (
            f"Hello, I am interested in your {enriched.get('title', 'car')}.\n\n"
            f"Is it still available?\n\nPrice: {enriched.get('price')} PKR"
        )

        enriched["whatsapp"] = self.whatsapp.create_link(enriched.get("phone"), message)
        return enriched

    def _reason_about_cars(self, cars: list[dict[str, Any]]) -> str:
        try:
            return self.reasoner.analyze_cars(cars)
        except Exception:
            return "Here are the strongest matches based on budget, brand, and available listing quality."

    def answer(self, query: str, customer_id: str | None = None, channel: str = "web") -> ChatResponse:
        if self._is_car_query(query):
            intent = self.intent_engine.extract(query)
            brand = intent.get("brand")
            
            # If brand is specified, ONLY return cars from that brand
            if brand:
                # Get all cars of the specified brand
                brand_cars = self._brand_catalog(brand)
                
                if not brand_cars:
                    # Brand not found in system
                    ai_response = {
                        "answer": f"Sorry, we don't have {brand} cars in our system right now. Try asking for Honda, Toyota, or Suzuki.",
                        "intent": intent,
                        "confidence": 0.0,
                        "domain": "car",
                        "escalated": False,
                        "reasoning": "no_brand_match",
                    }
                    return ChatResponse(
                        status="success",
                        query=query,
                        ai_response=ai_response,
                        cars=[],
                        type="fallback",
                        intent=intent,
                        domain="car",
                        confidence=0.0,
                        escalated=False,
                    )
                
                # Filter by budget if specified
                if intent.get("budget"):
                    brand_cars = [car for car in brand_cars if car.get("price", float('inf')) <= intent.get("budget")]
                
                if not brand_cars:
                    ai_response = {
                        "answer": f"We have {brand} cars available, but none match your budget. Please try a higher budget or ask for a different brand.",
                        "intent": intent,
                        "confidence": 0.0,
                        "domain": "car",
                        "escalated": False,
                        "reasoning": "budget_mismatch",
                    }
                    return ChatResponse(
                        status="success",
                        query=query,
                        ai_response=ai_response,
                        cars=[],
                        type="fallback",
                        intent=intent,
                        domain="car",
                        confidence=0.0,
                        escalated=False,
                    )
                
                # Rank and get top cars
                ranked = self.ranker.rank_cars(brand_cars)
                top_cars = self._dedupe_by_title(ranked[: settings.MAX_TOP_CARS])
                
                # Enrich cars
                top_cars = [self._enrich_car(car) for car in top_cars]
                
                explanation = self._reason_about_cars(top_cars) if top_cars else "No suitable cars found."
                
                ai_response = {
                    "answer": explanation,
                    "intent": intent,
                    "confidence": top_cars[0].get("score", 0.0) if top_cars else 0.0,
                    "domain": "car",
                    "escalated": False,
                    "reasoning": "brand_specific_recommendation",
                }
                return ChatResponse(
                    status="success",
                    query=query,
                    ai_response=ai_response,
                    cars=top_cars,
                    type="recommendation" if top_cars else "fallback",
                    intent=intent,
                    domain="car",
                    confidence=ai_response["confidence"],
                    escalated=False,
                )
            else:
                # No brand specified - return general recommendations
                cars = self._fetch_cars(intent)
                filtered_cars = self._filter_cars(cars, intent)
                smart_filtered = self.car_filter_engine.filter(filtered_cars, intent)
                
                if smart_filtered:
                    filtered_cars = smart_filtered
                
                if filtered_cars:
                    ranked = self.ranker.rank_cars(filtered_cars)
                    top_cars = ranked[: settings.MAX_TOP_CARS]
                else:
                    # Fallback to general recommendations
                    fallback = self.fallback_recommender.recommend(intent)
                    if not fallback:
                        fallback = self._backup_cars()
                    top_cars = fallback[: settings.MAX_TOP_CARS]
                
                top_cars = self._dedupe_by_title(top_cars)
                top_cars = [self._enrich_car(car) for car in top_cars[: settings.MAX_TOP_CARS]]
                
                explanation = self._reason_about_cars(top_cars) if top_cars else "No suitable cars found."
                
                ai_response = {
                    "answer": explanation,
                    "intent": intent,
                    "confidence": top_cars[0].get("score", 0.0) if top_cars else 0.0,
                    "domain": "car",
                    "escalated": False,
                    "reasoning": "general_recommendation",
                }
                return ChatResponse(
                    status="success",
                    query=query,
                    ai_response=ai_response,
                    cars=top_cars,
                    type="recommendation" if top_cars else "fallback",
                    intent=intent,
                    domain="car",
                    confidence=ai_response["confidence"],
                    escalated=False,
                )

        support = self.support_bot.respond(query)
        response_type = "faq" if not support.escalated else "fallback"
        ai_response = {
            "answer": support.answer,
            "intent": support.intent,
            "confidence": support.confidence,
            "domain": support.domain,
            "escalated": support.escalated,
            "reasoning": "support_faq",
        }

        if support.escalated:
            ai_response["answer"] = (
                "I could not resolve this automatically, so I am escalating it to a human support agent."
            )

        return ChatResponse(
            status="success",
            query=query,
            ai_response=ai_response,
            cars=[],
            type=response_type,
            intent={"intent": support.intent, "domain": support.domain},
            domain=support.domain,
            confidence=support.confidence,
            escalated=support.escalated,
        )

    def escalate(self, query: str, reason: str | None = None, customer_id: str | None = None, channel: str = "web") -> dict[str, Any]:
        ticket = self.support_bot.escalate(query, reason)
        ticket.update({"customer_id": customer_id, "channel": channel})
        return ticket

    def log(self, response: ChatResponse, customer_id: str | None = None, channel: str = "web") -> int:
        return self.log_store.log_interaction(
            {
                "query": response.query,
                "ai_response": response.ai_response,
                "cars": response.cars,
                "type": response.type,
                "status": response.status,
                "intent": response.intent["intent"] if isinstance(response.intent, dict) and response.intent.get("intent") else None,
                "domain": response.domain,
                "confidence": response.confidence,
                "escalated": response.escalated,
                "customer_id": customer_id,
                "channel": channel,
            }
        )

    def list_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        return self.log_store.list_logs(limit=limit)
