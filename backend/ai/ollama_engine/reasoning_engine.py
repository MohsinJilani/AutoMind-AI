from ai.ollama_engine.ollama_client import OllamaClient
from ai.ollama_engine.prompt_builder import PromptBuilder

class ReasoningEngine:

    def __init__(self):

        self.client = OllamaClient()

        self.builder = PromptBuilder()

    def analyze_cars(self, cars):

        prompt = self.builder.build_prompt(cars)

        result = self.client.generate(prompt)

        return result