# Week 2 — Days 3-7: Voice AI Agent

Build a production AI receptionist that answers real phone calls.

## Quick Setup

```bash
# 1. Install all dependencies
pip install -r requirements.txt

# 2. Create your .env
cp .env.example .env

# 3. Fill in your API keys (see .env.example for all required keys)
```

## Day-by-Day Guide

### Day 3: Pipecat Framework (Local Voice Bot)
Run these from the `day3_pipecat/` folder.

```bash
# Project 1: Verify everything is installed
python day3_pipecat/project1_verify_install.py

# Project 2: Local voice bot (mic + speaker)
python day3_pipecat/project2_local_voice_bot.py

# Project 3: Voice bot with function calling (ask time, jokes, orders)
python day3_pipecat/project3_voice_bot_with_tools.py

# Project 4: Latency tracker (measures STT → LLM → TTS timing)
python day3_pipecat/project4_latency_tracker.py
```

### Day 4: Pipecat + Plivo (Phone Calls)
Requires: Plivo account, phone number, ngrok.

```bash
# Project 1: Basic Plivo WebSocket (test audio streaming)
python day4_plivo/project1_plivo_websocket.py
# Then: ngrok http 5000 → set Plivo Answer URL → call your number

# Project 2: Full AI Receptionist
python day4_plivo/project2_ai_receptionist.py
# Then: ngrok http 5000 → set Plivo Answer URL → call your number
# Endpoints: /health, /call-logs, /call-history/<phone>
```

### Day 5: LiveKit Alternative (Optional)
Requires: LiveKit Cloud account.

```bash
# LiveKit voice agent (test in browser first, then via SIP)
python day5_livekit/project1_livekit_agent.py
# Open https://agents-playground.livekit.io/ to test
```

### Day 6: Railway Deployment
Requires: Railway account, Railway CLI.

```bash
# Check deployment readiness
python day6_deploy/project1_deploy_checklist.py

# Deploy to Railway
railway init
railway variables set OPENAI_API_KEY=sk-...
railway variables set ELEVENLABS_API_KEY=...
railway variables set PLIVO_AUTH_ID=...
railway variables set PLIVO_AUTH_TOKEN=...
railway variables set POSTGRES_URL=postgres://...
railway up
railway domain    # get your public URL

# Update Plivo Answer URL to your Railway URL + /answer
```

### Day 7: Polish & Demo
```bash
# Test call summary generation + get demo script
python day7_polish/project1_polish_and_demo.py
```

## Architecture

```
Phone Call
    ↓
  Plivo
    ↓ (WebSocket audio streaming)
  Railway (AI Receptionist)
    ├── SileroVAD (voice activity detection)
    ├── OpenAI Whisper (speech-to-text)
    ├── GPT-4o-mini (LLM brain)
    └── ElevenLabs (text-to-speech)
    ↓
  Vercel Postgres (call logs)
```

## All Commands Quick Reference

```bash
# Day 3
python day3_pipecat/project1_verify_install.py
python day3_pipecat/project2_local_voice_bot.py
python day3_pipecat/project3_voice_bot_with_tools.py
python day3_pipecat/project4_latency_tracker.py

# Day 4
python day4_plivo/project1_plivo_websocket.py
python day4_plivo/project2_ai_receptionist.py

# Day 5
python day5_livekit/project1_livekit_agent.py

# Day 6
python day6_deploy/project1_deploy_checklist.py

# Day 7
python day7_polish/project1_polish_and_demo.py
```
