# JARVIS - AI Assistant for Mac

A voice-activated AI agent bot named JARVIS that runs as a persistent macOS background service. The bot wakes up on handclap detection, launches applications, manages your Mac, and maintains intelligent conversations using Google Gemini API.

## Features

- **Clap Detection**: Automatically wakes up JARVIS with a handclap sound
- **Voice Conversation**: Full speech-to-speech interaction with AI
- **Application Launcher**: Open Spotify, VSCode, Browser, Terminal, Mail, Calendar via voice
- **System Control**: Control volume, brightness, lock screen, and sleep via voice
- **Persistent Daemon**: Runs silently in the background as a macOS Launch Agent
- **Intelligent Responses**: Powered by Google Gemini API for contextual answers

## Prerequisites

- **macOS 10.14+** with Python 3.11+
- **Microphone and Speakers** for audio I/O
- **Google Gemini API Key** (free tier available at https://ai.google.dev)
- **Xcode Command Line Tools** for compilation of PyAudio

## Installation

### 1. Clone or Download the Project

```bash
cd jarvis_entry
```

### 2. Get Your Gemini API Key

1. Go to [Google AI Studio](https://ai.google.dev)
2. Click "Get API Key"
3. Create a new API key
4. Copy the key

### 3. Install Dependencies

```bash
# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install Xcode Command Line Tools (if not already installed)
xcode-select --install

# Install Python dependencies
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the environment template
cp .env.example .env

# Edit .env and add your Gemini API key
nano .env
# Or use your preferred editor
```

### 5. Run JARVIS

#### Development Mode (Manual)
```bash
python3 -m src.main
```

#### Background Daemon Mode (Always On)
```bash
# Run the setup script to install as macOS Launch Agent
bash setup.sh

# JARVIS will now start automatically on system boot
# To check if it's running:
ps aux | grep jarvis

# To stop JARVIS:
launchctl unload ~/Library/LaunchAgents/com.jarvis.agent.plist

# To start JARVIS again:
launchctl load ~/Library/LaunchAgents/com.jarvis.agent.plist

# To view logs:
log stream --predicate 'process == "jarvis"'
```

## Usage

### Activation

1. **Clap** your hands loudly - JARVIS will respond with "Good evening, Sir" and the current time
2. JARVIS is now listening for your voice input

### Voice Commands

<table>
<tr><th>Category</th><th>Examples</th></tr>
<tr><td>Applications</td><td>"Open Spotify", "Launch VSCode", "Open Browser", "Start Terminal"</td></tr>
<tr><td>System Control</td><td>"Increase volume", "Decrease brightness", "Lock screen", "Go to sleep"</td></tr>
<tr><td>Information</td><td>"What time is it?", "What's the weather?", "Tell me a joke"</td></tr>
<tr><td>General Chat</td><td>Any question or request as you would ask a human assistant</td></tr>
</table>

### Examples

```
You: [Clap clap]
JARVIS: "Good evening, Sir. The time is 3:45 PM. How may I assist you?"

You: "Open Spotify"
JARVIS: "Opening Spotify for you."
[Spotify opens]

You: "Increase the volume"
JARVIS: "Adjusting the volume."
[System volume increases]

You: "What's the time?"
JARVIS: "It is currently 3:47 PM."

You: "Tell me about Python"
JARVIS: "Python is a high-level, interpreted programming language..."
```

## Configuration

Edit `.env` to customize settings:

```env
# Clap sensitivity (70-100, higher = less sensitive)
CLAP_THRESHOLD=70

# Clap duration range in milliseconds
CLAP_DURATION_MIN=100
CLAP_DURATION_MAX=300

# Voice speed (0.5 = slow, 1.0 = normal, 2.0 = fast)
VOICE_SPEED=1.0

# Enable debug logging
DEBUG=False
```

## Troubleshooting

### JARVIS doesn't respond to claps

1. **Check microphone**: Go to System Preferences > Sound > Input and make sure your microphone is selected
2. **Test microphone**: Try speaking - JARVIS should show it's listening
3. **Adjust threshold**: In `.env`, try lowering `CLAP_THRESHOLD` for more sensitivity
4. **Volume issue**: Make sure your system volume isn't too low

### Speech recognition isn't working

1. **Check internet**: Google Speech Recognition requires internet connection
2. **Microphone permissions**: Ensure Python has microphone access
   - Go to System Preferences > Security & Privacy > Microphone
   - Grant access to Terminal or Python
3. **Background noise**: Find a quieter location for testing

### No audio response from JARVIS

1. **Check speaker volume**: Make sure system volume isn't muted
2. **Test speakers**: Go to System Preferences > Sound > Output
3. **Check logs**: `log stream --predicate 'process == "jarvis"'`

### Issues with Gemini API

1. **Check API key**: Verify your key in `.env` is correct
2. **Test internet connection**: Open a browser to verify internet access
3. **Check API usage**: Go to [Google AI Studio](https://ai.google.dev) to see your usage

### JARVIS not running in background

1. **Check if Launch Agent is loaded**:
   ```bash
   launchctl list | grep jarvis
   ```

2. **Reload the agent**:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.jarvis.agent.plist
   launchctl load ~/Library/LaunchAgents/com.jarvis.agent.plist
   ```

3. **View error logs**:
   ```bash
   tail -f ~/Library/Logs/jarvis.log
   ```

## Project Structure

```
jarvis_entry/
├── src/
│   ├── __init__.py              # Package marker
│   ├── main.py                  # Main event loop
│   ├── config.py                # Configuration and constants
│   ├── logger.py                # Logging setup
│   ├── clap_detector.py         # Clap detection
│   ├── speech_processor.py      # Speech I/O
│   ├── llm_handler.py           # Gemini API integration
│   ├── app_launcher.py          # Application control
│   └── conversation_manager.py  # Conversation logic
├── launch_agents/
│   └── com.jarvis.agent.plist   # macOS Launch Agent config
├── requirements.txt             # Python dependencies
├── setup.sh                      # Installation script
├── .env.example                 # Environment variables template
├── .env                         # Your configuration (not in Git)
└── README.md                    # This file
```

## Architecture

JARVIS follows a modular architecture:

1. **Clap Detector**: Continuously monitors microphone for clap sounds
2. **Speech Processor**: Handles speech-to-text and text-to-speech
3. **Conversation Manager**: Manages state and routes user input
4. **LLM Handler**: Interfaces with Google Gemini API
5. **App Launcher**: Executes voice commands for applications and system controls
6. **Main Event Loop**: Coordinates all components

## API Costs

The free tier of Google Gemini API provides:

- **60 requests per minute** (sufficient for normal usage)
- Completely free for limited usage
- Upgrade to paid if you need higher limits

## Security & Privacy

- **Local Processing**: Most processing happens locally on your Mac
- **Microphone Access**: Requires explicit permission (ask on first run)
- **API Key Security**: Keep your `.env` file safe and never commit it to Git
- **No Data Logging**: Conversations are not stored unless you configure logging

## Roadmap

- [ ] Custom wake words (alternative to clap)
- [ ] Custom voice commands library
- [ ] Voice profile recognition
- [ ] Integration with Apple Siri
- [ ] Advanced gesture recognition
- [ ] Conversation memory (long-term learning)
- [ ] Multi-language support

## Contributing

Feel free to fork, modify, and extend JARVIS for your needs!

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions:

1. Check the Troubleshooting section above
2. Review the logs: `tail -f ~/Library/Logs/jarvis.log`
3. Open an issue with details about your problem

## Acknowledgments

Inspired by JARVIS from Iron Man - "I can run facial recognition software, but I'm not going to unless you ask me to."

---

**Remember**: JARVIS is here to assist you. Use it wisely! 🤖
