from ai.recommendation_engine.car_filter_engine import CarFilterEngine
from scraper.pakwheels.url_builder import PakWheelsURLBuilder
from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech
from ai.recommendation_engine.fallback_recommender import FallbackRecommender
from scraper.pakwheels.pakwheels_service import PakWheelsService
from scraper.pakwheels.listing_detail_scraper import ListingDetailScraper
from ai.ranking_engine.recommendation_ranker import RecommendationRanker
from ai.ollama_engine.reasoning_engine import ReasoningEngine
from ai.recommendation_engine.intent_engine import IntentEngine
from utils.whatsapp_helper import WhatsAppHelper


class AutoMindPipeline:

    def __init__(self):

        self.stt = SpeechToText()
        self.tts = TextToSpeech()
        self.url_builder = PakWheelsURLBuilder()
        self.scraper = PakWheelsService()
        self.car_filter_engine = CarFilterEngine()
        self.ranker = RecommendationRanker()
        self.reasoner = ReasoningEngine()
        self.detail_scraper = ListingDetailScraper()
        self.fallback_ai = FallbackRecommender()
        self.intent_engine = IntentEngine()
        self.whatsapp = WhatsAppHelper()

    # -------------------------
    # FILTER ENGINE
    # -------------------------
    def filter_cars(self, cars, intent):

        filtered = []

        for car in cars:

            title = car.get("title", "").lower()

            # BRAND FILTER
            if intent.get("brand"):
                if intent["brand"].lower() not in title:
                    continue

            # BUDGET FILTER
            if intent.get("budget"):
                if car.get("price", 0) > intent["budget"]:
                    continue

            filtered.append(car)

        return filtered

    # -------------------------
    # MAIN PIPELINE
    # -------------------------
    def run(self):

        print("\n🚀 AutoMind AI Started...\n")

        # 1. Voice Input
        query = self.stt.listen()

        if not query:
            self.tts.speak("Sorry, I could not understand.")
            return

        print(f"\n🧠 User Query: {query}")

        # 2. Intent Extraction
        intent = self.intent_engine.extract(query)

        print(f"\n🎯 Extracted Intent: {intent}")

        # 3. SCRAPER
        try:
            url = self.url_builder.build(intent)
            print(f"\n🌐 Generated URL: {url}")

            cars = self.scraper.get_cars(url)

        except Exception as e:
            print("\n❌ Scraper Error:", str(e))
            cars = []

        # 4. FALLBACK DATA
        if not cars:

            print("\n⚠️ Using backup dataset...")

            cars = [
                {
                    "title": "Toyota Corolla Altis 2021",
                    "price": 2800000,
                    "mileage": 40000,
                    "year": 2021,
                    "city": "Islamabad",
                    "url": "https://www.pakwheels.com"
                },
                {
                    "title": "Honda Civic 2020",
                    "price": 3000000,
                    "mileage": 50000,
                    "year": 2020,
                    "city": "Lahore",
                    "url": "https://www.pakwheels.com"
                },
                {
                    "title": "Suzuki Alto VXR 2022",
                    "price": 1800000,
                    "mileage": 25000,
                    "year": 2022,
                    "city": "Karachi",
                    "url": "https://www.pakwheels.com"
                }
            ]

        # 5. FILTER
        filtered_cars = self.filter_cars(cars, intent)

        smart_filtered = self.car_filter_engine.filter(
            filtered_cars,
            intent
        )

        if len(smart_filtered) > 0:
            filtered_cars = smart_filtered

        else:

            print("\n⚠️ No smart category matches found")

            fallback = self.fallback_ai.recommend(intent)

            print("\n🧠 AI MARKET SUGGESTIONS:\n")

            for idx, car in enumerate(fallback, start=1):
                print(f"""
{idx}. {car['title']}
Price: {car['price']} PKR
Reason: {car['reason']}
""")

            self.tts.speak(
                "No perfect car found. Showing best alternatives."
            )

            return

        # 6. VALIDATION
        if not filtered_cars:

            self.tts.speak("Sorry, no matching cars found.")
            return

        # 7. RANKING
        ranked = self.ranker.rank_cars(filtered_cars)

        print("\n📊 Ranking Completed")

        # 8. TOP CARS
        top_cars = ranked[:3]

        print("\n🏆 Top Recommendations:\n")

        # -------------------------
        # DETAIL + WHATSAPP ENRICHMENT
        # -------------------------
        for car in top_cars:

            if car.get("url"):

                details = self.detail_scraper.fetch_details(car.get("url"))
                car.update(details)

            # -------------------------
            # WHATSAPP MESSAGE GENERATION
            # -------------------------
            message = f"""
Hello, I am interested in your {car.get('title', 'car')}.

Is it still available?

Price: {car.get('price')} PKR
"""

            whatsapp_link = self.whatsapp.create_link(
                car.get("phone"),
                message
            )

            car["whatsapp"] = whatsapp_link

        # -------------------------
        # PRINT RESULTS
        # -------------------------
        for idx, car in enumerate(top_cars, start=1):

            print(f"""
{idx}. {car.get('title')}
Price: {car.get('price')} PKR
City: {car.get('city', 'N/A')}
Score: {car.get('score', 'N/A')}
Link: {car.get('url', 'N/A')}
Seller: {car.get('seller', 'Unknown')}
Phone: {car.get('phone', 'Hidden')}
WhatsApp: {car.get('whatsapp', 'N/A')}
""")

        # 9. AI REASONING
        ai_response = self.reasoner.analyze_cars(top_cars)

        print("\n🤖 AI RESPONSE:\n")
        print(ai_response)

        # 10. VOICE OUTPUT
        self.tts.speak(ai_response)