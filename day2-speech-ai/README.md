# Week 2 — Day 2: Speech AI (STT & TTS)

Five projects that take you from transcribing audio files to building your first voice AI pipeline.

## Quick Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create your .env file
cp .env.example .env

# 3. Fill in your API keys in .env:
#    - OPENAI_API_KEY     → https://platform.openai.com/api-keys
#    - DEEPGRAM_API_KEY   → https://console.deepgram.com (free $200 credits)
#    - ELEVENLABS_API_KEY → https://elevenlabs.io (free tier: 10k chars/month)
```

### Mac users: allow microphone access
Projects 1, 2, and 5 use your microphone. macOS will prompt you to grant access the first time.

## Projects

### Project 1: Transcribe Audio File
Send a WAV or MP3 to Deepgram and get back a transcript with timestamps and speaker detection.

```bash
# With your own audio file:
python project1_transcribe_file.py path/to/audio.wav

# No file? It records 5 seconds from your mic:
python project1_transcribe_file.py
```

### Project 2: Real-Time Transcription
Opens your mic and streams audio to Deepgram live. Words appear on screen as you speak — like captions. Press Ctrl+C to stop.

```bash
python project2_realtime_transcription.py
```

### Project 3: Text-to-Speech
Sends text to ElevenLabs and plays the generated speech. Tries two styles: standard and expressive.

```bash
python project3_text_to_speech.py
python project3_text_to_speech.py "Say whatever you want!"
```

### Project 4: Streaming TTS
Compares streaming vs non-streaming TTS. Measures **time-to-first-audio** — the moment a voice bot can start speaking.

```bash
python project4_streaming_tts.py
```

### Project 5: Full Pipeline (Your First Voice AI!)
The big one. Records your voice → transcribes with Deepgram → sends to OpenAI → speaks the answer with ElevenLabs.

```bash
python project5_full_pipeline.py
```

It's slow (5-15 seconds). That's expected! Day 3 (Pipecat) makes this real-time.

## What You Should Understand After Day 2

- **Audio formats** — WAV (uncompressed), MP3 (compressed), PCM (raw). Phone audio = 8kHz mulaw.
- **Sample rate** — 16kHz is standard for speech recognition. Higher = better but bigger.
- **STT (Speech-to-Text)** — Deepgram's Nova-2 model. Pre-recorded vs real-time streaming.
- **TTS (Text-to-Speech)** — ElevenLabs. Streaming TTS starts playing sooner (lower TTFA).
- **The full pipeline** — Mic → STT → LLM → TTS → Speaker. Each step adds latency.
- **Where latency comes from** — STT (~0.5s) + LLM (~1-2s) + TTS (~0.5-1s) = 2-4s minimum without streaming.
