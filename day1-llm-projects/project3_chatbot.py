"""
Project 3: CLI Chatbot
-----------------------
An interactive terminal chatbot that:
  - Maintains full conversation history (multi-turn context)
  - Uses streaming so responses appear token by token
  - Shows token count after each response (watch it grow!)
  - Type "quit" to exit

Usage:
    python project3_chatbot.py
"""

import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = "You are a helpful assistant. Keep responses concise — aim for 2-3 sentences unless the user asks for more detail."


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 characters per token."""
    return max(1, len(text) // 4)


def chat(messages: list[dict]) -> str:
    """Send messages to OpenAI with streaming; return the full response."""
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7,
        max_tokens=500,
        stream=True,
    )

    full_response = ""
    for chunk in stream:
        delta = chunk.choices[0].delta
        if delta.content:
            print(delta.content, end="", flush=True)
            full_response += delta.content

    print()  # newline after streaming finishes
    return full_response


def count_total_tokens(messages: list[dict]) -> int:
    """Estimate total tokens across all messages."""
    total = 0
    for msg in messages:
        total += estimate_tokens(msg["content"])
    return total


def main():
    print("=" * 60)
    print("  PROJECT 3: CLI Chatbot")
    print("  Have a multi-turn conversation with GPT-4o-mini")
    print('  Type "quit" to exit')
    print("=" * 60)
    print()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    turn = 0

    while True:
        # Get user input
        try:
            user_input = input("\n🧑 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "q"):
            print("👋 Goodbye!")
            break

        # Add user message to history
        messages.append({"role": "user", "content": user_input})
        turn += 1

        # Get streaming response
        print("\n🤖 Assistant: ", end="", flush=True)
        start = time.time()
        response_text = chat(messages)
        elapsed = time.time() - start

        # Add assistant response to history
        messages.append({"role": "assistant", "content": response_text})

        # Show stats
        total_tokens = count_total_tokens(messages)
        print(f"\n   ⏱  {elapsed:.2f}s | 💬 Turn {turn} | 🪙 ~{total_tokens} tokens in context")

        # Warn if context is getting large
        if total_tokens > 10000:
            print("   ⚠️  Context is getting large — responses may slow down!")
        if total_tokens > 50000:
            print("   🚨 Context is very large — you may hit the token limit soon!")


if __name__ == "__main__":
    main()
