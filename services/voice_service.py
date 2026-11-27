
import pyttsx3
import speech_recognition as sr
import time
import os
import tempfile

from gtts import gTTS
from playsound import playsound


class VoiceService:

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def speak(self, message, language="en"):

        try:
            print("Speaking:", message, flush=True)

            # Telugu Text-to-Speech
            if language.lower().startswith("te"):

                tts = gTTS(text=message, lang="te")

                temp_file = tempfile.NamedTemporaryFile(
                    suffix=".mp3",
                    delete=False
                )

                temp_path = temp_file.name
                temp_file.close()

                try:
                    tts.save(temp_path)
                    playsound(temp_path)

                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

            # English Text-to-Speech
            else:

                engine = pyttsx3.init()

                engine.setProperty("volume", 1.0)
                engine.setProperty("rate", 150)

                engine.say(message)
                engine.runAndWait()
                engine.stop()

            time.sleep(0.5)

        except Exception as e:
            print("Speaking Error:", repr(e))

    def listen(self, language="en-IN"):

        try:

            with sr.Microphone() as source:

                print("Listening...")

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

            result = self.recognizer.recognize_google(
                audio,
                language=language
            )

            print("Recognized:", result)

            return result

        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None

        except sr.UnknownValueError:
            print("Speech could not be understood.")
            return None

        except sr.RequestError as e:
            print("Speech recognition service error:", e)
            return None

        except Exception as e:
            print("Voice Error:", repr(e))
            return None
