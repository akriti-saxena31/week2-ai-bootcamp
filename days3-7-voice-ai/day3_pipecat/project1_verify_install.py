"""
Day 3 — Project 1: Verify Pipecat Installation
-------------------------------------------------
Checks that Pipecat and all required services are installed correctly.
Run this first to make sure everything is set up before building the voice bot.

Usage:
    python project1_verify_install.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()


def check_import(module_name: str, display_name: str = None) -> bool:
    """Try importing a module and report success/failure."""
    name = display_name or module_name
    try:
        __import__(module_name)
        print(f"  ✅ {name}")
        return True
    except ImportError as e:
        print(f"  ❌ {name} — {e}")
        return False


def check_env(key: str) -> bool:
    """Check if an environment variable is set."""
    val = os.getenv(key)
    if val and not val.startswith("your-") and not val.startswith("sk-your"):
        print(f"  ✅ {key} = {val[:8]}...")
        return True
    else:
        print(f"  ❌ {key} — not set or still placeholder")
        return False


def main():
    print("=" * 60)
    print("  Day 3: Verify Pipecat Installation")
    print("=" * 60)

    all_ok = True

    # Check core imports
    print("\n📦 Core packages:")
    all_ok &= check_import("openai", "openai")
    all_ok &= check_import("dotenv", "python-dotenv")
    all_ok &= check_import("numpy", "numpy")

    # Check audio
    print("\n🎵 Audio packages:")
    all_ok &= check_import("sounddevice", "sounddevice")
    all_ok &= check_import("soundfile", "soundfile")
    all_ok &= check_import("pygame", "pygame")

    # Check Pipecat
    print("\n🤖 Pipecat framework:")
    all_ok &= check_import("pipecat", "pipecat-ai")
    all_ok &= check_import("pipecat.frames.frames", "pipecat.frames")
    all_ok &= check_import("pipecat.pipeline.pipeline", "pipecat.pipeline")

    # Check Pipecat services
    print("\n🔌 Pipecat services:")
    all_ok &= check_import("pipecat.services.openai", "pipecat OpenAI service")
    all_ok &= check_import("pipecat.services.elevenlabs", "pipecat ElevenLabs service")

    # Check TTS
    print("\n🔊 TTS packages:")
    all_ok &= check_import("elevenlabs", "elevenlabs")

    # Check environment variables
    print("\n🔑 API Keys (.env):")
    all_ok &= check_env("OPENAI_API_KEY")
    all_ok &= check_env("ELEVENLABS_API_KEY")

    # Summary
    print(f"\n{'='*60}")
    if all_ok:
        print("  🎉 Everything looks good! Ready for Day 3 projects.")
    else:
        print("  ⚠️  Some checks failed. Fix the issues above, then run again.")
        print("  Tip: pip install -r requirements.txt")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
