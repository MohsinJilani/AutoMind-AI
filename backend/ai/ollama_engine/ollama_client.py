import ollama
from utils.config import settings

class OllamaClient:

    def generate(self, prompt):

        response = ollama.chat(

            model=settings.OLLAMA_MODEL,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]