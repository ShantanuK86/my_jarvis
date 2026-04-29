"""
Wake Word Detector - Listen for voice activation words like "Hello" or "Hey JARVIS"
Alternative/complement to clap detection for easier testing and voice activation
"""
import speech_recognition as sr
import threading
import time
from logger import setup_logger

logger = setup_logger(__name__)


class WakeWordDetector:
    """
    Detects voice wake words like "hello", "hey jarvis", "jarvis" to activate bot
    Much more reliable than clap detection for testing
    """

    def __init__(self, callback=None):
        """
        Initialize wake word detector

        Args:
            callback: Function to call when wake word is detected
        """
        self.callback = callback
        self.is_listening = False
        self.listener_thread = None
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Wake word activation - primary and secondary
        self.primary_wake_word = "wake up"  # Single activation phrase
        
        # Secondary wake words for variety
        self.secondary_wake_words = [
            "hello",
            "hey jarvis",
            "jarvis",
            "hello jarvis",
            "hey",
            "activate"
        ]

        logger.info("Wake Word Detector initialized - Primary: 'wake up' (single), Secondary: hello/jarvis variants")

    def start_listening(self):
        """Start listening for wake words"""
        if self.is_listening:
            logger.warning("Wake word detector already listening")
            return

        try:
            self.is_listening = True
            self.listener_thread = threading.Thread(
                target=self._listening_loop,
                daemon=True
            )
            self.listener_thread.start()
            logger.info("Wake word detector started listening")

        except Exception as e:
            logger.error(f"Failed to start wake word detector: {e}")
            self.is_listening = False

    def stop_listening(self):
        """Stop listening for wake words"""
        if not self.is_listening:
            return

        try:
            self.is_listening = False
            if self.listener_thread:
                self.listener_thread.join(timeout=2)
            logger.info("Wake word detector stopped listening")
        except Exception as e:
            logger.error(f"Error stopping wake word detector: {e}")

    def _listening_loop(self):
        """Main listening loop - runs in separate thread"""
        try:
            logger.info("Starting wake word listening loop...")

            with self.microphone as source:
                # Calibrate for ambient noise once
                try:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    logger.info("Microphone calibrated for ambient noise")
                except Exception as e:
                    logger.warning(f"Could not calibrate microphone: {e}")

            while self.is_listening:
                try:
                    with self.microphone as source:
                        logger.debug("Listening for wake words...")

                        # Listen for audio (timeout=1 for continuous listening)
                        try:
                            audio = self.recognizer.listen(
                                source,
                                timeout=1,
                                phrase_time_limit=5
                            )
                        except sr.WaitTimeoutError:
                            # No audio detected, keep listening
                            continue

                        # Try to recognize speech
                        try:
                            text = self.recognizer.recognize_google(audio)
                            text_lower = text.lower().strip()

                            # Show what was heard prominently
                            print(f"\n{'='*60}")
                            print(f"🎙️  HEARD: \"{text}\"")
                            print(f"{'='*60}\n")
                            logger.info(f"🎙️ Recognized: '{text}'")

                            # PRIMARY ACTIVATION: Check for "wake up" (single activation)
                            if "wake up" in text_lower:
                                print(f"\n{'🔔'*20}")
                                print(f"✅ 'WAKE UP' DETECTED!")
                                print(f"🤖 JARVIS ACTIVATING...\n")
                                print(f"{'🔔'*20}\n")
                                logger.info(f"'wake up' detected - ACTIVATING JARVIS!")
                                if self.callback:
                                    self.callback()
                                # Reset counter for next activation
                                self.activation_count = 0
                                time.sleep(0.5)
                            
                            # SECONDARY ACTIVATION: Single command words as backup
                            else:
                                for wake_word in self.secondary_wake_words:
                                    if wake_word in text_lower:
                                        print(f"\n{'🔔'*20}")
                                        print(f"✅ SECONDARY WAKE WORD DETECTED: '{wake_word}'")
                                        print(f"{'🔔'*20}\n")
                                        logger.info(f"🎙️ Secondary wake word detected: '{wake_word}' in '{text}'")
                                        if self.callback:
                                            self.callback()
                                        # Don't process multiple wake words in one phrase
                                        self.activation_count = 0
                                        break

                        except sr.UnknownValueError:
                            print(f"❌ Could not understand audio (too quiet or unclear)")
                            logger.debug("Could not understand audio")
                            continue
                        except sr.RequestError as e:
                            logger.warning(f"Speech recognition service error: {e}")
                            continue

                except Exception as e:
                    logger.debug(f"Error in wake word loop: {e}")
                    continue

        except Exception as e:
            logger.error(f"Fatal error in wake word listening loop: {e}")
        finally:
            logger.info("Wake word listening loop ended")

    def cleanup(self):
        """Clean up resources"""
        self.stop_listening()
        logger.info("Wake word detector cleaned up")


# Demo/testing function
if __name__ == "__main__":
    def on_wake_word():
        print("\n🎙️ WAKE WORD DETECTED! Activating JARVIS...\n")

    detector = WakeWordDetector(callback=on_wake_word)

    try:
        print("Starting wake word detection...")
        print("Say: 'Hello', 'Hey JARVIS', 'Jarvis', or 'Activate'")
        print("(Press Ctrl+C to stop)\n")

        detector.start_listening()

        # Keep running
        import time
        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        detector.cleanup()
