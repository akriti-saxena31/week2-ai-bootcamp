"""
Project 2: Streaming Responses
-------------------------------
Uses the OpenAI streaming API so you can see tokens arrive one by one.
Measures time-to-first-token (TTFT) vs total response time.

Why this matters for voice AI:
  TTFT = when your voice bot can START speaking.
  The lower the TTFT, the more natural the conversation feels.

Usage:
    python project2_streaming.py
"""

import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def stream_response(prompt: str) -> None:
    """Stream an OpenAI response token-by-token and measure latency."""
    print(f"\nPrompt: {prompt}")
    print(f"{'-'*60}")
    print("Response: ", end="", flush=True)

    start = time.time()
    first_token_time = None
    token_count = 0
    full_text = ""

    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=400,
        stream=True,
    )

    for chunk in stream:
        delta = chunk.choices[0].delta
        if delta.content:
            # Record time of first token
            if first_token_time is None:
                first_token_time = time.time()

            token_count += 1
            full_text += delta.content

            # Print each token as it arrives (character-by-character effect)
            print(delta.content, end="", flush=True)

    total_time = time.time() - start
    ttft = first_token_time - start if first_token_time else 0

    print(f"\n\n--- Latency Stats ---")
    print(f"Time to first token (TTFT): {ttft:.3f}s  ← voice AI starts speaking here")
    print(f"Total response time:        {total_time:.3f}s")
    print(f"Tokens received:            {token_count}")
    print(f"Tokens/second:              {token_count / total_time:.1f}")
    print()


def main():
    print("=" * 60)
    print("  PROJECT 2: Streaming Responses")
    print("  Watch tokens arrive one by one!")
    print("=" * 60)

    # Short response
    stream_response("Explain gravity in two sentences.")

    # Longer response — streaming advantage is more obvious
    stream_response(
        "Explain the difference between TCP and UDP. "
        "Give a real-world analogy for each."
    )

    print("✅ Done! Notice how TTFT is much shorter than total time.")
    print("   For voice AI, we start speaking at TTFT — not at total time.\n")


if __name__ == "__main__":
    main()
