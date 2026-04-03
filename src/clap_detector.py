"""
Clap Detection Module - Detects handclaps to activate JARVIS
"""
import pyaudio
import threading
import numpy as np
from collections import deque
import time
from logger import setup_logger
from config import (
    SAMPLE_RATE, CHUNK_SIZE, CLAP_THRESHOLD,
    CLAP_DURATION_MIN, CLAP_DURATION_MAX,
    CLAP_FREQUENCY_MIN, CLAP_FREQUENCY_MAX
)

logger = setup_logger(__name__)


class ClapDetector:
    """
    Detects handclaps by analyzing audio for sudden peaks
    """

    def __init__(self, callback=None):
        """
        Initialize clap detector

        Args:
            callback: Function to call when clap is detected
        """
        self.callback = callback
        self.is_listening = False
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.listener_thread = None
        self.audio_buffer = deque(maxlen=SAMPLE_RATE // CHUNK_SIZE * 2)  # 2 seconds buffer

    def start_listening(self):
        """Start listening for claps"""
        if self.is_listening:
            logger.warning("Clap detector already listening")
            return

        try:
            # Get default microphone device
            self.stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE,
                start=False
            )

            self.is_listening = True
            self.listener_thread = threading.Thread(
                target=self._listening_loop,
                daemon=True
            )
            self.listener_thread.start()
            logger.info("Clap detector started listening")

        except Exception as e:
            logger.error(f"Failed to start clap detector: {e}")
            self.is_listening = False

    def stop_listening(self):
        """Stop listening for claps"""
        if not self.is_listening:
            return

        try:
            self.is_listening = False
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.listener_thread:
                self.listener_thread.join(timeout=2)
            logger.info("Clap detector stopped listening")
        except Exception as e:
            logger.error(f"Error stopping clap detector: {e}")

    def _listening_loop(self):
        """Main listening loop - runs in separate thread"""
        try:
            self.stream.start_stream()
            logger.debug("Audio stream started")

            while self.is_listening:
                try:
                    data = self.stream.read(CHUNK_SIZE, exception_on_overflow=False)
                    audio_data = np.frombuffer(data, dtype=np.float32)

                    # Store in buffer
                    self.audio_buffer.append(audio_data)

                    # Check for clap
                    if self._detect_clap():
                        logger.info("Clap detected!")
                        if self.callback:
                            self.callback()

                except Exception as e:
                    logger.debug(f"Error reading audio frame: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error in listening loop: {e}")
        finally:
            if self.stream:
                self.stream.stop_stream()

    def _detect_clap(self):
        """
        Detect if a clap occurred in the audio buffer
        Returns True if clap pattern detected
        """
        if len(self.audio_buffer) < 3:
            return False

        # Get recent audio frames
        recent_frames = list(self.audio_buffer)[-3:]
        audio_chunk = np.concatenate(recent_frames)

        # Calculate RMS (root mean square) - measure of loudness
        rms = np.sqrt(np.mean(audio_chunk ** 2))
        rms_db = 20 * np.log10(max(rms, 1e-10))

        # Check if above threshold
        if rms_db < CLAP_THRESHOLD:
            return False

        # Analyze frequency content to confirm it's a clap
        # (claps have energy in specific frequency ranges)
        try:
            fft = np.fft.fft(audio_chunk)
            frequencies = np.fft.fftfreq(len(audio_chunk), 1/SAMPLE_RATE)
            magnitude = np.abs(fft)

            # Find energy in clap frequency range
            clap_freq_mask = (frequencies >= CLAP_FREQUENCY_MIN) & \
                            (frequencies <= CLAP_FREQUENCY_MAX)
            clap_energy = np.max(magnitude[clap_freq_mask])
            total_energy = np.max(magnitude)

            # Clap should have significant energy in expected frequency range
            if clap_energy > total_energy * 0.3:  # At least 30% of energy in clap range
                logger.debug(f"Clap detected: RMS={rms_db:.1f}dB, Clap Energy Ratio={clap_energy/total_energy:.2f}")
                return True

        except Exception as e:
            logger.debug(f"Error in frequency analysis: {e}")

        return False

    def cleanup(self):
        """Clean up resources"""
        self.stop_listening()
        if self.stream:
            self.stream.close()
        self.audio.terminate()
        logger.info("Clap detector cleaned up")


# Demo/testing function
if __name__ == "__main__":
    def on_clap():
        print("\n🔔 CLAP DETECTED! Activating JARVIS...\n")

    detector = ClapDetector(callback=on_clap)

    try:
        print("Starting clap detection... (Clap to trigger)")
        detector.start_listening()

        # Run for testing
        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        detector.cleanup()
