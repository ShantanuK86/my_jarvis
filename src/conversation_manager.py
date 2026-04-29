"""
Conversation Manager - Manages conversation state and routing logic
"""
from datetime import datetime
from logger import setup_logger
from config import IDLE_TIMEOUT

logger = setup_logger(__name__)


class ConversationManager:
    """
    Manages conversation state and routes user inputs to appropriate handlers
    """

    def __init__(self, llm_handler, app_launcher, speech_processor):
        """
        Initialize conversation manager

        Args:
            llm_handler: LLM handler instance
            app_launcher: App launcher instance
            speech_processor: Speech processor instance
        """
        self.llm_handler = llm_handler
        self.app_launcher = app_launcher
        self.speech_processor = speech_processor
        self.is_active = False
        self.is_spotify_playing = False
        self.last_interaction_time = None

        logger.info("Conversation Manager initialized")

    def start_conversation(self):
        """Start a new conversation session"""
        import threading

        self.is_active = True
        self.last_interaction_time = datetime.now()

        # Welcome message
        welcome_msg = f"Good evening, Sir. The time is {self._get_time()}. How may I assist you?"

        # Show prominently
        print(f"\n{'🔔'*30}")
        print(f"\n🤖 JARVIS ACTIVATED\n")
        print(f"🎵 Opening Spotify...")
        print(f"💻 Opening VSCode...")
        print(f"🎵 Playing Iron Man Theme...\n")
        print(f"🤖 JARVIS: {welcome_msg}\n")
        print(f"{'🔔'*30}\n")
        logger.info(f"Starting conversation: {welcome_msg}")

        # Open Spotify, VSCode and play Iron Man in background (non-blocking)
        def open_apps_background():
            try:
                # Open VSCode
                print(f"💻 Launching VSCode...")
                self.app_launcher.launch_app("vscode")
                print(f"✅ VSCode opened!\n")
            except Exception as e:
                logger.error(f"Error opening VSCode: {e}")
            
            try:
                # Open Spotify and play Iron Man
                print(f"🎵 Launching Spotify with Iron Man theme...")
                self.app_launcher.open_spotify_and_play(
                    song_name="Iron Man Theme",
                    artist="Black Sabbath"
                )
                self.is_spotify_playing = True
                print(f"✅ Spotify opened - Iron Man playing!\n")
            except Exception as e:
                logger.error(f"Error opening Spotify: {e}")

        # Start apps in background thread
        apps_thread = threading.Thread(target=open_apps_background, daemon=True)
        apps_thread.start()

        # Speak welcome message with male voice (Alex)
        self.speech_processor.speak(welcome_msg)

        return welcome_msg

    def process_user_input(self, user_input):
        """
        Process user input and route to appropriate handler

        Args:
            user_input: User's text input

        Returns:
            Response text
        """
        if not user_input:
            return None

        self.last_interaction_time = datetime.now()

        # Show what user said prominently
        print(f"\n{'='*60}")
        print(f"👤 YOU SAID: \"{user_input}\"")
        print(f"{'='*60}\n")
        logger.info(f"Processing user input: {user_input}")

        # First check if it's a command
        command_type, command_args = self.llm_handler.extract_command(user_input)

        if command_type == "spotify_control":
            return self._handle_spotify_control(command_args)
        elif command_type == "spotify_search":
            return self._handle_spotify_search(command_args)
        elif command_type == "launch_app":
            return self._handle_app_launch(command_args)
        elif command_type == "system_control":
            return self._handle_system_control(command_args)

        # Otherwise, process as general conversation
        return self._handle_conversation(user_input)

    def _handle_app_launch(self, app_name):
        """Handle application launch command"""
        logger.info(f"Launching app: {app_name}")

        success = self.app_launcher.launch_app(app_name)

        if success:
            response = f"Opening {app_name} for you."
            print(f"\n{'='*60}")
            print(f"🤖 JARVIS: {response}")
            print(f"✅ Launching: {app_name}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.info(f"Successfully launched: {app_name}")
            return response
        else:
            response = f"I couldn't find or open {app_name}."
            print(f"\n{'='*60}")
            print(f"🤖 JARVIS: {response}")
            print(f"❌ Failed to launch: {app_name}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.warning(f"Failed to launch: {app_name}")
            return response

    def _handle_system_control(self, command):
        """Handle system control command"""
        logger.info(f"Executing system control: {command}")

        success = self.app_launcher.execute_system_command(command)

        if success:
            response = f"Adjusting system settings."
            print(f"\n{'='*60}")
            print(f"🤖 JARVIS: {response}")
            print(f"✅ Executed: {command}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.info(f"Successfully executed: {command}")
            return response
        else:
            response = "I couldn't execute that command."
            print(f"\n{'='*60}")
            print(f"🤖 JARVIS: {response}")
            print(f"❌ Failed to execute: {command}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.warning(f"Failed to execute: {command}")
            return response

    def _handle_spotify_control(self, spotify_command):
        """Handle Spotify control commands (play, pause, next, previous)"""
        logger.info(f"Executing Spotify control: {spotify_command}")

        command_map = {
            "spotify_play": (self.app_launcher.spotify_play, "🎵 Playing music"),
            "spotify_pause": (self.app_launcher.spotify_pause, "🎵 Pausing music"),
            "spotify_next": (self.app_launcher.spotify_next, "⏭️ Skipping to next track"),
            "spotify_previous": (self.app_launcher.spotify_previous, "⏮️ Going to previous track"),
        }

        if spotify_command in command_map:
            func, message = command_map[spotify_command]
            success = func()
            
            response_msg = message.replace("🎵", "").replace("⏭️", "").replace("⏮️", "").strip()
            
            if success:
                print(f"\n{'='*60}")
                print(f"{message}")
                print(f"{'='*60}\n")
                self.speech_processor.speak_async(response_msg)
                logger.info(f"Spotify command executed: {spotify_command}")
                return response_msg
            else:
                response = "Couldn't control Spotify. Make sure it's running."
                print(f"\n{'='*60}")
                print(f"🤖 JARVIS: {response}")
                print(f"❌ Failed: {spotify_command}")
                print(f"{'='*60}\n")
                self.speech_processor.speak_async(response)
                return response
        else:
            response = "Unknown Spotify command."
            logger.warning(f"Unknown Spotify command: {spotify_command}")
            return response

    def _handle_spotify_search(self, song_query):
        """Handle Spotify song search and play"""
        logger.info(f"Searching Spotify for: {song_query}")

        success = self.app_launcher.spotify_search_and_play(song_query)

        if success:
            response = f"Now playing {song_query}."
            print(f"\n{'='*60}")
            print(f"🎵 Playing: {song_query}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.info(f"Successfully playing: {song_query}")
            return response
        else:
            response = f"I couldn't find or play {song_query} on Spotify."
            print(f"\n{'='*60}")
            print(f"🤖 JARVIS: {response}")
            print(f"❌ Failed to play: {song_query}")
            print(f"{'='*60}\n")
            self.speech_processor.speak_async(response)
            logger.warning(f"Failed to play: {song_query}")
            return response

    def _handle_conversation(self, user_input):
        """Handle general conversation"""
        logger.info("Handling as general conversation")

        # Get LLM response
        response = self.llm_handler.generate_response(user_input)

        # Show response prominently
        print(f"\n{'='*60}")
        print(f"🤖 JARVIS: {response}")
        print(f"{'='*60}\n")

        # Speak response asynchronously
        self.speech_processor.speak_async(response)

        return response

    def handle_time_request(self):
        """Handle time request"""
        time_str = self._get_time()
        response = f"The time is {time_str}."

        self.speech_processor.speak_async(response)
        return response

    def end_conversation(self):
        """End the conversation session"""
        self.is_active = False
        farewell = "Powering down, Sir."

        logger.info("Ending conversation")
        self.speech_processor.speak(farewell)

        return farewell

    def is_idle(self):
        """Check if conversation has been idle too long"""
        if not self.is_active or not self.last_interaction_time:
            return False

        elapsed = (datetime.now() - self.last_interaction_time).total_seconds()
        return elapsed > IDLE_TIMEOUT

    @staticmethod
    def _get_time():
        """Get current time as formatted string"""
        now = datetime.now()
        return now.strftime("%I:%M %p")  # e.g., "03:45 PM"

    def cleanup(self):
        """Clean up resources"""
        logger.info("Conversation Manager cleaned up")


# Demo/testing function
if __name__ == "__main__":
    print("Conversation Manager module loaded")
    print("Use with main.py for full integration")
