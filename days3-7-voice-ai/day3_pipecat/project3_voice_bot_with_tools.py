"""
Day 3 — Project 3: Voice Bot with Function Calling
-----------------------------------------------------
Same local voice bot, but now the AI can call tools:
  - get_current_time()   → returns current date/time
  - tell_joke()          → returns a random joke
  - lookup_order(id)     → returns mock order status

Ask "What time is it?" or "Tell me a joke" or "Check order 12345"

Press Ctrl+C to stop.

Usage:
    python project3_voice_bot_with_tools.py
"""

import os
import sys
import json
import asyncio
import logging
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from pipecat.pipeline.pipeline import Pipeline
from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineTask, PipelineParams
from pipecat.transports.local.audio import LocalAudioTransport
from pipecat.transports.local.audio import LocalAudioTransport, LocalAudioTransportParams
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.services.openai.stt import OpenAISTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.audio.vad.silero import SileroVADAnalyzer

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("voice_bot_tools")
logger.setLevel(logging.INFO)


# ──────────────────────────────────────────────
# Tool definitions
# ──────────────────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tell_joke",
            "description": "Returns a random joke to tell the caller.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up the status of an order by its order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID, e.g. '12345'",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
]


# ──────────────────────────────────────────────
# Tool implementations
# ──────────────────────────────────────────────

import random

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
    "Why did the AI go to therapy? It had too many unresolved issues.",
    "What do you call a fake noodle? An impasta.",
    "Why don't scientists trust atoms? Because they make up everything.",
]


async def handle_get_current_time(function_name, tool_call_id, args, llm, context, result_callback):
    now = datetime.now()
    result = json.dumps({
        "date": now.strftime("%A, %B %d, %Y"),
        "time": now.strftime("%I:%M %p"),
    })
    logger.info(f"🔧 get_current_time → {result}")
    await result_callback(result)


async def handle_tell_joke(function_name, tool_call_id, args, llm, context, result_callback):
    joke = random.choice(JOKES)
    logger.info(f"🔧 tell_joke → {joke}")
    await result_callback(json.dumps({"joke": joke}))


async def handle_lookup_order(function_name, tool_call_id, args, llm, context, result_callback):
    order_id = args.get("order_id", "unknown")
    mock_orders = {
        "12345": {"status": "Shipped", "eta": "Tomorrow", "carrier": "FedEx"},
        "67890": {"status": "Processing", "eta": "3-5 days", "carrier": "TBD"},
        "11111": {"status": "Delivered", "eta": "Already arrived", "carrier": "UPS"},
    }
    data = mock_orders.get(order_id, {"status": "Not found", "eta": "N/A", "carrier": "N/A"})
    data["order_id"] = order_id
    logger.info(f"🔧 lookup_order({order_id}) → {data}")
    await result_callback(json.dumps(data))


async def main():
    logger.info("Starting voice bot with tools...")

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
        params=OpenAILLMService.InputParams(
            temperature=0.7,
            max_tokens=200,
        ),
    )

    # Register tool handlers
    llm.register_function("get_current_time", handle_get_current_time)
    llm.register_function("tell_joke", handle_tell_joke)
    llm.register_function("lookup_order", handle_lookup_order)

    tts = ElevenLabsTTSService(
        api_key=os.getenv("ELEVENLABS_API_KEY"),
        voice_id=os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
        model="eleven_turbo_v2_5",
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful voice assistant with access to tools. "
                "Use get_current_time when asked about the time or date. "
                "Use tell_joke when asked for a joke or something funny. "
                "Use lookup_order when asked about an order status. "
                "Keep responses under 2 sentences. Be conversational."
            ),
        }
    ]

    context = OpenAILLMContext(messages=messages, tools=TOOLS)
    context_aggregator = llm.create_context_aggregator(context)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context_aggregator.user(),
            llm,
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
    print("  Day 3: Voice Bot with Function Calling")
    print("  🎙️  Try saying:")
    print('     "What time is it?"')
    print('     "Tell me a joke"')
    print('     "What\'s the status of order 12345?"')
    print("  Press Ctrl+C to stop")
    print("=" * 60)
    print()

    runner = PipelineRunner()
    await runner.run(task)


if __name__ == "__main__":
    asyncio.run(main())
