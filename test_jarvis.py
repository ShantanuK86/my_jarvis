#!/usr/bin/env python3
"""
JARVIS Test Suite - Test individual components
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Load environment variables
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

from logger import setup_logger
from config import *

logger = setup_logger(__name__)


def test_imports():
    """Test all module imports"""
    print("\n" + "="*50)
    print("Testing Module Imports")
    print("="*50)

    try:
        print("  ✓ config imported")

        from clap_detector import ClapDetector
        print("  ✓ clap_detector imported")

        from speech_processor import SpeechProcessor
        print("  ✓ speech_processor imported")

        from llm_handler import LLMHandler
        print("  ✓ llm_handler imported")

        from app_launcher import AppLauncher
        print("  ✓ app_launcher imported")

        from conversation_manager import ConversationManager
        print("  ✓ conversation_manager imported")

        from main import JARVIS
        print("  ✓ main (JARVIS) imported")

        print("\n✓ All modules imported successfully!")
        return True

    except Exception as e:
        logger.error(f"Import failed: {e}")
        print(f"\n✗ Import failed: {e}")
        return False


def test_config():
    """Test configuration"""
    print("\n" + "="*50)
    print("Testing Configuration")
    print("="*50)

    print(f"  Project Root: {PROJECT_ROOT}")
    print(f"  Logs Directory: {LOGS_DIR}")
    print(f"  Sample Rate: {SAMPLE_RATE} Hz")
    print(f"  Clap Threshold: {CLAP_THRESHOLD} dB")
    print(f"  Gemini API Key: {'✓ Set' if GEMINI_API_KEY else '✗ NOT SET'}")
    print(f"  LLM Model: {LLM_MODEL}")

    if not GEMINI_API_KEY:
        print("\n⚠ WARNING: GEMINI_API_KEY not set!")
        print("  Please set it in .env file or environment variable")
        return False

    return True


def test_app_launcher():
    """Test app launcher"""
    print("\n" + "="*50)
    print("Testing App Launcher")
    print("="*50)

    from app_launcher import AppLauncher

    available = AppLauncher.get_available_apps()
    print(f"\n  Available Applications: {len(available)}")
    for app in available:
        print(f"    - {app}")

    commands = AppLauncher.get_available_commands()
    print(f"\n  Available System Commands: {len(commands)}")
    for cmd in commands[:5]:
        print(f"    - {cmd}")

    return True


def test_speech_processor():
    """Test speech processor (basic)"""
    print("\n" + "="*50)
    print("Testing Speech Processor")
    print("="*50)

    try:
        from speech_processor import SpeechProcessor
        processor = SpeechProcessor()
        print("  ✓ Speech Processor initialized")
        print("  Available features:")
        print("    - listen_for_speech()")
        print("    - speak()")
        print("    - speak_async()")
        return True
    except Exception as e:
        logger.error(f"Speech processor test failed: {e}")
        print(f"  ✗ Failed: {e}")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔════════════════════════════════════════════════════╗")
    print("║         JARVIS Component Test Suite               ║")
    print("╚════════════════════════════════════════════════════╝")

    results = {
        "Imports": test_imports(),
        "Configuration": test_config(),
        "App Launcher": test_app_launcher(),
        "Speech Processor": test_speech_processor(),
    }

    # Summary
    print("\n" + "="*50)
    print("Test Summary")
    print("="*50)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"  {test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n✓ All tests passed! JARVIS is ready to deploy.")
        print("\nNext steps:")
        print("  1. Create .env file with your Gemini API key")
        print("  2. Run: bash setup.sh")
        print("  3. Clap your hands to test!")
        return 0
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
