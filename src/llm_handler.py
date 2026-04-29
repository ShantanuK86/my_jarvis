"""
LLM Handler Module - Interfaces with Google Gemini API
"""
import google.generativeai as genai
from datetime import datetime
from logger import setup_logger
from config import (
    GEMINI_API_KEY, LLM_MODEL, LLM_TEMPERATURE,
    LLM_MAX_OUTPUT_TOKENS, JARVIS_SYSTEM_PROMPT, MAX_CONVERSATION_HISTORY
)

logger = setup_logger(__name__)


class LLMHandler:
    """
    Handles interactions with Google Gemini API
    Maintains conversation history and context
    """

    def __init__(self):
        """Initialize LLM handler with Gemini API"""
        if not GEMINI_API_KEY:
            logger.error("GEMINI_API_KEY not set in environment")
            raise ValueError("GEMINI_API_KEY environment variable is required")

        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)

        # Get the model
        self.model = genai.GenerativeModel(LLM_MODEL)
        self.conversation_history = []
        self.chat_session = None

        logger.info(f"LLM Handler initialized with model: {LLM_MODEL}")

    def generate_response(self, user_message):
        """
        Generate a response to user message using Gemini API

        Args:
            user_message: User's input text

        Returns:
            AI response text
        """
        try:
            logger.debug(f"Generating response for: {user_message}")

            # Add context about current time
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            context = f"Current time: {current_time}"

            # Create system message with time context
            system_message = f"{JARVIS_SYSTEM_PROMPT}\n\n{context}"

            # Build conversation with history
            self.conversation_history.append({
                "role": "user",
                "parts": [user_message]
            })

            # Keep only recent history to avoid token limits
            if len(self.conversation_history) > MAX_CONVERSATION_HISTORY:
                self.conversation_history = self.conversation_history[-MAX_CONVERSATION_HISTORY:]

            # Generate response using chat
            full_history = [{"role": "user", "parts": [system_message]}] + self.conversation_history

            response = self.model.generate_content(
                contents=full_history,
                generation_config=genai.types.GenerationConfig(
                    temperature=LLM_TEMPERATURE,
                    max_output_tokens=LLM_MAX_OUTPUT_TOKENS,
                ),
                safety_settings=None
            )

            # Extract response text
            response_text = response.text.strip()

            # Add response to history
            self.conversation_history.append({
                "role": "model",
                "parts": [response_text]
            })

            logger.debug(f"Generated response: {response_text[:100]}...")
            return response_text

        except Exception as e:
            logger.error(f"Error generating response with Gemini API: {e}")
            return "I apologize, but I'm unable to process that request at the moment."

    def simple_response(self, user_message):
        """
        Generate a simple response without conversation history

        Args:
            user_message: User's input

        Returns:
            Response text
        """
        try:
            response = self.model.generate_content(
                user_message,
                generation_config=genai.types.GenerationConfig(
                    temperature=LLM_TEMPERATURE,
                    max_output_tokens=LLM_MAX_OUTPUT_TOKENS,
                ),
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error in simple response: {e}")
            return "I'm unable to respond at the moment."

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")

    def extract_command(self, user_message):
        """
        Extract if user is asking for system commands

        Args:
            user_message: User input text

        Returns:
            Tuple of (command_type, command_args) or (None, None)
        """
        message_lower = user_message.lower()

        # Spotify control commands (highest priority)
        spotify_commands = {
            "spotify_play": ["play", "play music", "play the music", "resume"],
            "spotify_pause": ["pause", "stop", "stop music", "stop the music"],
            "spotify_next": ["next", "skip", "next track", "next song"],
            "spotify_previous": ["previous", "back", "previous track", "last track", "rewind"],
        }

        for command, keywords in spotify_commands.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return ("spotify_control", command)

        # Spotify search and play (e.g., "play bohemian rhapsody")
        if "play " in message_lower or "play " in message_lower:
            # Extract the song/artist name after "play"
            try:
                if "play " in message_lower:
                    song_part = message_lower.split("play ", 1)[1].strip()
                    if song_part and len(song_part) > 2:
                        return ("spotify_search", song_part)
            except:
                pass

        # App launch commands
        app_commands = {
            "spotify": ["spotify", "open spotify", "open music"],
            "vscode": ["vscode", "code", "open code"],
            "browser": ["browser", "open browser", "chrome"],
            "terminal": ["terminal", "open terminal", "command line"],
            "mail": ["mail", "email", "open mail"],
            "calendar": ["calendar", "open calendar"],
        }

        for app, keywords in app_commands.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return ("launch_app", app)

        # System command patterns
        system_commands = {
            "volume_up": ["volume up", "increase volume", "louder"],
            "volume_down": ["volume down", "decrease volume", "quieter"],
            "volume_mute": ["mute", "silence"],
            "brightness_up": ["brightness up", "brighter"],
            "brightness_down": ["brightness down", "darker"],
            "lock_screen": ["lock", "lock screen", "lock mac"],
            "sleep": ["sleep", "go to sleep", "put mac to sleep"],
        }

        for command, keywords in system_commands.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return ("system_control", command)

        # No command detected
        return (None, None)

    def cleanup(self):
        """Clean up resources"""
        logger.info("LLM Handler cleaned up")


# Demo/testing function
if __name__ == "__main__":
    try:
        handler = LLMHandler()

        print("Testing LLM Handler...")
        print("\n1. Testing simple response:")
        response = handler.simple_response("What is Python?")
        print(f"Response: {response[:200]}...")

        print("\n2. Testing conversation:")
        msg1 = "Tell me about artificial intelligence"
        response1 = handler.generate_response(msg1)
        print(f"User: {msg1}")
        print(f"JARVIS: {response1[:200]}...")

        msg2 = "Can you give me more details?"
        response2 = handler.generate_response(msg2)
        print(f"\nUser: {msg2}")
        print(f"JARVIS: {response2[:200]}...")

        print("\n3. Testing command extraction:")
        commands = [
            "Open Spotify",
            "Increase volume",
            "What time is it?"
        ]
        for cmd in commands:
            cmd_type, cmd_args = handler.extract_command(cmd)
            print(f"'{cmd}' -> Type: {cmd_type}, Args: {cmd_args}")

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        handler.cleanup()
