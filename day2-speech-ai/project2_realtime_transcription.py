"""
Project 2: Real-Time Transcription with Deepgram
--------------------------------------------------
Opens your microphone and streams audio to Deepgram in real-time.
Words appear on screen as you speak — like live captions!

Press Ctrl+C to stop.

Usage:
    python project2_realtime_transcription.py
"""

import os
import sys
import signal
import threading
from dotenv import load_dotenv
from deepgram import (
    DeepgramClient,
    LiveTranscriptionEvents,
    LiveOptions,
)

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 4096

# Global flag for clean shutdown
running = True


def signal_handler(sig, frame):
    global running
    running = False
    print("\n\n🛑 Stopping...")


signal.signal(signal.SIGINT, signal_handler)


def main():
    if not DEEPGRAM_API_KEY:
        print("❌ DEEPGRAM_API_KEY not found in .env file")
        sys.exit(1)

    # Import sounddevice here so we get a clear error if not installed
    try:
        import sounddevice as sd
    except ImportError:
        print("❌ sounddevice not installed. Run: pip install sounddevice")
        sys.exit(1)

    print("=" * 60)
    print("  PROJECT 2: Real-Time Transcription")
    print("  Speak into your microphone — words appear live!")
    print("  Press Ctrl+C to stop")
    print("=" * 60)

    # Create Deepgram client
    client = DeepgramClient(DEEPGRAM_API_KEY)
    connection = client.listen.live.v("1")

    # Track transcription state
    transcript_parts = []

    # ── Event handlers ──

    def on_open(self, open, **kwargs):
        print("\n🟢 Connected to Deepgram — start speaking!\n")

    def on_transcript(self, result, **kwargs):
        transcript = result.channel.alternatives[0].transcript
        if transcript.strip():
            is_final = result.is_final

            if is_final:
                # Final result — print on its own line
                transcript_parts.append(transcript)
                print(f"  📝 {transcript}")
            else:
                # Interim result — show what's being heard (overwrite line)
                print(f"  🎤 {transcript}...", end="\r")

    def on_error(self, error, **kwargs):
        print(f"\n❌ Error: {error}")

    def on_close(self, close, **kwargs):
        print("\n🔴 Disconnected from Deepgram")

    # Register event handlers
    connection.on(LiveTranscriptionEvents.Open, on_open)
    connection.on(LiveTranscriptionEvents.Transcript, on_transcript)
    connection.on(LiveTranscriptionEvents.Error, on_error)
    connection.on(LiveTranscriptionEvents.Close, on_close)

    # Configure live transcription
    options = LiveOptions(
        model="nova-2",
        language="en",
        encoding="linear16",
        sample_rate=SAMPLE_RATE,
        channels=CHANNELS,
        punctuate=True,
        interim_results=True,  # show words as they're detected
        endpointing=300,       # silence threshold in ms
    )

    # Start the connection
    print("\n🔌 Connecting to Deepgram...")
    if not connection.start(options):
        print("❌ Failed to connect to Deepgram")
        sys.exit(1)

    # ── Stream microphone audio ──

    def audio_callback(indata, frames, time_info, status):
        """Called by sounddevice for each audio chunk."""
        if status:
            print(f"  ⚠️  Audio status: {status}")
        if running:
            connection.send(indata.tobytes())

    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            blocksize=CHUNK_SIZE,
            callback=audio_callback,
        ):
            # Keep running until Ctrl+C
            while running:
                import time
                time.sleep(0.1)

    except KeyboardInterrupt:
        pass
    finally:
        # Clean shutdown
        connection.finish()

        # Print summary
        if transcript_parts:
            full_transcript = " ".join(transcript_parts)
            print(f"\n{'='*60}")
            print(f"  FULL TRANSCRIPT")
            print(f"{'='*60}")
            print(f"\n{full_transcript}\n")
            print(f"Total segments: {len(transcript_parts)}")
        else:
            print("\nNo speech detected.")

        print("✅ Done!")


if __name__ == "__main__":
    main()
