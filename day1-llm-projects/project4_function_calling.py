"""
Project 4: Function Calling (Tools) Chatbot
---------------------------------------------
An interactive chatbot that can call functions when needed.
The LLM decides *on its own* when a function is useful.

Available tools:
  - get_current_time()        → returns the current date/time
  - get_weather(city)         → returns mock weather data
  - lookup_order(order_id)    → returns mock order status

Try asking:
  "What time is it?"
  "What's the weather in Tokyo?"
  "What's the status of order 12345?"
  "Tell me a joke"  ← no function called

Usage:
    python project4_function_calling.py
"""

import json
import os
import time
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = (
    "You are a helpful assistant with access to tools. "
    "Use them when the user's question requires real-time data or a lookup. "
    "Keep responses concise."
)

# ──────────────────────────────────────────────
# Tool definitions (sent to OpenAI so the LLM
# knows what functions are available)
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
            "name": "get_weather",
            "description": "Returns current weather for a given city. Use when the user asks about weather.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name, e.g. 'Tokyo' or 'New York'",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Looks up the status of an order by its order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID to look up, e.g. '12345'",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
]


# ──────────────────────────────────────────────
# Actual function implementations
# (In a real app these would call APIs/databases)
# ──────────────────────────────────────────────


def get_current_time() -> str:
    now = datetime.now()
    return json.dumps(
        {
            "date": now.strftime("%A, %B %d, %Y"),
            "time": now.strftime("%I:%M %p"),
            "timezone": "local",
        }
    )


def get_weather(city: str) -> str:
    """Mock weather data — in production you'd call a real weather API."""
    mock_weather = {
        "tokyo": {"temp": "22°C", "condition": "Partly cloudy", "humidity": "65%"},
        "new york": {"temp": "18°C", "condition": "Sunny", "humidity": "45%"},
        "london": {"temp": "14°C", "condition": "Rainy", "humidity": "80%"},
        "paris": {"temp": "16°C", "condition": "Overcast", "humidity": "70%"},
        "sydney": {"temp": "25°C", "condition": "Clear skies", "humidity": "55%"},
    }
    data = mock_weather.get(
        city.lower(),
        {"temp": "20°C", "condition": "Clear", "humidity": "50%"},
    )
    data["city"] = city
    return json.dumps(data)


def lookup_order(order_id: str) -> str:
    """Mock order lookup — in production you'd query a database."""
    mock_orders = {
        "12345": {"status": "Shipped", "eta": "March 31, 2026", "carrier": "FedEx"},
        "67890": {"status": "Processing", "eta": "April 3, 2026", "carrier": "TBD"},
        "11111": {"status": "Delivered", "eta": "March 28, 2026", "carrier": "UPS"},
    }
    data = mock_orders.get(
        order_id,
        {"status": "Not found", "eta": "N/A", "carrier": "N/A"},
    )
    data["order_id"] = order_id
    return json.dumps(data)


# Map function names to implementations
FUNCTION_MAP = {
    "get_current_time": lambda args: get_current_time(),
    "get_weather": lambda args: get_weather(args["city"]),
    "lookup_order": lambda args: lookup_order(args["order_id"]),
}


# ──────────────────────────────────────────────
# Chat loop with function calling
# ──────────────────────────────────────────────


def chat_with_tools(messages: list[dict]) -> str:
    """
    Send messages to OpenAI. If the model wants to call a function,
    execute it and send the result back so it can form a final answer.
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",  # let the model decide
        temperature=0.7,
        max_tokens=500,
    )

    msg = response.choices[0].message

    # ── If the model wants to call function(s) ──
    if msg.tool_calls:
        # Add the assistant's tool-call message to history
        messages.append(msg)

        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            print(f"\n   🔧 Function called: {fn_name}({json.dumps(fn_args)})")

            # Execute the function
            fn_result = FUNCTION_MAP[fn_name](fn_args)
            print(f"   📦 Result: {fn_result}")

            # Send the result back to OpenAI
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": fn_result,
                }
            )

        # Get the final response (now with function results in context)
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=500,
        )
        final_text = final_response.choices[0].message.content
        messages.append({"role": "assistant", "content": final_text})
        return final_text

    # ── No function call — just a normal response ──
    text = msg.content
    messages.append({"role": "assistant", "content": text})
    print("   (no function called)")
    return text


def main():
    print("=" * 60)
    print("  PROJECT 4: Function Calling Chatbot")
    print("  The LLM decides when to use tools!")
    print()
    print("  Try asking:")
    print('    • "What time is it?"')
    print('    • "What\'s the weather in Tokyo?"')
    print('    • "Status of order 12345?"')
    print('    • "Tell me a joke" (no tool needed)')
    print()
    print('  Type "quit" to exit')
    print("=" * 60)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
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

        messages.append({"role": "user", "content": user_input})

        start = time.time()
        response_text = chat_with_tools(messages)
        elapsed = time.time() - start

        print(f"\n🤖 Assistant: {response_text}")
        print(f"   ⏱  {elapsed:.2f}s")


if __name__ == "__main__":
    main()
