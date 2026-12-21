"""
STEP 2 - Trace a real AI call.

Goal: see the exact prompt sent to Claude, the answer, how many tokens it used,
how long it took, and roughly what it cost.

Run it:   python step2_first_llm_trace.py
"""

import sys
from dotenv import load_dotenv
import anthropic
from langsmith.wrappers import wrap_anthropic

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")  # lets Windows print emoji in Claude's answers

# Normal Anthropic client, wrapped so LangSmith records every call.
client = wrap_anthropic(anthropic.Anthropic())

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=2000,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content": "Explain what LangSmith is to a 10-year-old, in 2 sentences."}],
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print("\nNow open LangSmith and click the newest trace. Look for: input, output, tokens, latency.")
