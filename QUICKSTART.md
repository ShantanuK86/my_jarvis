# JARVIS Quick Start Guide

## 🚀 Getting Started with JARVIS

Your AI assistant bot is now fully built and ready to deploy!

## Installation & Setup

### Step 1: Get Your Gemini API Key

1. Go to [Google AI Studio](https://ai.google.dev)
2. Click "Get API Key"
3. Create a new API key for your project
4. Copy your API key

### Step 2: Configure JARVIS

Edit the `.env` file in the project directory:

```bash
nano .env
```

Replace `test_key_please_replace_with_real_key` with your actual Gemini API key:

```
GEMINI_API_KEY=your_actual_api_key_here
```

### Step 3: Run the Setup Script

```bash
bash setup.sh
```

This will:
- Create a Python virtual environment
- Install all dependencies
- Set up macOS Launch Agent for background running
- Create log directories

### Step 4: Start JARVIS

After setup completes, JARVIS will start automatically. To verify it's running:

```bash
ps aux | grep jarvis
```

Or check immediately:

```bash
log stream --predicate 'process == "jarvis"'
```

## Using JARVIS

### Activation

1. **Clap your hands loudly twice** - JARVIS will respond with:
   - "Good evening, Sir. The time is [TIME]. How may I assist you?"

2. **Speak your command or question** - JARVIS will respond via voice

### Example Interactions

```
You: [Clap clap]
JARVIS: "Good evening, Sir. The time is 3:45 PM. How may I assist you?"

You: "Open Spotify"
JARVIS: "Opening Spotify for you."
[Spotify opens]

You: "Increase volume"
JARVIS: "Adjusting the volume."
[System volume increases]

You: "Tell me about machine learning"
JARVIS: "Machine learning is a subset of artificial intelligence..."
```

## Available Commands

### Applications
- "Open Spotify" / "Play music"
- "Open VSCode" / "Launch code editor"
- "Open browser"
- "Open terminal"
- "Open mail"
- "Open calendar"

### System Controls
- "Increase/Decrease volume"
- "Mute/Unmute audio"
- "Increase/Decrease brightness"
- "Lock screen" / "Lock Mac"
- "Go to sleep" / "Put Mac to sleep"

### General Queries
- "What time is it?"
- "Tell me about [topic]"
- "What's the weather?" (if configured)
- Any question you'd ask a human assistant!

## Troubleshooting

### JARVIS not responding to claps
- Check microphone access: System Preferences > Security & Privacy > Microphone
- Increase sensitivity by lowering `CLAP_THRESHOLD` in `.env` (try 65 instead of 70)
- Make sure you're in a quiet environment for first test

### No voice output from JARVIS
- Check system volume: System Preferences > Sound > Output
- Confirm speakers are working in System Preferences
- Try restarting JARVIS: `launchctl restart com.jarvis.agent`

### API Errors
- Verify your Gemini API key is correct in `.env`
- Check internet connection is active
- Verify API key hasn't reached usage limits on [Google AI Studio](https://ai.google.dev)

### View Detailed Logs

```bash
tail -f ~/Library/Logs/jarvis.log
```

Or stream in real-time:

```bash
log stream --predicate 'process == "jarvis"'
```

## Management Commands

### Stop JARVIS
```bash
launchctl unload ~/Library/LaunchAgents/com.jarvis.agent.plist
```

### Start JARVIS Again
```bash
launchctl load ~/Library/LaunchAgents/com.jarvis.agent.plist
```

### Restart JARVIS
```bash
launchctl stop com.jarvis.agent
launchctl start com.jarvis.agent
```

### View Launch Agent Status
```bash
launchctl list | grep jarvis
```

### Remove JARVIS Completely
```bash
launchctl unload ~/Library/LaunchAgents/com.jarvis.agent.plist
rm ~/Library/LaunchAgents/com.jarvis.agent.plist
```

## Testing without Background Daemon

To test JARVIS without installing as a daemon:

```bash
# Activate virtual environment
source venv/bin/activate

# Run main script
python3 -m src.main

# Or run tests
python3 test_jarvis.py
```

## Customization

### Adjust Clap Sensitivity

Edit `.env`:
- `CLAP_THRESHOLD=70` - Higher = less sensitive (range 60-100)
- Restart JARVIS: `launchctl restart com.jarvis.agent`

### Change Voice Speed

Edit `.env`:
- `VOICE_SPEED=1.0` - Try `0.8` for slower, `1.2` for faster

### Add Custom Commands

Edit `src/app_launcher.py` to add more applications:

```python
APPS = {
    "spotify": "/Applications/Spotify.app",
    "my_custom_app": "/Applications/MyApp.app",  # Add here
}
```

## Advanced Features

### Add More Applications

1. Find the app path:
   ```bash
   find /Applications -name "AppName.app" -type d
   ```

2. Add to `src/config.py` APPS dictionary

3. Update `JARVIS_SYSTEM_PROMPT` for better command recognition

### Custom Voice Commands

Edit `src/llm_handler.py` `extract_command()` method to add custom voice patterns

### Enable Debug Logging

Edit `.env`:
```
DEBUG=True
```

This will log much more verbose information helpful for debugging.

## Project Structure

```
jarvis_entry/
├── src/
│   ├── main.py                 # Main bot logic
│   ├── clap_detector.py        # Clap detection
│   ├── speech_processor.py     # Voice input/output
│   ├── llm_handler.py          # Gemini API
│   ├── app_launcher.py         # App control
│   ├── conversation_manager.py # Conversation logic
│   ├── config.py               # Configuration
│   └── logger.py               # Logging
├── launch_agents/
│   └── com.jarvis.agent.plist  # macOS daemon config
├── venv/                       # Virtual environment
├── .env                        # Your config (API keys)
├── requirements.txt            # Dependencies
├── setup.sh                    # Installation script
├── test_jarvis.py              # Test suite
└── README.md                   # Full documentation
```

## Next Steps

1. ✅ All components built and tested
2. 📝 Add your Gemini API key to `.env`
3. 🚀 Run `bash setup.sh` to deploy
4. 👋 Clap your hands to test!
5. 🎉 Enjoy your AI assistant!

## Support & Troubleshooting

For detailed help, see README.md in the project root.

Common issues and solutions are documented there.

---

**Remember**: JARVIS is always listening for claps when running as a background daemon. Enjoy! 🤖
