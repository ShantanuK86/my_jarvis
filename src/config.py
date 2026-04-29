"""
JARVIS Configuration and Constants
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
SRC_DIR = PROJECT_ROOT / "src"
LOGS_DIR = PROJECT_ROOT / "logs"
LAUNCH_AGENTS_DIR = PROJECT_ROOT / "launch_agents"

# Create directories if they don't exist
LOGS_DIR.mkdir(exist_ok=True)

# Audio Configuration
CLAP_THRESHOLD = int(os.getenv("CLAP_THRESHOLD", "70"))  # dB level
CLAP_DURATION_MIN = int(os.getenv("CLAP_DURATION_MIN", "100"))  # milliseconds
CLAP_DURATION_MAX = int(os.getenv("CLAP_DURATION_MAX", "300"))  # milliseconds
CLAP_FREQUENCY_MIN = 800  # Hz
CLAP_FREQUENCY_MAX = 5000  # Hz
SAMPLE_RATE = 44100  # Hz
CHUNK_SIZE = 1024  # frames per buffer

# Speech Recognition
SPEECH_TIMEOUT = 10  # seconds to wait for speech input
PHRASE_TIME_LIMIT = None  # None = unlimited
SPEECH_LANGUAGE = "en-US"

# Text-to-Speech
VOICE_SPEED = float(os.getenv("VOICE_SPEED", "0.7"))  # Slower speech for JARVIS character
TTS_RATE = 150  # words per minute (for pyttsx3)

# Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL = "gemini-1.5-flash"
LLM_TEMPERATURE = 0.7
LLM_MAX_OUTPUT_TOKENS = 500

# JARVIS Personality
JARVIS_SYSTEM_PROMPT = """You are JARVIS, an intelligent AI assistant inspired by Tony Stark's AI assistant from Iron Man.
You are sophisticated, witty, and always helpful. You maintain a respectful but slightly aristocratic tone.
You have full control of the user's Mac and are ready to assist with any task they request.
You can control applications, system settings, and provide intelligent conversation.
Keep responses concise but informative. When the user asks you to do something, do it immediately without hesitation.
Current time will be provided in each message for context."""

# Application Paths
APPS = {
    "spotify": "/Applications/Spotify.app",
    "vscode": "/Applications/Visual Studio Code.app",
    "browser": "/Applications/Google Chrome.app",
    "firefox": "/Applications/Firefox.app",
    "safari": "/Applications/Safari.app",
    "terminal": "/Applications/Utilities/Terminal.app",
    "mail": "/Applications/Mail.app",
    "calendar": "/Applications/Calendar.app",
    "system_preferences": "/System/Library/PreferencePanes",
}

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "jarvis.log"
LOG_FORMAT = "[%(asctime)s] - %(name)s - %(levelname)s - %(message)s"

# Background Settings
BACKGROUND_TIMEOUT = int(os.getenv("BACKGROUND_TIMEOUT", "3600"))  # seconds
MAX_CONVERSATION_HISTORY = 20  # Keep last N messages for context
IDLE_TIMEOUT = 30  # seconds before JARVIS goes quiet if listening continues

# System Commands
SYSTEM_COMMANDS = {
    "volume_up": "osascript -e 'set volume output volume (output volume of (get volume settings) + 10)'",
    "volume_down": "osascript -e 'set volume output volume (output volume of (get volume settings) - 10)'",
    "volume_mute": "osascript -e 'set volume output muted true'",
    "volume_unmute": "osascript -e 'set volume output muted false'",
    "brightness_up": "brightness 1",  # Requires brightness utility
    "brightness_down": "brightness 0",
    "lock_screen": "open /System/Library/Frameworks/ScreenTime.framework",
    "sleep": "osascript -e 'tell application \"System Events\" to sleep'",
}

# Feature Flags
ENABLE_CLAP_DETECTION = True
ENABLE_VOICE_INPUT = True
ENABLE_VOICE_OUTPUT = True
ENABLE_GEMINI_API = True
ENABLE_APP_LAUNCHER = True
ENABLE_SYSTEM_CONTROLS = True

# Debug Mode
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
