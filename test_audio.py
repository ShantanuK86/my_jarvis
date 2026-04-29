#!/usr/bin/env python3
"""
JARVIS Clap Detection Test - Real-time audio analysis and clap detection
Shows terminal output of what's being detected
"""
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

import sounddevice as sd
import numpy as np
import time
from logger import setup_logger
from config import SAMPLE_RATE, CLAP_THRESHOLD

logger = setup_logger(__name__)


def show_audio_levels():
    """
    Real-time audio level monitoring - shows what the mic is hearing
    """
    print("\n" + "="*70)
    print("🎤 REAL-TIME AUDIO LEVEL MONITOR")
    print("="*70)
    print(f"Sample Rate: {SAMPLE_RATE} Hz")
    print(f"Clap Threshold: {CLAP_THRESHOLD} dB")
    print("\nListening to microphone input... (Clap to test)")
    print("="*70 + "\n")

    def audio_callback(indata, frames, time_info, status):
        """Show real-time audio levels"""
        if status:
            print(f"⚠️  Audio Status: {status}")
            return

        audio_data = indata[:, 0]
        rms = np.sqrt(np.mean(audio_data ** 2))
        rms_db = 20 * np.log10(max(rms, 1e-10))

        # Create visual bar graph
        bar_length = int((rms_db + 80) / 2)  # Scale -80dB to 0dB
        bar_length = max(0, min(bar_length, 40))

        # Color coding
        if rms_db > CLAP_THRESHOLD:
            status_color = "🔴"
            status_text = "LOUD (Clap detected!)"
        elif rms_db > CLAP_THRESHOLD - 10:
            status_color = "🟡"
            status_text = "Medium (getting closer)"
        else:
            status_color = "🟢"
            status_text = "Quiet"

        bar = "█" * bar_length + "░" * (40 - bar_length)
        print(f"\r{status_color} [{bar}] {rms_db:6.1f}dB - {status_text}", end="", flush=True)

    print("Press Ctrl+C to stop\n")

    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            blocksize=2048,
            callback=audio_callback,
            latency='low'
        ):
            while True:
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\n✅ Audio level monitoring stopped\n")


def test_clap_detection():
    """
    Test clap detection with detailed output
    """
    from clap_detector import ClapDetector

    print("\n" + "="*70)
    print("🔔 JARVIS CLAP DETECTION TEST")
    print("="*70)
    print("\nInstructions:")
    print("1. Clap your hands LOUDLY and CLEARLY")
    print("2. Watch the terminal for detection confirmation")
    print("3. The bot should respond: 'Good evening, Sir...'")
    print("4. Continue with voice commands\n")
    print("="*70 + "\n")

    clap_count = [0]  # Using list to allow modification in nested function

    def on_clap_detected():
        clap_count[0] += 1
        print(f"\n{'🔔'*35}")
        print(f"✅ CLAP #{clap_count[0]} DETECTED!")
        print(f"{'🔔'*35}\n")

    detector = ClapDetector(callback=on_clap_detected)

    try:
        print("Starting clap detector...")
        print("👂 Listening for claps...\n")

        detector.start_listening()

        # Run for 60 seconds or until interrupted
        for i in range(600):  # 60 seconds
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\n✓ Clap detection test stopped")
        print(f"Total claps detected: {clap_count[0]}")
    finally:
        detector.cleanup()


def test_full_jarvis():
    """
    Test full JARVIS with clap activation
    """
    from main import JARVIS

    print("\n" + "="*70)
    print("🤖 JARVIS FULL TEST - CLAP ACTIVATION")
    print("="*70)
    print("\nFull JARVIS Bot Running:")
    print("1. Clap your hands to activate")
    print("2. Say a command: 'Open Spotify', 'What time is it?', etc.")
    print("3. JARVIS will respond with slow male voice (Alex)")
    print("4. Spotify will open with Iron Man theme playing\n")
    print("="*70 + "\n")

    try:
        jarvis = JARVIS()
        print("✅ JARVIS initialized")
        print("👋 CLAP YOUR HANDS TO ACTIVATE!\n")

        jarvis.start()

    except KeyboardInterrupt:
        print("\n\n✓ JARVIS stopped")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"JARVIS error: {e}")


def main():
    """Main menu"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "🎤 JARVIS AUDIO & CLAP DETECTION TEST SUITE".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    print("\nChoose a test option:\n")
    print("1️⃣  Audio Level Monitor (see microphone input in real-time)")
    print("2️⃣  Clap Detection Test (test clap recognition)")
    print("3️⃣  Full JARVIS Test (clap + activate + respond)")
    print("4️⃣  Exit\n")

    choice = input("Enter choice (1-4): ").strip()

    if choice == "1":
        show_audio_levels()
        main()
    elif choice == "2":
        test_clap_detection()
        main()
    elif choice == "3":
        test_full_jarvis()
    elif choice == "4":
        print("\n👋 Goodbye!\n")
        sys.exit(0)
    else:
        print("\n❌ Invalid choice. Please try again.\n")
        main()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Test interrupted by user\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        logger.error(f"Test error: {e}")
        sys.exit(1)
