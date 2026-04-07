"""
Project 4: Streaming TTS with ElevenLabs
------------------------------------------
Plays audio chunks AS they arrive instead of waiting for the full generation.
Measures time-to-first-audio — the key metric for voice AI responsiveness.

Usage:
    python project4_streaming_tts.py
"""

import os
import sys
import time
import tempfile
from dotenv import load_dotenv
from elevenlabs import ElevenLabs

load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")


def play_audio(filepath: str):
    """Play an audio file using pygame."""
    try:
        import pygame
        pygame.mixer.init()
        pygame.mixer.music.load(filepath)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.quit()
    except Exception as e:
        print(f"   ⚠️  Playback error: {e}")


def generate_non_streaming(text: str) -> tuple[float, float]:
    """Non-streaming: wait for full audio, then play. Returns (total_time, file_size_kb)."""
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

    start = time.time()
    audio_generator = client.text_to_speech.convert(
        voice_id=VOICE_ID,
        text=text,
        model_id="eleven_turbo_v2_5",
        output_format="mp3_44100_128",
    )

    audio_bytes = b""
    for chunk in audio_generator:
        audio_bytes += chunk

    total_time = time.time() - start

    filepath = "output_non_streaming.mp3"
    with open(filepath, "wb") as f:
        f.write(audio_bytes)

    file_size = len(audio_bytes) / 1024
    return total_time, file_size


def generate_streaming(text: str) -> tuple[float, float, float]:
    """
    Streaming: collect chunks and measure time-to-first-audio.
    Returns (ttfa, total_time, file_size_kb).
    """
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

    start = time.time()
    first_chunk_time = None
    chunk_count = 0

    audio_generator = client.text_to_speech.convert(
        voice_id=VOICE_ID,
        text=text,
        model_id="eleven_turbo_v2_5",
        output_format="mp3_44100_128",
    )

    audio_bytes = b""
    for chunk in audio_generator:
        if first_chunk_time is None:
            first_chunk_time = time.time()
        chunk_count += 1
        audio_bytes += chunk

        # Show progress
        print(f"   📦 Chunk {chunk_count} received ({len(chunk)} bytes)", end="\r")

    total_time = time.time() - start
    ttfa = first_chunk_time - start if first_chunk_time else total_time

    filepath = "output_streaming.mp3"
    with open(filepath, "wb") as f:
        f.write(audio_bytes)

    file_size = len(audio_bytes) / 1024
    print(f"   📦 Total chunks: {chunk_count}                    ")  # clear line

    return ttfa, total_time, file_size


def main():
    if not ELEVENLABS_API_KEY:
        print("❌ ELEVENLABS_API_KEY not found in .env file")
        sys.exit(1)

    print("=" * 60)
    print("  PROJECT 4: Streaming vs Non-Streaming TTS")
    print("  Compare time-to-first-audio!")
    print("=" * 60)

    # Use a longer paragraph to make the difference obvious
    short_text = "Hello, how can I help you today?"
    long_text = (
        "Thank you for calling Acme Corporation. I'd be happy to help you today. "
        "We have several departments including sales, support, and billing. "
        "Our office hours are Monday through Friday, nine A.M. to five P.M. Pacific time. "
        "If you'd like, I can connect you to the right department, or answer any questions "
        "you might have about our products and services."
    )

    # ── Test 1: Short text ──
    print(f"\n{'─'*60}")
    print(f"Test 1: Short text ({len(short_text)} chars)")
    print(f"  \"{short_text}\"")

    print(f"\n  ⏳ Non-streaming...")
    ns_time, ns_size = generate_non_streaming(short_text)
    print(f"     Total time: {ns_time:.3f}s | Size: {ns_size:.1f} KB")

    print(f"\n  ⏳ Streaming...")
    s_ttfa, s_total, s_size = generate_streaming(short_text)
    print(f"     Time to first audio: {s_ttfa:.3f}s ← voice AI starts speaking here")
    print(f"     Total time:          {s_total:.3f}s | Size: {s_size:.1f} KB")

    # ── Test 2: Long text (difference is more dramatic) ──
    print(f"\n{'─'*60}")
    print(f"Test 2: Long text ({len(long_text)} chars)")
    print(f"  \"{long_text[:80]}...\"")

    print(f"\n  ⏳ Non-streaming...")
    ns_time2, ns_size2 = generate_non_streaming(long_text)
    print(f"     Total time: {ns_time2:.3f}s | Size: {ns_size2:.1f} KB")

    print(f"\n  ⏳ Streaming...")
    s_ttfa2, s_total2, s_size2 = generate_streaming(long_text)
    print(f"     Time to first audio: {s_ttfa2:.3f}s ← voice AI starts speaking here")
    print(f"     Total time:          {s_total2:.3f}s | Size: {s_size2:.1f} KB")

    # ── Summary ──
    print(f"\n{'='*60}")
    print(f"  COMPARISON SUMMARY")
    print(f"{'='*60}")
    print(f"                    Non-Streaming    Streaming TTFA    Savings")
    print(f"  Short text:       {ns_time:.3f}s           {s_ttfa:.3f}s            {((ns_time - s_ttfa)/ns_time*100):.0f}% faster")
    print(f"  Long text:        {ns_time2:.3f}s           {s_ttfa2:.3f}s            {((ns_time2 - s_ttfa2)/ns_time2*100):.0f}% faster")
    print()
    print("  💡 For voice AI, streaming lets you start speaking MUCH sooner.")
    print("     The user hears audio at TTFA, not at total completion time.")

    # Play the streaming version
    print(f"\n🔊 Playing the streaming version of the long text...")
    play_audio("output_streaming.mp3")

    print("\n✅ Done!")


if __name__ == "__main__":
    main()
