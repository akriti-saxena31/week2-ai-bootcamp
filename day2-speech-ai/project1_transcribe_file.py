"""
Project 1: Transcribe Audio File with Deepgram
------------------------------------------------
Takes an audio file (WAV or MP3), sends it to Deepgram's pre-recorded API,
and returns the transcript with timestamps. Saves transcript to a text file.

Usage:
    python project1_transcribe_file.py path/to/audio.wav
    python project1_transcribe_file.py path/to/audio.mp3

If no file is provided, it records a short clip from your microphone first.
"""

import os
import sys
import time
import json
from dotenv import load_dotenv
from deepgram import DeepgramClient, PrerecordedOptions

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")


def record_sample_audio(filename="sample_recording.wav", duration=5):
    """Record a short audio clip from your microphone."""
    import sounddevice as sd
    import soundfile as sf
    import numpy as np

    sample_rate = 16000
    print(f"\n🎙️  Recording {duration} seconds of audio... Speak now!")
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    sf.write(filename, audio, sample_rate)
    print(f"✅ Saved recording to {filename}")
    return filename


def transcribe_file(filepath: str) -> dict:
    """Send an audio file to Deepgram and return the transcript."""
    client = DeepgramClient(DEEPGRAM_API_KEY)

    with open(filepath, "rb") as audio_file:
        buffer_data = audio_file.read()

    payload = {"buffer": buffer_data}

    options = PrerecordedOptions(
        model="nova-2",
        language="en",
        punctuate=True,
        paragraphs=True,
        utterances=True,
        diarize=True,  # speaker separation
    )

    print(f"\n📤 Sending to Deepgram for transcription...")
    start = time.time()
    response = client.listen.rest.v("1").transcribe_file(payload, options)
    elapsed = time.time() - start

    return response, elapsed


def display_results(response, elapsed: float, output_file: str = "transcript.txt"):
    """Display and save the transcription results."""
    result = response.results

    # Full transcript
    transcript = result.channels[0].alternatives[0].transcript
    confidence = result.channels[0].alternatives[0].confidence

    print(f"\n{'='*60}")
    print(f"  TRANSCRIPTION RESULTS")
    print(f"{'='*60}")
    print(f"\n📝 Transcript:\n{transcript}\n")
    print(f"--- Stats ---")
    print(f"Confidence:       {confidence:.1%}")
    print(f"Processing time:  {elapsed:.2f}s")

    # Word-level timestamps
    words = result.channels[0].alternatives[0].words
    if words:
        print(f"Words detected:   {len(words)}")
        print(f"\n--- Word Timestamps (first 10) ---")
        for w in words[:10]:
            speaker = f" [Speaker {w.speaker}]" if hasattr(w, "speaker") and w.speaker is not None else ""
            print(f"  {w.start:.2f}s - {w.end:.2f}s: \"{w.word}\"{speaker}")
        if len(words) > 10:
            print(f"  ... and {len(words) - 10} more words")

    # Utterances (speaker turns)
    if hasattr(result, "utterances") and result.utterances:
        print(f"\n--- Speaker Utterances ---")
        for utt in result.utterances:
            speaker = f"Speaker {utt.speaker}" if hasattr(utt, "speaker") else "Speaker"
            print(f"  [{utt.start:.1f}s] {speaker}: {utt.transcript}")

    # Save to file
    with open(output_file, "w") as f:
        f.write(f"Transcription\n{'='*40}\n\n")
        f.write(f"{transcript}\n\n")
        f.write(f"Confidence: {confidence:.1%}\n")
        f.write(f"Processing time: {elapsed:.2f}s\n")
        if words:
            f.write(f"\nWord Timestamps\n{'-'*40}\n")
            for w in words:
                f.write(f"  {w.start:.2f}s - {w.end:.2f}s: {w.word}\n")

    print(f"\n💾 Transcript saved to {output_file}")


def main():
    if not DEEPGRAM_API_KEY:
        print("❌ DEEPGRAM_API_KEY not found in .env file")
        sys.exit(1)

    # Get audio file path
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            sys.exit(1)
    else:
        print("No audio file provided — recording from microphone instead.")
        filepath = record_sample_audio(duration=5)

    print(f"\n🎵 Audio file: {filepath} ({os.path.getsize(filepath) / 1024:.1f} KB)")

    response, elapsed = transcribe_file(filepath)
    display_results(response, elapsed)

    print("\n✅ Done!")


if __name__ == "__main__":
    main()
