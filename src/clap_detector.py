"""
Enhanced Clap Detection Module - Using librosa for onset detection and sounddevice for real-time capture
Detect consecutive claps using onset strength (percussive event detection)
"""
import sounddevice as sd
import numpy as np
from scipy import signal
import librosa
import threading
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
    Enhanced clap detector using sounddevice for real-time audio capture
    Analyzes frequency content and energy for reliable activation
    """

    def __init__(self, callback=None):
        """
        Initialize clap detector

        Args:
            callback: Function to call when clap is detected
        """
        self.callback = callback
        self.is_listening = False
        self.listener_thread = None
        self.stream = None

        # Audio buffer for analysis
        self.audio_buffer = np.zeros(SAMPLE_RATE // 2)  # 0.5 seconds buffer
        self.buffer_index = 0

        # Clap detection state
        self.last_clap_time = 0
        self.clap_count = 0
        self.first_clap_time = 0
        self.double_clap_window = 0.8  # seconds between claps for double-clap detection (Iron Man activation)
        self.last_activation_time = 0
        self.activation_cooldown = 3.0  # cooldown after activation to prevent false triggers

        logger.info("Enhanced Clap Detector initialized with sounddevice")

    def start_listening(self):
        """Start listening for claps using sounddevice"""
        if self.is_listening:
            logger.warning("Clap detector already listening")
            return

        try:
            # Create audio stream using sounddevice
            self.stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                blocksize=CHUNK_SIZE,
                callback=self._audio_callback,
                latency='low'
            )

            self.is_listening = True
            self.listener_thread = threading.Thread(
                target=self._listening_loop,
                daemon=True
            )
            self.listener_thread.start()
            logger.info("✅ Clap detector started listening with sounddevice")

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
                self.stream.stop()
                self.stream.close()
            if self.listener_thread:
                self.listener_thread.join(timeout=2)
            logger.info("Clap detector stopped listening")
        except Exception as e:
            logger.error(f"Error stopping clap detector: {e}")

    def _audio_callback(self, indata, frames, time_info, status):
        """
        Audio stream callback - called by sounddevice for each audio chunk
        """
        if status:
            logger.warning(f"Audio stream status: {status}")

        try:
            # Get audio data
            audio_data = indata[:, 0]  # Get first channel

            # Add to rolling buffer
            buffer_len = len(self.audio_buffer)
            frames_to_add = len(audio_data)

            if frames_to_add < buffer_len:
                # Shift buffer and add new data
                self.audio_buffer = np.concatenate([
                    self.audio_buffer[frames_to_add:],
                    audio_data
                ])
            else:
                # Buffer overflow - just use latest data
                self.audio_buffer = audio_data[-buffer_len:]

        except Exception as e:
            logger.debug(f"Error in audio callback: {e}")

    def _listening_loop(self):
        """Main listening loop - runs in separate thread"""
        try:
            self.stream.start()
            logger.debug("Audio stream started")

            while self.is_listening:
                try:
                    time.sleep(0.1)  # Check for claps every 100ms

                    # Analyze buffer for clap pattern
                    if self._detect_clap():
                        current_time = time.time()
                        
                        # Check if we're in activation cooldown
                        time_since_activation = current_time - self.last_activation_time
                        if time_since_activation < self.activation_cooldown:
                            logger.debug(
                                f"Clap during cooldown - ignored "
                                f"({time_since_activation:.1f}s/{self.activation_cooldown}s)"
                            )
                            continue
                        
                        # First clap detected
                        if self.clap_count == 0:
                            self.clap_count = 1
                            self.first_clap_time = current_time
                            logger.info("👏 First clap detected! Waiting for second clap...")
                            print(f"\n👏 FIRST CLAP DETECTED")
                            print(f"⏳ Waiting for second clap (within {self.double_clap_window}s)...\n")
                            time.sleep(0.2)  # Small sleep to avoid re-detection of same clap
                            
                        # Second clap detected within window
                        elif self.clap_count == 1:
                            time_between_claps = current_time - self.first_clap_time
                            
                            if time_between_claps <= self.double_clap_window:
                                # Double clap successful!
                                self.clap_count = 2
                                self.last_activation_time = current_time
                                
                                logger.info(f"👏👏 DOUBLE CLAP DETECTED! ({time_between_claps:.2f}s apart)")
                                print(f"\n{'🔔'*30}")
                                print(f"👏 IRON MAN ACTIVATION 👏")
                                print(f"👏👏 DOUBLE CLAP DETECTED! 👏👏")
                                print(f"🤖 JARVIS STARTING...\n")
                                print(f"{'🔔'*30}\n")
                                
                                if self.callback:
                                    self.callback()
                                
                                # Reset for next activation
                                time.sleep(0.5)
                                self.clap_count = 0
                                
                            else:
                                # Too slow - reset and start counting again
                                logger.debug(
                                    f"Second clap too late ({time_between_claps:.2f}s > {self.double_clap_window}s) - resetting"
                                )
                                self.clap_count = 1
                                self.first_clap_time = current_time
                                print(f"⏱️ Too slow! Second clap detected, but starting new counter...\n")
                                time.sleep(0.2)
                                
                        else:
                            # Reset after successful activation
                            self.clap_count = 0

                except Exception as e:
                    logger.debug(f"Error in listening loop: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error in listening loop: {e}")
        finally:
            if self.stream:
                self.stream.stop()

    def _detect_clap(self):
        """
        Detect clap using librosa onset detection (percussive event detection)
        Much more reliable than basic energy thresholding
        
        Returns:
            True if a clap onset is detected
        """
        if len(self.audio_buffer) == 0:
            return False

        try:
            # Calculate RMS energy first as quick filter
            rms = np.sqrt(np.mean(self.audio_buffer ** 2))
            rms_db = 20 * np.log10(max(rms, 1e-10))

            # Quick threshold check
            if rms_db < CLAP_THRESHOLD:
                return False

            # Use librosa for onset detection (percussive/impulsive sounds)
            # Onset strength detects sudden energy changes (like claps)
            onset_strength = librosa.onset.onset_strength(
                y=self.audio_buffer,
                sr=SAMPLE_RATE,
                hop_length=512,
                fmax=CLAP_FREQUENCY_MAX,
                fmin=CLAP_FREQUENCY_MIN
            )

            # Find onset frames (sudden energy increases)
            onset_frames = librosa.onset.onset_detect(
                onset_strength=onset_strength,
                sr=SAMPLE_RATE,
                hop_length=512,
                units='frames',
                backtrack=True
            )

            # If we have strong onset detection, it's likely a clap
            if len(onset_frames) > 0:
                max_onset_strength = np.max(onset_strength) if len(onset_strength) > 0 else 0
                
                # Verify frequency content in clap range
                fft = np.fft.fft(self.audio_buffer)
                frequencies = np.fft.fftfreq(len(self.audio_buffer), 1 / SAMPLE_RATE)
                magnitude = np.abs(fft)

                freq_mask = (frequencies >= CLAP_FREQUENCY_MIN) & \
                           (frequencies <= CLAP_FREQUENCY_MAX)

                if np.any(freq_mask):
                    clap_energy = np.max(magnitude[freq_mask])
                    total_energy = np.max(magnitude) + 1e-10
                    freq_ratio = clap_energy / total_energy

                    # Clap detected if onset is strong and frequency content matches
                    if freq_ratio > 0.15 and max_onset_strength > 0.1:
                        logger.debug(
                            f"Clap detected: RMS={rms_db:.1f}dB, "
                            f"Onset Strength={max_onset_strength:.2f}, "
                            f"Frequency Ratio={freq_ratio:.2f}"
                        )

                        print(f"\n📊 Audio Analysis (Librosa Onset Detection):")
                        print(f"   Energy (RMS): {rms_db:.1f} dB (threshold: {CLAP_THRESHOLD} dB)")
                        print(f"   Onset Strength: {max_onset_strength:.2f}")
                        print(f"   Frequency Match: {freq_ratio:.1%}")
                        print(f"   Status: ✅ CLAP ONSET DETECTED\n")

                        return True

        except Exception as e:
            logger.debug(f"Error in clap detection: {e}")

        return False

    def cleanup(self):
        """Clean up resources"""
        self.stop_listening()
        if self.stream:
            self.stream.close()
        logger.info("Clap detector cleaned up")


# Demo/testing function
if __name__ == "__main__":
    def on_clap():
        print("\n✅ CLAP DETECTED - Activating JARVIS!\n")

    detector = ClapDetector(callback=on_clap)

    try:
        print("\n" + "="*60)
        print("🎵 CLAP DETECTION TEST")
        print("="*60)
        print("Listening for claps...")
        print("Try clapping loudly and clearly!")
        print("(Press Ctrl+C to stop)\n")

        detector.start_listening()

        # Keep running
        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nStopping...")
    finally:
        detector.cleanup()
