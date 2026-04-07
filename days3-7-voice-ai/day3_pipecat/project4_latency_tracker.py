"""
Day 3 — Project 4: Latency Tracker
-------------------------------------
Adds latency measurement to the voice bot pipeline.
Logs timestamp at each stage so you can see where time is spent:
  - VAD end-of-speech detected
  - STT transcript received
  - LLM first token
  - TTS first audio chunk
  - Total end-to-end latency

Usage:
    python project4_latency_tracker.py
"""

import os
import sys
import time
import asyncio
import logging
from dotenv import load_dotenv

load_dotenv()

from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineTask, PipelineParams
from pipecat.frames.frames import (
    Frame,
    TranscriptionFrame,
    TextFrame,
    AudioRawFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext
from pipecat.transports.local.audio import LocalAudioTransport
from pipecat.transports.local.audio import LocalAudioTransport, LocalAudioTransportParams
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.services.openai.stt import OpenAISTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.audio.vad.silero import SileroVADAnalyzer

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("latency")
logger.setLevel(logging.INFO)


class LatencyTracker(FrameProcessor):
    """Sits in the pipeline and timestamps key events to measure latency."""

    def __init__(self):
        super().__init__()
        self.speech_end_time = None
        self.stt_time = None
        self.llm_first_token_time = None
        self.tts_first_audio_time = None
        self.exchange_count = 0

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        # User stopped speaking → start the clock
        if isinstance(frame, UserStoppedSpeakingFrame):
            self.speech_end_time = time.time()
            self.stt_time = None
            self.llm_first_token_time = None
            self.tts_first_audio_time = None
            logger.info("🛑 User stopped speaking — clock started")

        # STT produced a transcript
        elif isinstance(frame, TranscriptionFrame) and self.speech_end_time:
            self.stt_time = time.time()
            stt_latency = self.stt_time - self.speech_end_time
            logger.info(f"📝 STT transcript received: +{stt_latency:.3f}s — \"{frame.text}\"")

        # LLM first text token
        elif isinstance(frame, TextFrame) and self.speech_end_time and not self.llm_first_token_time:
            self.llm_first_token_time = time.time()
            llm_latency = self.llm_first_token_time - self.speech_end_time
            logger.info(f"🧠 LLM first token: +{llm_latency:.3f}s")

        # TTS first audio chunk
        elif isinstance(frame, AudioRawFrame) and self.speech_end_time and not self.tts_first_audio_time:
            self.tts_first_audio_time = time.time()
            total_latency = self.tts_first_audio_time - self.speech_end_time
            self.exchange_count += 1

            # Print breakdown
            stt_ms = ((self.stt_time - self.speech_end_time) * 1000) if self.stt_time else 0
            llm_ms = ((self.llm_first_token_time - (self.stt_time or self.speech_end_time)) * 1000) if self.llm_first_token_time else 0
            tts_ms = ((self.tts_first_audio_time - (self.llm_first_token_time or self.speech_end_time)) * 1000) if self.tts_first_audio_time else 0

            print(f"\n  ⏱  Exchange #{self.exchange_count} — Total: {total_latency:.3f}s")
            print(f"     STT:  {stt_ms:.0f}ms")
            print(f"     LLM:  {llm_ms:.0f}ms")
            print(f"     TTS:  {tts_ms:.0f}ms")
            print(f"     {'🟢 Under 2s!' if total_latency < 2 else '🟡 Over 2s — try gpt-4o-mini for faster LLM'}")
            print()

            # Reset for next exchange
            self.speech_end_time = None

        await self.push_frame(frame, direction)


async def main():
    transport = LocalAudioTransport(
        params=LocalAudioTransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            vad_enabled=True,
            vad_analyzer=SileroVADAnalyzer(),
        )
    )

    stt = OpenAISTTService(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="whisper-1",
    )

    llm = OpenAILLMService(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="gpt-4o-mini",
        params=OpenAILLMService.InputParams(temperature=0.7, max_tokens=150),
    )

    tts = ElevenLabsTTSService(
        api_key=os.getenv("ELEVENLABS_API_KEY"),
        voice_id=os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
        model="eleven_turbo_v2_5",
    )

    latency_tracker = LatencyTracker()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful voice assistant. Keep responses to 1 sentence. "
                "Be conversational. Don't use formatting."
            ),
        }
    ]

    context = OpenAILLMContext(messages=messages)
    context_aggregator = llm.create_context_aggregator(context)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context_aggregator.user(),
            llm,
            latency_tracker,  # Track latency between LLM and TTS
            tts,
            transport.output(),
            context_aggregator.assistant(),
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(allow_interruptions=True),
    )

    print("=" * 60)
    print("  Day 3: Latency Tracker")
    print("  🎙️  Speak and watch the latency breakdown")
    print("  Target: under 2 seconds end-to-end")
    print("  Press Ctrl+C to stop")
    print("=" * 60)
    print()

    runner = PipelineRunner()
    await runner.run(task)


if __name__ == "__main__":
    asyncio.run(main())
