"""
Speech Processing Module - Handles speech-to-text and text-to-speech
"""
import speech_recognition as sr
import subprocess
import threading
import queue
from logger import setup_logger
from config import SPEECH_TIMEOUT, SPEECH_LANGUAGE, VOICE_SPEED

logger = setup_logger(__name__)


class SpeechProcessor:
    """
    Handles speech recognition (microphone to text) and
    speech synthesis (text to voice)
    """

    def __init__(self):
        """Initialize speech processor"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Adjust recognizer sensitivity to ambient noise
        with self.microphone as source:
            try:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                logger.info("Speech processor initialized and calibrated")
            except Exception as e:
                logger.warning(f"Could not calibrate microphone: {e}")

    def listen_for_speech(self, timeout=SPEECH_TIMEOUT):
        """
        Listen for speech input and return as text

        Args:
            timeout: Seconds to listen before timing out

        Returns:
            Recognized text string, or None if no speech detected
        """
        try:
            with self.microphone as source:
                logger.info("Listening for speech input...")

                # Listen for audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=None
                )

                logger.debug("Audio captured, recognizing speech...")

                # Recognize speech using Google Speech Recognition API
                text = self.recognizer.recognize_google(
                    audio,
                    language=SPEECH_LANGUAGE
                )

                logger.info(f"Recognized speech: {text}")
                return text

        except sr.UnknownValueError:
            logger.warning("Could not understand audio (too noisy?)")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return None
        except sr.WaitTimeoutError:
            logger.debug("Listening timeout - no speech detected")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during speech recognition: {e}")
            return None

    def speak(self, text, speed=VOICE_SPEED):
        """
        Speak text using macOS text-to-speech with slow male voice (Alex)

        Args:
            text: Text to speak
            speed: Speech speed (0.5 = slow, 1.0 = normal, 2.0 = fast)
        """
        try:
            if not text or not text.strip():
                logger.warning("Empty text provided to speak function")
                return

            logger.info(f"🔊 SPEAKING: {text}")

            # Use macOS native 'say' command for TTS with male voice Alex
            # Adjust speed by modifying the rate parameter
            # Use Alex voice (male, professional, British-like accent)
            # Default speed 0.7 for slower, more deliberate speech (like JARVIS)
            speed_adjusted = speed if speed else 0.7  # Default to slower speech
            rate = int(150 * speed_adjusted)  # Base rate * speed multiplier (lower = slower)

            cmd = [
                "say",
                "-r", str(rate),
                "-v", "Alex",  # Male voice: Alex (best for JARVIS)
                text
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.debug(f"Speech synthesis completed with Alex voice at rate {rate}")

        except subprocess.CalledProcessError as e:
            logger.error(f"Text-to-speech error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error during text-to-speech: {e}")

    def speak_async(self, text, speed=VOICE_SPEED):
        """
        Speak text asynchronously (non-blocking)

        Args:
            text: Text to speak
            speed: Speech speed
        """
        thread = threading.Thread(target=self.speak, args=(text, speed), daemon=True)
        thread.start()
        return thread

    def listen_and_recognize(self, timeout=SPEECH_TIMEOUT):
        """
        Combined listen and recognize operation

        Args:
            timeout: Seconds to listen

        Returns:
            Recognized text or None
        """
        return self.listen_for_speech(timeout)

    def cleanup(self):
        """Clean up resources"""
        logger.info("Speech processor cleaned up")


# Demo/testing function
if __name__ == "__main__":
    processor = SpeechProcessor()

    try:
        # Test text-to-speech
        print("Testing text-to-speech...")
        processor.speak("Hello! I am Jarvis. How may I assist you?")

        # Test speech-to-text
        print("\nTesting speech-to-text (speak now)...")
        recognized = processor.listen_for_speech(timeout=5)

        if recognized:
            print(f"You said: {recognized}")
            processor.speak(f"You said: {recognized}")
        else:
            print("No speech recognized")

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        processor.cleanup()
