"""
Project 5: Full Pipeline — Speech In → LLM → Speech Out
---------------------------------------------------------
This is your first "voice AI"!

Flow:
  1. Record audio from your microphone (5 seconds)
  2. Transcribe it with Deepgram (STT)
  3. Send transcript to OpenAI for a response (LLM)
  4. Generate speech from response with ElevenLabs (TTS)
  5. Play the audio response

It's slow (5-15 seconds end-to-end) — that's okay!
Day 3 (Pipecat) will make this real-time with streaming.

Usage:
    python project5_full_pipeline.py
"""

import os
import sys
import time
from dotenv import load_dotenv
from deepgram import DeepgramClient, PrerecordedOptions
from openai import OpenAI
from elevenlabs import ElevenLabs

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")

SYSTEM_PROMPT = (
    "You are a helpful voice assistant. Keep your responses concise — "
    "1-2 sentences max. You're being spoken to and your response will be "
    "read aloud, so be conversational and natural."
)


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


def step1_record(duration: int = 5) -> str:
    """Record audio from microphone."""
    import sounddevice as sd
    import soundfile as sf

    sample_rate = 16000
    filepath = "pipeline_input.wav"

    print(f"\n🎙️  STEP 1: Recording {duration} seconds — speak now!")
    print(f"   {'▓' * duration * 4}")
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    sf.write(filepath, audio, sample_rate)
    file_size = os.path.getsize(filepath) / 1024
    print(f"   ✅ Recorded {file_size:.1f} KB")
    return filepath


def step2_transcribe(filepath: str) -> str:
    """Transcribe audio with Deepgram."""
    print(f"\n📝 STEP 2: Transcribing with Deepgram...")
    start = time.time()

    client = DeepgramClient(DEEPGRAM_API_KEY)

    with open(filepath, "rb") as f:
        buffer_data = f.read()

    options = PrerecordedOptions(
        model="nova-2",
        language="en",
        punctuate=True,
    )

    response = client.listen.rest.v("1").transcribe_file(
        {"buffer": buffer_data}, options
    )

    transcript = response.results.channels[0].alternatives[0].transcript
    confidence = response.results.channels[0].alternatives[0].confidence
    elapsed = time.time() - start

    print(f"   ✅ \"{transcript}\"")
    print(f"   Confidence: {confidence:.1%} | Time: {elapsed:.2f}s")

    return transcript


def step3_llm(user_text: str) -> str:
    """Get a response from OpenAI."""
    print(f"\n🧠 STEP 3: Thinking with OpenAI GPT-4o-mini...")
    start = time.time()

    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        temperature=0.7,
        max_tokens=150,
    )

    answer = response.choices[0].message.content
    elapsed = time.time() - start

    print(f"   ✅ \"{answer}\"")
    print(f"   Tokens: {response.usage.total_tokens} | Time: {elapsed:.2f}s")

    return answer


def step4_speak(text: str) -> str:
    """Generate speech with ElevenLabs."""
    print(f"\n🔊 STEP 4: Generating speech with ElevenLabs...")
    start = time.time()

    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    audio_generator = client.text_to_speech.convert(
        voice_id=VOICE_ID,
        text=text,
        model_id="eleven_turbo_v2_5",
        output_format="mp3_44100_128",
    )

    audio_bytes = b""
    for chunk in audio_generator:
        audio_bytes += chunk

    filepath = "pipeline_output.mp3"
    with open(filepath, "wb") as f:
        f.write(audio_bytes)

    elapsed = time.time() - start
    file_size = len(audio_bytes) / 1024
    print(f"   ✅ Generated {file_size:.1f} KB audio in {elapsed:.2f}s")

    return filepath


def main():
    # Check all keys
    missing = []
    if not OPENAI_API_KEY:
        missing.append("OPENAI_API_KEY")
    if not DEEPGRAM_API_KEY:
        missing.append("DEEPGRAM_API_KEY")
    if not ELEVENLABS_API_KEY:
        missing.append("ELEVENLABS_API_KEY")
    if missing:
        print(f"❌ Missing API keys in .env: {', '.join(missing)}")
        sys.exit(1)

    print("=" * 60)
    print("  PROJECT 5: Full Voice AI Pipeline")
    print("  Speak → Transcribe → Think → Speak Back")
    print("=" * 60)

    total_start = time.time()

    # Run the pipeline
    audio_path = step1_record(duration=5)
    transcript = step2_transcribe(audio_path)

    if not transcript.strip():
        print("\n⚠️  No speech detected. Try speaking louder or closer to the mic.")
        sys.exit(0)

    llm_response = step3_llm(transcript)
    output_path = step4_speak(llm_response)

    total_elapsed = time.time() - total_start

    # Play the response
    print(f"\n{'='*60}")
    print(f"  PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"\n  You said:    \"{transcript}\"")
    print(f"  AI replied:  \"{llm_response}\"")
    print(f"\n  ⏱  Total end-to-end latency: {total_elapsed:.2f}s")
    print(f"     (This is slow! Day 3 Pipecat makes it <2 seconds)")
    print(f"\n🔊 Playing AI response...")
    play_audio(output_path)

    # Ask if they want to go again
    print()
    while True:
        try:
            again = input("🔄 Go again? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if again != "y":
            break

        total_start = time.time()
        audio_path = step1_record(duration=5)
        transcript = step2_transcribe(audio_path)
        if not transcript.strip():
            print("⚠️  No speech detected. Try again.")
            continue
        llm_response = step3_llm(transcript)
        output_path = step4_speak(llm_response)
        total_elapsed = time.time() - total_start

        print(f"\n  You said:    \"{transcript}\"")
        print(f"  AI replied:  \"{llm_response}\"")
        print(f"  ⏱  Latency: {total_elapsed:.2f}s")
        print(f"\n🔊 Playing AI response...")
        play_audio(output_path)
        print()

    print("\n✅ Done! You just built your first voice AI pipeline.")


if __name__ == "__main__":
    main()
