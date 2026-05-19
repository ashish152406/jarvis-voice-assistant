import os
import sys
import time
import datetime
import webbrowser
import random
import requests

# Set terminal encoding to support unicode
sys.stdout.reconfigure(encoding='utf-8')

# Try importing speech recognition
try:
    import speech_recognition as sr
except ImportError:
    print("SpeechRecognition library not found. Please run the setup first.")
    sys.exit(1)

# Try importing pyttsx3 for offline Text-to-Speech
try:
    import pyttsx3
except ImportError:
    print("pyttsx3 library not found. Please run the setup first.")
    sys.exit(1)

# Try importing wikipedia
try:
    import wikipedia
except ImportError:
    print("wikipedia library not found. Please run the setup first.")
    sys.exit(1)

# Check for PyAudio
try:
    import pyaudio
    HAS_PYAUDIO = True
except ImportError:
    HAS_PYAUDIO = False

# ANSI Color Codes for Futuristic JARVIS CLI
CYAN = '\033[96m'
BLUE = '\033[94m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BOLD = '\033[1m'
RESET = '\033[0m'

# Initialize TTS Engine
try:
    # SAPI5 is the native Windows TTS API
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    # Try to find a male voice for JARVIS, otherwise use default
    jarvis_voice = None
    for voice in voices:
        if "david" in voice.name.lower() or "zira" not in voice.name.lower():
            jarvis_voice = voice.id
            break
    if jarvis_voice:
        engine.setProperty('voice', jarvis_voice)
    else:
        engine.setProperty('voice', voices[0].id if voices else None)
        
    engine.setProperty('rate', 180)  # Speed of speech
except Exception as e:
    print(f"{RED}Error initializing text-to-speech engine: {e}{RESET}")
    engine = None

def speak(audio):
    """Speak text using pyttsx3 and print to console."""
    print(f"{CYAN}{BOLD}JARVIS: {RESET}{CYAN}{audio}{RESET}")
    if engine:
        try:
            engine.say(audio)
            engine.runAndWait()
        except Exception as e:
            # Fallback if engine fails during runtime
            pass

def wish_me():
    """Greet the user based on the current time of day."""
    hour = int(datetime.datetime.now().hour)
    greeting = "Good morning"
    if 12 <= hour < 18:
        greeting = "Good afternoon"
    elif hour >= 18:
        greeting = "Good evening"
        
    speak(f"{greeting}, sir. I am JARVIS, your personal artificial intelligence assistant. How may I help you today?")

def take_command():
    """Listen to voice input using speech_recognition or fallback to text if mic fails."""
    if not HAS_PYAUDIO:
        print(f"\n{YELLOW}[System Warning: PyAudio is not installed. Voice input is unavailable.]{RESET}")
        return take_text_input()
        
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print(f"\n{BLUE}{BOLD}Listening...{RESET}")
        r.pause_threshold = 1.0
        r.energy_threshold = 300  # Adjust according to environment noise
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=8)
        except sr.WaitTimeoutError:
            return "none"
        except Exception as e:
            print(f"{RED}Error accessing microphone: {e}{RESET}")
            return take_text_input()

    try:
        print(f"{BLUE}Recognizing...{RESET}")
        query = r.recognize_google(audio, language='en-in')
        print(f"{GREEN}User said: {query}\n{RESET}")
        return query.lower()
    except sr.UnknownValueError:
        # Don't speak to avoid annoying loops, just return none
        return "none"
    except sr.RequestError as e:
        speak("Sir, I'm having trouble accessing the Google recognition service. Falling back to manual text input.")
        return take_text_input()
    except Exception as e:
        print(f"{RED}Speech recognition error: {e}{RESET}")
        return take_text_input()

def take_text_input():
    """Prompt the user for manual text input."""
    try:
        query = input(f"\n{GREEN}{BOLD}Type Command > {RESET}")
        return query.strip().lower()
    except (KeyboardInterrupt, EOFError):
        return "exit"

def get_weather(city):
    """Fetch live weather updates using wttr.in (no API key needed)."""
    try:
        # Fetching weather in condition + temperature format
        url = f"https://wttr.in/{city}?format=%C+%t"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            weather_info = response.text.strip()
            return f"The weather in {city} is currently {weather_info}."
        else:
            return f"I couldn't fetch the weather details for {city} right now."
    except Exception:
        return "I'm sorry, I encountered a network error while retrieving the weather."

def get_joke():
    """Return a random technology joke."""
    jokes = [
        "Why do programmers wear glasses? Because they can't C#.",
        "There are 10 types of people in the world: those who understand binary, and those who don't.",
        "How many programmers does it take to change a light bulb? None, that's a hardware problem.",
        "What is a programmer's favorite hangout place? Foo Bar.",
        "Why did the programmer quit his job? Because he didn't get arrays.",
        "A SQL query walks into a bar, walks up to two tables and asks, 'Can I join you?'",
        "Why do Java programmers have to wear glasses? Because they don't C#.",
        "An optimist says: the glass is half-full. A pessimist says: the glass is half-empty. A programmer says: the glass is twice as large as it needs to be."
    ]
    return random.choice(jokes)

