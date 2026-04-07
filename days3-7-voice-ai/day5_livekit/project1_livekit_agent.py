"""
Day 5 — LiveKit Voice Agent
------------------------------
AI receptionist using LiveKit Agents framework.

Test in browser first:
  1. python day5_livekit/project1_livekit_agent.py dev
  2. Open https://agents-playground.livekit.io/
  3. Connect to your LiveKit project
  4. Speak to the agent!

For phone calls via Plivo SIP:
  Configure Plivo SIP trunk → LiveKit (see README)

Usage:
    python day5_livekit/project1_livekit_agent.py dev
"""

import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from livekit.agents import (
    Agent,
    AgentSession,
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    function_tool,
)
from livekit.plugins import openai, silero


# ──────────────────────────────────────────────
# Tools the AI receptionist can call
# ──────────────────────────────────────────────

@function_tool(description="Returns Acme Corp business hours")
def get_business_hours() -> str:
    return "Monday to Friday, 9 AM to 5 PM Pacific Time. Closed weekends and holidays."


@function_tool(description="Returns Acme Corp office location and address")
def get_location() -> str:
    return "123 Main Street, San Francisco, CA 94102. Right next to the downtown BART station."


@function_tool(description="Transfer the caller to the sales department")
def transfer_to_sales() -> str:
    return "Transfer initiated. In production, this would connect the caller to the sales team."


@function_tool(description="Transfer the caller to the support department")
def transfer_to_support(issue_description: str = "") -> str:
    return f"Transfer initiated for issue: {issue_description}. In production, this would connect to support."


@function_tool(description="Get the current date and time")
def get_current_time() -> str:
    now = datetime.now()
    return f"{now.strftime('%A, %B %d, %Y')} at {now.strftime('%I:%M %p')}"


# ──────────────────────────────────────────────
# Agent definition
# ──────────────────────────────────────────────

SYSTEM_PROMPT = """You are a friendly, professional receptionist for Acme Corp.

When someone calls:
1. Greet them warmly: "Hello, thank you for calling Acme Corp. How can I help you today?"
2. Listen to their request and respond appropriately.
3. If they want sales: use the transfer_to_sales tool.
4. If they want support: use the transfer_to_support tool.
5. If they ask about hours: use the get_business_hours tool.
6. If they ask about location: use the get_location tool.
7. If they ask about the time: use the get_current_time tool.
8. If unclear: politely ask them to repeat.

After handling their request: "Is there anything else I can help you with?"
When done: "Thank you for calling Acme Corp. Have a great day!"

Keep responses brief and conversational. No markdown or formatting. Speak naturally."""


class Receptionist(Agent):
    def __init__(self):
        super().__init__(
            instructions=SYSTEM_PROMPT,
            stt=openai.STT(model="whisper-1"),
            llm=openai.LLM(model="gpt-4o-mini", temperature=0.7),
            tts=openai.TTS(model="tts-1", voice="alloy"),
            vad=silero.VAD.load(),
            tools=[
                get_business_hours,
                get_location,
                transfer_to_sales,
                transfer_to_support,
                get_current_time,
            ],
        )

    async def on_enter(self):
        await self.session.say("Hello, thank you for calling Acme Corp. How can I help you today?")


async def entrypoint(ctx: JobContext):
    """Called when a participant joins a LiveKit room."""
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    session = AgentSession()
    await session.start(agent=Receptionist(), room=ctx.room)


if __name__ == "__main__":
    print("=" * 60)
    print("  Day 5: LiveKit AI Receptionist")
    print()
    print("  Run with: python day5_livekit/project1_livekit_agent.py dev")
    print()
    print("  Test in browser:")
    print("    https://agents-playground.livekit.io/")
    print()
    print("  Set in .env:")
    print("    LIVEKIT_URL=wss://your-project.livekit.cloud")
    print("    LIVEKIT_API_KEY=your-key")
    print("    LIVEKIT_API_SECRET=your-secret")
    print("=" * 60)
    print()

    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))