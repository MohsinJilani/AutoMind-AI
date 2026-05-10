from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech

from ai.ranking_engine.recommendation_ranker import RecommendationRanker
from ai.ollama_engine.reasoning_engine import ReasoningEngine

class AutoMindVoiceAI:

    def __init__(self):

        self.stt = SpeechToText()
        self.tts = TextToSpeech()

        self.ranker = RecommendationRanker()
        self.reasoner = ReasoningEngine()

    def run(self):

        query = self.stt.listen()

        if not query:
            self.tts.speak("Sorry, I could not understand you.")
            return

        # TEMP DEMO DATA (we will replace with scraper next step)
        cars = [
            {"title":"Toyota Corolla","price":2800000,"mileage":40000,"year":2021},
            {"title":"Honda Civic","price":3200000,"mileage":60000,"year":2020},
            {"title":"Suzuki Alto","price":1800000,"mileage":30000,"year":2022}
        ]

        ranked = self.ranker.rank_cars(cars)

        ai_response = self.reasoner.analyze_cars(ranked)

        print("AI:", ai_response)

        self.tts.speak(ai_response)