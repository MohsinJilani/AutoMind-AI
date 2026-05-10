import speech_recognition as sr

class SpeechToText:

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def listen(self):

        with sr.Microphone() as source:

            print("🎤 Listening...")

            audio = self.recognizer.listen(source)

        try:
            text = self.recognizer.recognize_google(audio)
            print("🧠 You said:", text)
            return text

        except Exception as e:
            print("Error:", e)
            return None