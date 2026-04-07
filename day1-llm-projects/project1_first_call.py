"""
Project 1: First OpenAI API Call
---------------------------------
Makes a simple call to OpenAI, prints the response, and measures response time.
Try changing the prompt and temperature to see how outputs differ.

Usage:
    python project1_first_call.py
"""

import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def make_call(prompt: str, temperature: float = 0.7) -> None:
    """Make a single OpenAI API call and print results with timing."""
    print(f"\n{'='*60}")
    print(f"Prompt:      {prompt}")
    print(f"Temperature: {temperature}")
    print(f"{'='*60}\n")

    start = time.time()

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_tokens=300,
    )

    elapsed = time.time() - start

    answer = response.choices[0].message.content
    usage = response.usage

    print(f"Response:\n{answer}\n")
    print(f"--- Stats ---")
    print(f"Response time:    {elapsed:.2f}s")
    print(f"Prompt tokens:    {usage.prompt_tokens}")
    print(f"Completion tokens:{usage.completion_tokens}")
    print(f"Total tokens:     {usage.total_tokens}")


def main():
    # --- Test 1: Basic question ---
    make_call("What are the three laws of robotics?")

    # --- Test 2: Same prompt, temperature 0.0 (deterministic) ---
    make_call("Write a one-sentence tagline for a coffee shop.", temperature=0.0)

    # --- Test 3: Same prompt, temperature 1.5 (creative / wild) ---
    make_call("Write a one-sentence tagline for a coffee shop.", temperature=1.5)

    print("\n✅ Done! Try editing the prompts and temperatures above to experiment.")


if __name__ == "__main__":
    main()
