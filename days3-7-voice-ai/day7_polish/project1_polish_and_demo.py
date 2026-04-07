"""
Day 7 — Final Polish & Demo Prep
-----------------------------------
Enhancements to add on top of the AI Receptionist:
  1. Better error recovery messages
  2. Call summary generation (uses OpenAI to summarize the call)
  3. Demo test script — simulates a conversation for verification

Usage:
    python project1_polish_and_demo.py
"""

import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_call_summary(transcript: str, detected_intents: list) -> str:
    """Use OpenAI to generate a 1-2 sentence call summary."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Summarize this phone call transcript in 1-2 sentences. Include the caller's intent and outcome.",
            },
            {
                "role": "user",
                "content": f"Transcript:\n{transcript}\n\nDetected intents: {', '.join(detected_intents)}",
            },
        ],
        temperature=0.3,
        max_tokens=100,
    )
    return response.choices[0].message.content


def test_summary_generation():
    """Test the call summary feature with sample transcripts."""
    print("=" * 60)
    print("  Day 7: Call Summary Generation Test")
    print("=" * 60)

    test_calls = [
        {
            "transcript": (
                "AI: Hello, thank you for calling Acme Corp. How can I help you today? "
                "Caller: Hi, I'm interested in your products. "
                "AI: I'd be happy to connect you with our sales team. Before I do, what product are you interested in? "
                "Caller: Actually, can you tell me your hours first? "
                "AI: Of course! We're open Monday to Friday, 9 AM to 5 PM Pacific time. "
                "Caller: Great, that's all I needed. Thanks! "
                "AI: You're welcome! Is there anything else? "
                "Caller: No, bye! "
                "AI: Thank you for calling Acme Corp. Have a great day!"
            ),
            "intents": ["sales", "faq_hours"],
        },
        {
            "transcript": (
                "AI: Hello, thank you for calling Acme Corp. How can I help you today? "
                "Caller: My order hasn't arrived and it's been two weeks. "
                "AI: I'm sorry to hear that. Let me connect you to our support team. Can you tell me your order number? "
                "Caller: It's order 67890. "
                "AI: Thank you. I'll transfer you to support with that information. One moment please."
            ),
            "intents": ["support"],
        },
        {
            "transcript": (
                "AI: Hello, thank you for calling Acme Corp. How can I help you today? "
                "Caller: Where are you located? "
                "AI: We're at 123 Main Street, San Francisco, right next to the downtown BART station. "
                "Caller: And what are your hours? "
                "AI: Monday through Friday, 9 AM to 5 PM Pacific. We're closed on weekends. "
                "Caller: Perfect, thanks! "
                "AI: Thank you for calling! Have a great day!"
            ),
            "intents": ["faq_location", "faq_hours"],
        },
    ]

    for i, call in enumerate(test_calls, 1):
        print(f"\n{'─'*60}")
        print(f"Test Call #{i}")
        print(f"Intents: {', '.join(call['intents'])}")
        print(f"Transcript: {call['transcript'][:100]}...")

        start = time.time()
        summary = generate_call_summary(call["transcript"], call["intents"])
        elapsed = time.time() - start

        print(f"\n📝 Summary: {summary}")
        print(f"⏱  Generated in {elapsed:.2f}s")


def print_demo_script():
    """Print a demo script for recording the capstone video."""
    print(f"\n{'='*60}")
    print("  DEMO SCRIPT — Record This!")
    print(f"{'='*60}")
    print("""
📹 Recording your demo video:

1. SETUP (show screen):
   - Show your terminal with the bot running
   - Show Vercel dashboard (Postgres storage)
   - Have your phone ready

2. MAKE THE CALL:
   [Dial your Plivo number on speakerphone]

   AI: "Hello, thank you for calling Acme Corp. How can I help?"
   You: "Hi, I'm interested in learning about your products."
   AI: "I'd be happy to connect you to sales..."
   You: "Actually, can you tell me your hours first?"
   AI: "Of course! We're open Monday to Friday, 9 AM to 5 PM..."
   You: "And where are you located?"
   AI: "We're at 123 Main Street, San Francisco..."
   You: "That's all I need, thanks!"
   AI: "Thank you for calling Acme Corp. Have a great day!"

3. SHOW THE DATA:
   - Open Vercel dashboard → Storage → Postgres
   - Show the call log entry
   - Show the transcript
   - Show detected intents: sales → faq_hours → faq_location
   - Show the auto-generated summary

4. RECORDING TOOLS:
   - Mac: QuickTime → File → New Screen Recording
   - Or use Loom (free, easy sharing)
   - Keep under 5 minutes

5. SHARE:
   - Send your Plivo number to a friend
   - Let them call without instructions
   - Check the logs after
""")


def main():
    test_summary_generation()
    print_demo_script()

    print(f"\n{'='*60}")
    print("  ✅ Day 7 Complete!")
    print()
    print("  You now have:")
    print("  • AI Receptionist answering phone calls 24/7")
    print("  • Intent detection (sales, support, FAQs)")
    print("  • Call logging with transcripts to Postgres")
    print("  • Auto-generated call summaries")
    print("  • Deployed to Railway (always on)")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
