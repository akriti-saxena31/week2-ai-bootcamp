"""
Day 4 — Project 1: Basic Plivo WebSocket Server
--------------------------------------------------
A Flask server that:
  1. /answer endpoint returns Plivo XML to start audio streaming
  2. WebSocket server receives audio packets from Plivo
  3. Logs when audio arrives (doesn't process yet)

Setup:
  1. Run this server: python project1_plivo_websocket.py
  2. Start ngrok: ngrok http 5000
  3. Set Plivo phone number Answer URL to: https://your-ngrok-url/answer
  4. Call your Plivo number and watch the logs!

Usage:
    python project1_plivo_websocket.py
"""

import os
import sys
import json
import asyncio
import threading
import logging
from dotenv import load_dotenv
from flask import Flask, Response, request
import websockets

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("plivo_ws")

app = Flask(__name__)

PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:5000")
PORT = int(os.getenv("PORT", 8001))

# Track connection stats
stats = {"connections": 0, "audio_packets": 0}


@app.route("/answer", methods=["GET", "POST"])
def answer():
    """Plivo calls this when someone dials your number.
    Returns XML telling Plivo to stream audio to our WebSocket."""

    # Build WebSocket URL (replace http with ws)
    ws_url = PUBLIC_URL.replace("http://", "ws://").replace("https://", "wss://")
    ws_url = f"{ws_url}/audio-stream"

    logger.info(f"📞 Incoming call! Telling Plivo to stream to {ws_url}")

    # Plivo XML response
    xml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Speak>Hello! You are connected to the audio streaming test. Speak and I will log your audio.</Speak>
    <Stream bidirectional="true" keepCallAlive="true">
        {ws_url}
    </Stream>
</Response>"""

    return Response(xml_response, mimetype="application/xml")


@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok", "connections": stats["connections"], "audio_packets": stats["audio_packets"]}


# ── WebSocket server for audio streaming ──

async def handle_audio_stream(websocket, path=None):
    """Handle incoming Plivo audio WebSocket connection."""
    stats["connections"] += 1
    logger.info(f"🔌 WebSocket connected! (Total connections: {stats['connections']})")

    try:
        async for message in websocket:
            try:
                data = json.loads(message)
                event = data.get("event", "unknown")

                if event == "start":
                    logger.info(f"🟢 Stream started — Call SID: {data.get('start', {}).get('callId', 'unknown')}")
                    logger.info(f"   Format: {data.get('start', {}).get('mediaFormat', {})}")

                elif event == "media":
                    stats["audio_packets"] += 1
                    if stats["audio_packets"] % 50 == 0:  # Log every 50th packet
                        logger.info(f"🎵 Audio packets received: {stats['audio_packets']}")

                elif event == "stop":
                    logger.info("🔴 Stream stopped")

                else:
                    logger.info(f"📨 Event: {event}")

            except json.JSONDecodeError:
                logger.warning(f"⚠️  Non-JSON message: {len(message)} bytes")

    except websockets.exceptions.ConnectionClosed:
        logger.info("🔌 WebSocket disconnected")
    finally:
        stats["connections"] -= 1


async def start_websocket_server():
    """Start WebSocket server on port 5001."""
    server = await websockets.serve(handle_audio_stream, "0.0.0.0", PORT + 1)
    logger.info(f"🔊 WebSocket server running on ws://0.0.0.0:{PORT + 1}")
    await server.wait_closed()


def run_ws_server():
    """Run WebSocket server in a separate thread."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(start_websocket_server())


if __name__ == "__main__":
    print("=" * 60)
    print("  Day 4 — Project 1: Plivo WebSocket Server")
    print(f"  Flask server:     http://0.0.0.0:{PORT}")
    print(f"  WebSocket server: ws://0.0.0.0:{PORT + 1}")
    print()
    print("  Next steps:")
    print(f"    1. Start ngrok: ngrok http {PORT}")
    print("    2. Set Plivo Answer URL to your ngrok URL + /answer")
    print("    3. Call your Plivo number!")
    print("=" * 60)
    print()

    # Start WebSocket server in background thread
    ws_thread = threading.Thread(target=run_ws_server, daemon=True)
    ws_thread.start()

    # Start Flask
    app.run(host="0.0.0.0", port=PORT, debug=False)
