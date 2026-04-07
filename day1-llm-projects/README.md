# Week 2 — Day 1: LLM APIs (The Brain of Your Agent)

Four projects that take you from your first API call to a function-calling chatbot.

## Quick Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create your .env file
cp .env.example .env

# 3. Paste your OpenAI API key into .env
#    Get one at https://platform.openai.com/api-keys
```

## Projects

### Project 1: First OpenAI API Call
Makes a simple API call, prints the response, and measures response time.
Runs the same prompt at different temperatures so you can see the difference.

```bash
python project1_first_call.py
```

### Project 2: Streaming Responses
Tokens appear one by one as they're generated. Measures **time-to-first-token (TTFT)** — the key metric for voice AI latency.

```bash
python project2_streaming.py
```

### Project 3: CLI Chatbot
Interactive multi-turn chatbot with conversation history. Tracks token usage so you can watch the context window fill up.

```bash
python project3_chatbot.py
```

### Project 4: Function Calling
The LLM decides when to call tools. Ask about the time, weather, or an order status — the model picks the right function automatically.

```bash
python project4_function_calling.py
```

Try these prompts:
- "What time is it?"
- "What's the weather in Tokyo?"
- "What's the status of order 12345?"
- "Tell me a joke" (no function called)

## What You Should Understand After Day 1

- **Tokens** — LLMs process text as token chunks (~4 chars each). You pay per token.
- **Temperature** — 0.0 = deterministic, 1.0+ = creative/random.
- **Streaming** — Get tokens as they're generated. TTFT is when voice AI can start speaking.
- **Context window** — All messages must fit. Watch token count grow in Project 3.
- **Function calling** — The LLM decides *when* to use tools based on the user's intent.