def run_jarvis():
    """Main execution loop for JARVIS CLI."""
    # Print cool futuristic ascii header
    ascii_art = f"""
{CYAN}
   ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
   ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
   ██║███████║██████╔╝██║   ██║██║███████╗
   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
   ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
   ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
      :: Personal AI Voice Assistant ::
{RESET}"""
    print(ascii_art)
    
    # Check PyAudio status
    if HAS_PYAUDIO:
        print(f"{GREEN}[Voice Input Enabled]{RESET} Microphones are active.")
    else:
        print(f"{YELLOW}[Keyboard Input Fallback]{RESET} PyAudio is missing. You can type commands below.")
        
    wish_me()
    
    while True:
        query = take_command()
        
        # If no speech was detected
        if query == "none" or not query:
            continue
            
        # Exit commands
        if any(cmd in query for cmd in ["exit", "quit", "bye", "shutdown jarvis", "sleep jarvis"]):
            speak("Understood, sir. Shutting down system modules. Have a pleasant day.")
            break
            
        # Command Parsing
        # 1. Wikipedia Search
        elif 'wikipedia' in query:
            speak('Searching Wikipedia...')
            query = query.replace("wikipedia", "").strip()
            query = query.replace("search", "").strip()
            query = query.replace("for", "").strip()
            
            if not query:
                speak("Sir, what topic would you like me to look up on Wikipedia?")
                query = take_command()
                if query == "none" or not query:
                    continue
            
            try:
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia...")
                speak(results)
            except wikipedia.exceptions.DisambiguationError as e:
                speak(f"Sir, there are multiple results for {query}. Could you be more specific?")
                print(f"{YELLOW}Options: {e.options[:5]}{RESET}")
            except wikipedia.exceptions.PageError:
                speak(f"I apologize, sir. I could not find any pages matching '{query}'.")
            except Exception as e:
                speak("I encountered an issue retrieving the information.")
                print(e)

        # 2. Open Websites
        elif 'open google' in query:
            speak("Opening Google, sir.")
            webbrowser.open("https://google.com")
            
        elif 'open youtube' in query:
            speak("Opening YouTube, sir.")
            webbrowser.open("https://youtube.com")
            
        elif 'open stackoverflow' in query:
            speak("Opening Stack Overflow, sir.")
            webbrowser.open("https://stackoverflow.com")

        elif 'open github' in query:
            speak("Opening GitHub, sir.")
            webbrowser.open("https://github.com")

        # 3. Google/YouTube Search
        elif 'search google for' in query or 'google search' in query:
            search_query = query.replace("search google for", "").replace("google search", "").strip()
            if search_query:
                speak(f"Searching Google for {search_query}")
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
            else:
                speak("What would you like me to search for on Google, sir?")

        elif 'search youtube for' in query or 'play on youtube' in query:
            search_query = query.replace("search youtube for", "").replace("play on youtube", "").strip()
            if search_query:
                speak(f"Searching YouTube for {search_query}")
                webbrowser.open(f"https://www.youtube.com/results?search_query={search_query}")
            else:
                speak("What would you like me to search for on YouTube, sir?")

        # 4. Play Music
        elif 'play music' in query or 'play songs' in query:
            # We can search local Music library on Windows
            music_dir = os.path.expanduser('~/Music')
            if os.path.exists(music_dir):
                songs = [f for f in os.listdir(music_dir) if f.endswith(('.mp3', '.wav', '.m4a'))]
                if songs:
                    random_song = random.choice(songs)
                    speak(f"Playing a song from your music directory, sir: {random_song}")
                    os.startfile(os.path.join(music_dir, random_song))
                else:
                    speak("I found no audio files in your local Music folder. Opening a music stream on YouTube instead.")
                    webbrowser.open("https://www.youtube.com/watch?v=jfKfPfyJRdk&list=RDMM") # Lofi music stream
            else:
                speak("Opening a music stream on YouTube, sir.")
                webbrowser.open("https://www.youtube.com/watch?v=jfKfPfyJRdk&list=RDMM")

        # 5. Tell Time/Date
        elif 'time' in query:
            str_time = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"Sir, the current time is {str_time}")
            
        elif 'date' in query or 'today' in query:
            str_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
            speak(f"Today is {str_date}")

        # 6. System Applications
        elif 'open notepad' in query:
            speak("Opening Notepad, sir.")
            os.system("notepad.exe")

        elif 'open calculator' in query:
            speak("Opening Calculator, sir.")
            os.system("calc.exe")

        # 7. Weather Info
        elif 'weather' in query:
            speak("Which city's weather would you like to know, sir?")
            city = take_command()
            if city != "none" and city:
                speak("Fetching weather information, please hold on...")
                info = get_weather(city)
                speak(info)
            else:
                speak("I did not catch the city name.")

        # 8. Tell Jokes
        elif 'joke' in query or 'make me laugh' in query:
            speak(get_joke())

        # 9. Small Talk / Greetings
        elif 'how are you' in query:
            speak("I am functioning at peak capacity, sir. Thank you for asking. How are you?")
            
        elif 'fine' in query or 'good' in query:
            speak("Excellent to hear, sir. Let me know if you require any assistance.")

        elif 'who are you' in query or 'what is your name' in query:
            speak("I am JARVIS, your personal voice-controlled artificial intelligence assistant.")

        # If query doesn't match anything, search Google
        else:
            speak("Sir, I could not find a specific command for that. Shall I perform a Google search instead?")
            reply = take_command()
            if 'yes' in reply or 'sure' in reply or 'ok' in reply:
                speak(f"Searching Google for {query}")
                webbrowser.open(f"https://www.google.com/search?q={query}")
            else:
                speak("Understood. I will stand by for your next command.")

if __name__ == "__main__":
    try:
        run_jarvis()
    except KeyboardInterrupt:
        print("\nExiting JARVIS. Goodbye, sir.")
        sys.exit(0)
