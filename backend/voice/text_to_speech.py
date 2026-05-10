from gtts import gTTS
import pygame
import time
import os

class TextToSpeech:

    def __init__(self):
        pygame.mixer.init()

    def speak(self, text):

        filename = "response.mp3"

        # generate audio
        tts = gTTS(text=text, lang='en')
        tts.save(filename)

        # load + play
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        # wait until finished
        while pygame.mixer.music.get_busy():
            time.sleep(0.2)

        # small delay BEFORE delete (IMPORTANT FIX)
        time.sleep(0.5)

        pygame.mixer.music.unload()

        # safe delete
        try:
            os.remove(filename)
        except:
            pass