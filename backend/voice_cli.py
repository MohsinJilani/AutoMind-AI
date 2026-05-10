from __future__ import annotations

from services.chat_service import ChatService


class AutoMindVoiceCLI:
    def __init__(self):
        self.service = ChatService()
        self.stt = None
        self.tts = None

        try:
            from voice.speech_to_text import SpeechToText

            self.stt = SpeechToText()
        except Exception:
            self.stt = None

        try:
            from voice.text_to_speech import TextToSpeech

            self.tts = TextToSpeech()
        except Exception:
            self.tts = None

    def _listen(self) -> str:
        if self.stt:
            try:
                return self.stt.listen() or ""
            except Exception:
                return ""

        return input("Ask AutoMind AI: ").strip()

    def _speak(self, text: str) -> None:
        if self.tts:
            try:
                self.tts.speak(text)
                return
            except Exception:
                pass

        print(f"AI: {text}")

    def run(self) -> None:
        print("AutoMind AI voice/CLI mode ready. Press Ctrl+C to exit.")

        while True:
            query = self._listen()
            if not query:
                print("No query captured.")
                continue

            result = self.service.answer(query)
            response = result.ai_response.get("answer", "No response available.")

            print(f"\nQuery: {query}")
            print(f"Type: {result.type}")
            print(f"Answer: {response}")

            if result.cars:
                print("Cars:")
                for car in result.cars:
                    print(f"- {car.get('title')} | PKR {car.get('price')} | Score {car.get('score', 'N/A')}")

            self._speak(response)


if __name__ == "__main__":
    AutoMindVoiceCLI().run()
