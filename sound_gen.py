from gtts import gTTS
import os

def speak(text):
    tts = gTTS(text=text, lang='en')
    tts.save("no.mp3")
    # os.system("mpg123 output.mp3")  # Linux/Raspberry Pi

if __name__ == "__main__":
    speak("no.")