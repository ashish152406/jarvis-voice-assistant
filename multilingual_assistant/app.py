import os
import io
import streamlit as st
import google.generativeai as genai
from gtts import gTTS
from dotenv import load_dotenv

# Page configuration
st.set_page_config(
    page_title="JARVIS Multilingual AI Assistant",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables
load_dotenv()

# Helper function to read CSS
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    else:
        st.warning(f"CSS file not found at {file_name}")

# Inject Custom Stylesheet
css_path = os.path.join(os.path.dirname(__file__), "assets", "custom.css")
local_css(css_path)

# Language Configuration Mapping
LANGUAGES = {
    "English (US)": {"code": "en", "recognition_code": "en-US"},
    "English (UK)": {"code": "en", "recognition_code": "en-GB"},
    "Hindi (हिंदी)": {"code": "hi", "recognition_code": "hi-IN"},
    "Spanish (Español)": {"code": "es", "recognition_code": "es-ES"},
    "French (Français)": {"code": "fr", "recognition_code": "fr-FR"},
    "German (Deutsch)": {"code": "de", "recognition_code": "de-DE"},
    "Japanese (日本語)": {"code": "ja", "recognition_code": "ja-JP"},
    "Italian (Italiano)": {"code": "it", "recognition_code": "it-IT"},
    "Portuguese (Português)": {"code": "pt", "recognition_code": "pt-PT"},
    "Chinese (Mandarin)": {"code": "zh-CN", "recognition_code": "zh-CN"}
}

# Sidebar Elements
st.sidebar.markdown("## ⚙️ Configuration")

# API Key validation & input
api_key = st.sidebar.text_input(
    "Google Gemini API Key",
    value=os.getenv("GEMINI_API_KEY", ""),
    type="password",
    help="Enter your Google Gemini API Key. Get one from Google AI Studio."
)

# Configure Gemini API immediately to fetch models dynamically
if api_key:
    genai.configure(api_key=api_key)
    has_api = True
else:
    has_api = False

# Configuration settings
selected_lang_name = st.sidebar.selectbox("Assistant Language", list(LANGUAGES.keys()), index=0)
lang_info = LANGUAGES[selected_lang_name]

# Fetch available models dynamically
available_models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
if has_api:
    try:
        models = [m.name.replace("models/", "") for m in genai.list_models() if "generateContent" in m.supported_generation_methods]
        if models:
            # Re-order to prefer gemini-1.5-flash if present
            available_models = models
    except Exception:
        pass

default_index = 0
if "gemini-1.5-flash" in available_models:
    default_index = available_models.index("gemini-1.5-flash")
elif "gemini-pro" in available_models:
    default_index = available_models.index("gemini-pro")

selected_model = st.sidebar.selectbox(
    "Gemini Model",
    available_models,
    index=default_index
)

temperature = st.sidebar.slider("Creativity (Temperature)", min_value=0.0, max_value=1.0, value=0.7, step=0.1)
enable_voice = st.sidebar.checkbox("Enable Audio Response", value=True)

# Add clear chat button
if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.chat_history = []
    st.session_state.last_voice_query = None
    if "speech" in st.query_params:
        st.query_params.pop("speech")
    st.rerun()

# Info block in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    ### About
    This is a **Multilingual AI Assistant** powered by **Google Gemini** and **gTTS**.
    
    It supports:
    - Web browser voice speech recording
    - Multi-turn conversation logic
    - High-quality text-to-speech audio feedback
    - Dynamic language translations
    """
)

# Initialize Session States
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "last_voice_query" not in st.session_state:
    st.session_state.last_voice_query = None

# Layout header
st.markdown('<h1 class="glowing-title">JARVIS AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="glowing-subtitle">MODERN MULTILINGUAL PERSONAL VOICE ASSISTANT</p>', unsafe_allow_html=True)

if not has_api:
    st.warning("⚠️ Google Gemini API Key is missing. Please configure it in the sidebar or setup a .env file.")

# Web Speech API Audio Recorder Component (Browser Speech to Text)
def render_browser_mic(lang_recognition_code):
    html_code = f"""
    <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Outfit', sans-serif;">
        <button id="mic-btn" class="mic-btn" onclick="toggleListening()">🎙️</button>
        <p id="mic-status" style="color: #94a3b8; margin-top: 10px; font-size: 14px; font-weight: 500;">Click to Speak</p>
    </div>
    
    <style>
        .mic-btn {{
            background: radial-gradient(circle, #00f2fe 0%, #4facfe 100%);
            border: none;
            color: #0b1528;
            width: 70px;
            height: 70px;
            border-radius: 50%;
            font-size: 28px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 0 15px rgba(0, 242, 254, 0.4);
            transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }}
        .mic-btn:hover {{
            transform: scale(1.08);
            box-shadow: 0 0 25px rgba(0, 242, 254, 0.7);
        }}
        .mic-btn:active {{
            transform: scale(0.95);
        }}
        .recording {{
            background: radial-gradient(circle, #ef4444 0%, #dc2626 100%) !important;
            box-shadow: 0 0 20px rgba(239, 68, 68, 0.7) !important;
            animation: pulse 1.2s infinite;
        }}
        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5); }}
            70% {{ box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }}
        }}
    </style>
    
    <script>
        var recognition;
        var isListening = false;
        
        function toggleListening() {{
            var btn = document.getElementById('mic-btn');
            var status = document.getElementById('mic-status');
            
            if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {{
                status.innerText = "Speech recognition is not supported in this browser.";
                return;
            }}
            
            if (isListening) {{
                recognition.stop();
                return;
            }}
            
            var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.lang = "{lang_recognition_code}";
            recognition.continuous = false;
            recognition.interimResults = false;
            
            recognition.onstart = function() {{
                isListening = true;
                btn.classList.add('recording');
                status.innerText = "Listening... Speak now";
            }};
            
            recognition.onerror = function(event) {{
                status.innerText = "Error: " + event.error;
                btn.classList.remove('recording');
                isListening = false;
            }};
            
            recognition.onend = function() {{
                btn.classList.remove('recording');
                isListening = false;
            }};
            
            recognition.onresult = function(event) {{
                var resultText = event.results[0][0].transcript;
                status.innerText = "Recognized: " + resultText;
                
                // Pass text back to Streamlit URL query parameter
                var url = new URL(window.parent.location.href);
                url.searchParams.set('speech', resultText);
                window.parent.location.href = url.toString();
            }};
            
            recognition.start();
        }}
    </script>
    """
    st.components.v1.html(html_code, height=140)

# Process Voice input from URL query parameter
voice_query = st.query_params.get("speech", None)
current_query = None

if voice_query and voice_query != st.session_state.last_voice_query:
    current_query = voice_query
    st.session_state.last_voice_query = voice_query
    # Clean URL query parameter so it doesn't repeat on refresh
    st.query_params.pop("speech", None)

# Main UI Layout split
col_input, col_info = st.columns([2, 1])

with col_input:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 🎙️ Speak to JARVIS")
    render_browser_mic(lang_info["recognition_code"])
    st.markdown('</div>', unsafe_allow_html=True)

with col_info:
    st.markdown('<div class="glass-card" style="height: 100%;">', unsafe_allow_html=True)
    st.markdown("### ℹ️ Voice Assistant Status")
    
    # Render Status
    if has_api:
        st.markdown(f'<p><span class="status-indicator status-active"></span>Connected to Gemini API</p>', unsafe_allow_html=True)
        st.markdown(f"**Model:** `{selected_model}`")
        st.markdown(f"**Language:** `{selected_lang_name}`")
    else:
        st.markdown(f'<p><span class="status-indicator"></span>API Key Missing</p>', unsafe_allow_html=True)
        st.markdown("Please configure the Gemini API Key in the sidebar.")
    st.markdown('</div>', unsafe_allow_html=True)

# Manual Text Input fallback
st.markdown("### 💬 Chat Interface")
with st.form(key="chat_form", clear_on_submit=True):
    text_query = st.text_input("Type your query here...")
    submit_button = st.form_submit_button("Send Query")

if submit_button and text_query:
    current_query = text_query

# Handle query processing
if current_query and has_api:
    # Append user message to history
    st.session_state.chat_history.append({"role": "user", "text": current_query})
    
    with st.spinner("JARVIS is thinking..."):
        try:
            # Build conversation context prompt
            system_instruction = (
                "You are JARVIS, a highly advanced artificial intelligence assistant inspired by the JARVIS assistant from Iron Man. "
                "Respond politely, helpfully, and with high intelligence. "
                f"Always respond in the selected language: {selected_lang_name}. "
                "Keep your answers relatively short and conversational, as they will be spoken aloud to the user."
            )
            
            try:
                # Try modern system instruction initialization
                model = genai.GenerativeModel(
                    model_name=selected_model,
                    generation_config={"temperature": temperature},
                    system_instruction=system_instruction
                )
                
                # Format history for Gemini chat structure
                chat = model.start_chat(history=[])
                
                # Feed past history (up to last 6 messages to stay fast and context-focused)
                recent_history = st.session_state.chat_history[:-1][-6:]
                for msg in recent_history:
                    if msg["role"] == "user":
                        # Send message silently to build context history
                        try:
                            chat.send_message(msg["text"])
                        except Exception:
                            pass
                
                # Send current message
                response = chat.send_message(current_query)
                response_text = response.text
                
            except TypeError:
                # Fallback for older versions of google-generativeai where system_instruction isn't supported
                model = genai.GenerativeModel(
                    model_name=selected_model,
                    generation_config={"temperature": temperature}
                )
                
                # Format history context and system instruction in a single prompt
                recent_history = st.session_state.chat_history[:-1][-6:]
                formatted_prompt = f"System Instruction: {system_instruction}\n\n"
                for msg in recent_history:
                    role = "User" if msg["role"] == "user" else "JARVIS"
                    formatted_prompt += f"{role}: {msg['text']}\n"
                formatted_prompt += f"User: {current_query}\nJARVIS:"
                
                response = model.generate_content(formatted_prompt)
                response_text = response.text
            
            # Save assistant response
            st.session_state.chat_history.append({"role": "assistant", "text": response_text})
            
            # Trigger audio generation if enabled
            if enable_voice:
                tts = gTTS(text=response_text, lang=lang_info["code"], slow=False)
                audio_bytes = io.BytesIO()
                tts.write_to_fp(audio_bytes)
                audio_bytes.seek(0)
                st.session_state.autoplay_audio = audio_bytes.read()
                
        except Exception as e:
            st.error(f"Error communicating with Gemini: {e}")

# Display Chat History
st.markdown('<div class="chat-container">', unsafe_allow_html=True)
for msg in reversed(st.session_state.chat_history):
    if msg["role"] == "user":
        st.markdown(
            f"""
            <div class="chat-bubble user-bubble">
                <div class="bubble-sender">YOU</div>
                {msg['text']}
            </div>
            """, 
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""
            <div class="chat-bubble assistant-bubble">
                <div class="bubble-sender">JARVIS</div>
                {msg['text']}
            </div>
            """, 
            unsafe_allow_html=True
        )
st.markdown('</div>', unsafe_allow_html=True)

# Autoplay Audio if generated in this run
if enable_voice and "autoplay_audio" in st.session_state and st.session_state.autoplay_audio:
    # 1. Render standard visual player (no autoplay argument to avoid compatibility error)
    st.audio(st.session_state.autoplay_audio, format="audio/mp3")
    
    # 2. Inject hidden HTML5 autoplay script using base64 audio bytes
    import base64
    b64 = base64.b64encode(st.session_state.autoplay_audio).decode()
    audio_html = f"""
        <audio autoplay="true" style="display:none;">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
        </audio>
    """
    st.markdown(audio_html, unsafe_allow_html=True)
    
    # Clear the audio after playing to avoid repeating on user interaction
    st.session_state.autoplay_audio = None
