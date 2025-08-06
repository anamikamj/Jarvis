import speech_recognition as sr
import logging
import pyttsx3
import webbrowser
import os
import pyaudio
import numpy as np

def init_logging():
    logging.basicConfig(level=logging.ERROR)

def take_command(user_input):
    # Initialize the recognizer
    try:
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            r.adjust_for_ambient_noise(source, duration=1)
            r.pause_threshold = 1
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("Processing")
            query = r.recognize_google(audio, language='en-in')
            print(f"User said: {query}")
            return query.lower().strip()
    except sr.WaitTimeoutError:
        print("Sorry i didnt get it")
        return "Timeout"
    except sr.UnknownValueError:
        print("I didnt catch it!!")
        return "Unknown"
    except sr.RequestError as e:
        print(f"Could request service{e}")
        return "error"
    except Exception as e:
        print(f"An unexpected error{e}")
        return "error"

def initial_tts():
    # giving voice paramters
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    # print("Hi")
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1)
    return engine

def say(text, engine):
    # convert text to speech
    print(f"Speaking : {text}")
    engine.say(text)
    engine.runAndWait()

def detect_clap(threshold=50, duration=3):
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100
    try:
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT, channels=CHANNELS,
                       rate=RATE, input=True, frames_per_buffer=CHUNK)
        print("Clap Now")
        clap_detected = False
        for i in range(0, int(RATE / CHUNK * duration)):
            data = np.frombuffer(stream.read(CHUNK), dtype=np.int16)
            peak = np.abs(data).max()
            if peak > threshold:
                clap_detected = True
                print("Clap Detected")
                break
        stream.stop_stream()
        stream.close()
        p.terminate()
        if not clap_detected:
            print("No clap detected")
        return clap_detected
    except Exception as e:
        print(f"Error in clap detection:{e}")
        return False

def open_apps(command):
    # function to open apps
    if 'open youtube' in command:
        webbrowser.open('https://www.youtube.com')
        return "Opening YouTube"
    elif 'open google' in command:
        webbrowser.open('https://www.google.com')
        return "Opening Google"
    elif 'open facebook' in command:
        webbrowser.open('https://www.facebook.com')
        return "Opening Facebook"
    else:
        return "App not found"

def main():
    # logging setup
    print("Voice to Text")
    print("="*30)
    init_logging()
    tts_engine = initial_tts()
    say("Hi i am someone", tts_engine)
    while True:
        print("Enter to Tell something : ")
        user_input = input()
        detect_clap()
        if user_input.lower() == 'quit':
            print("Exiting Program.")
            break
        command = take_command(user_input)
        if command not in ["Timeout", "Unknown", "error"]:
            print(f"Command : {command}")
            response = open_apps(command)
            say(response, tts_engine)
        else:
            print("Please try speaking again")

if __name__ == "__main__":
    main()