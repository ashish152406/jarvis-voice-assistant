# Personal AI Voice Assistant System (inspired by JARVIS)

A multi-module AI voice assistant project demonstrating two distinct paradigms for building personal assistants: an offline-first Command Line Interface (CLI) assistant and a web-based Multilingual AI assistant powered by Google Gemini.

---

## 🛠️ System Architecture & Modules

### 1. JARVIS CLI Voice Assistant (`jarvis_cli/`)
An offline-first voice command assistant built with Python. It runs inside a command-line interface with a sci-fi cybernetic theme.
- **Voice Recognition (Speech-to-Text):** Google Web Speech API interface via Python's `SpeechRecognition` library.
- **Voice Engine (Text-to-Speech):** `pyttsx3` library providing native, offline speech synthesis.
- **Graceful Keyboard Fallback:** If microphone access is blocked or PyAudio is missing, the application automatically switches to interactive CLI text-input, continuing to talk back via speech synthesis.
- **Core Commands & Actions:**
  - *Wikipedia Queries:* Searches, extracts summaries, and reads them out.
  - *Application Launcher:* Launches Notepad, Calculator, Google Chrome, etc.
  - *Browser Automation:* Performs direct web searches on Google and YouTube.
  - *Weather Information:* Retrieves real-time weather details for any city via the `wttr.in` API.
  - *Social/Gimmicks:* Tells programmer jokes, handles basic greetings, and responds to conversational prompts.

### 2. Multilingual AI Assistant (`multilingual_assistant/`)
A responsive, futuristic web assistant utilizing state-of-the-art Large Language Models.
- **Frontend Framework:** Streamlit customized with a custom glassmorphism theme and animated glow effects.
- **Brain Engine:** Google Gemini API (`gemini-1.5-flash` or `gemini-1.5-pro` configurable via sidebar).
- **Web-native STT:** Uses the browser's built-in Web Speech API (`webkitSpeechRecognition`) embedded in the app. No heavy python audio packages required to compile or run.
- **Multilingual TTS:** Powered by Google Text-to-Speech (`gTTS`) generating smooth natural voices that play automatically inside the browser.
- **Supported Languages:** English (US & UK), Hindi, Spanish, French, German, Japanese, Italian, Portuguese, and Chinese.

---

## 🚀 Installation & Setup (Windows)

The repository contains an automated setup script that configures the environment and installs all dependencies.

1. **Run Setup Script:**
   Double-click the `setup.bat` file in the project root directory, or open your terminal (PowerShell / Command Prompt) and run:
   ```cmd
   setup.bat
   ```
   This script will:
   - Create a Python virtual environment (`.venv`).
   - Upgrade `pip` to the latest version.
   - Install required packages for both modules.
   - Check if `pyaudio` installs successfully.
   - Create a template `.env` file for API Keys.

2. **Configure Gemini API Key:**
   Open `multilingual_assistant/.env` and paste your Google AI Studio API key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```
   *(You can obtain a free API key at [Google AI Studio](https://aistudio.google.com/))*

---

## 💻 Running the Assistants

Make sure to activate the virtual environment before launching either module.

Open a terminal in the project root and run:
```powershell
# Activate the virtual environment
call .venv\Scripts\activate
```

### Module 1: Run JARVIS CLI Assistant
```powershell
python jarvis_cli\jarvis.py
```
- Say your command clearly when the terminal says `Listening...`.
- Try saying: *"search wikipedia for space exploration"*, *"open youtube"*, *"what is the weather in Tokyo"*, or *"tell me a joke"*.

### Module 2: Run Multilingual Web Assistant
```powershell
streamlit run multilingual_assistant\app.py
```
- Open the browser link shown in the terminal (usually `http://localhost:8501`).
- Select your preferred model, language, and settings in the sidebar.
- Click the glowing microphone button to speak, or write in the chat input box at the bottom.

---

## 🔧 Troubleshooting PyAudio (JARVIS CLI)

Because `pyaudio` relies on C-bindings for portaudio, installing it on Windows occasionally fails if compiler tools are missing. 
- If `setup.bat` flags a PyAudio installation warning, JARVIS CLI will default to keyboard typing. 
- To fix PyAudio and enable CLI microphone listening, run:
  ```powershell
  pip install pipwin
  pipwin install pyaudio
  ```
- Alternatively, download the precompiled binary `.whl` corresponding to your Python version from [Christoph Gohlke's Python Binaries archive](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) and install it manually:
  ```powershell
  pip install PyAudio-xxx.whl
  ```
