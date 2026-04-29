"""
JARVIS Main Module - Core event loop coordinating all components
"""
import os
import sys
import signal
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables FIRST, before any config imports
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Add src to path for imports
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from logger import setup_logger
from config import SPEECH_TIMEOUT
from clap_detector import ClapDetector
from wake_word_detector import WakeWordDetector
from speech_processor import SpeechProcessor
from llm_handler import LLMHandler
from app_launcher import AppLauncher
from conversation_manager import ConversationManager

logger = setup_logger(__name__)


class JARVIS:
    """
    Main JARVIS Bot Controller - Coordinates all components
    """

    def __init__(self):
        """Initialize JARVIS"""
        logger.info("Initializing JARVIS...")

        try:
            # Initialize components
            self.clap_detector = ClapDetector(callback=self.on_activation)
            self.wake_word_detector = WakeWordDetector(callback=self.on_activation)
            self.speech_processor = SpeechProcessor()
            self.llm_handler = LLMHandler()
            self.app_launcher = AppLauncher()
            self.conversation_manager = ConversationManager(
                self.llm_handler,
                self.app_launcher,
                self.speech_processor
            )

            self.is_running = False
            self.is_in_conversation = False

            logger.info("JARVIS initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize JARVIS: {e}")
            raise

    def on_activation(self):
        """Callback when activated (either clap or wake word) - start conversation"""
        logger.info("🔔 JARVIS activated - starting conversation")

        if self.is_in_conversation:
            logger.debug("Already in conversation, ignoring activation")
            return

        try:
            self.is_in_conversation = True

            # Start conversation
            self.conversation_manager.start_conversation()

            # Listen for user input
            self.listen_for_commands()

        except Exception as e:
            logger.error(f"Error in activation callback: {e}")
        finally:
            self.is_in_conversation = False

    def on_clap_detected(self):
        """Callback when clap is detected - start conversation"""
        logger.info("🔔 Clap detected - activating JARVIS")
        self.on_activation()

    def listen_for_commands(self):
        """Listen for user voice commands"""
        try:
            # Listen for speech input
            user_input = self.speech_processor.listen_for_speech(timeout=SPEECH_TIMEOUT)

            if user_input:
                # Process the input
                self.conversation_manager.process_user_input(user_input)

                # Continue conversation if user wants more
                self.multi_turn_conversation()

        except Exception as e:
            logger.error(f"Error listening for commands: {e}")

    def multi_turn_conversation(self):
        """Handle multiple turns of conversation"""
        try:
            while self.is_in_conversation and not self.conversation_manager.is_idle():
                # Listen for follow-up input
                user_input = self.speech_processor.listen_for_speech(timeout=SPEECH_TIMEOUT // 2)

                if user_input:
                    self.conversation_manager.process_user_input(user_input)
                else:
                    # No input detected - end conversation
                    self.conversation_manager.end_conversation()
                    break

        except Exception as e:
            logger.error(f"Error in multi-turn conversation: {e}")
        finally:
            self.is_in_conversation = False

    def start(self):
        """Start JARVIS background service"""
        logger.info("Starting JARVIS background service...")

        if self.is_running:
            logger.warning("JARVIS is already running")
            return

        try:
            self.is_running = True

            # Start both clap detection and wake word detection
            self.clap_detector.start_listening()
            self.wake_word_detector.start_listening()

            logger.info("✓ JARVIS is active and listening...")
            logger.info("👋 CLAP YOUR HANDS to activate JARVIS!")
            logger.info("(Press Ctrl+C to exit)")

            # Keep running
            while self.is_running:
                import time
                time.sleep(0.5)

        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        except Exception as e:
            logger.error(f"Error in JARVIS main loop: {e}")
        finally:
            self.stop()

    def stop(self):
        """Stop JARVIS service"""
        logger.info("Stopping JARVIS...")

        self.is_running = False

        if self.is_in_conversation:
            self.conversation_manager.end_conversation()

        # Cleanup components
        try:
            self.clap_detector.cleanup()
            self.wake_word_detector.cleanup()
            self.speech_processor.cleanup()
            self.llm_handler.cleanup()
            self.app_launcher.cleanup()
            self.conversation_manager.cleanup()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

        logger.info("JARVIS stopped")

    def signal_handler(self, signum, frame):
        """Handle system signals"""
        logger.info(f"Received signal {signum}")
        self.stop()
        sys.exit(0)


def main():
    """Main entry point"""
    # Environment variables are already loaded at module level
    # Create JARVIS instance
    try:
        jarvis = JARVIS()

        # Setup signal handlers
        signal.signal(signal.SIGINT, jarvis.signal_handler)
        signal.signal(signal.SIGTERM, jarvis.signal_handler)

        # Start JARVIS
        jarvis.start()

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
