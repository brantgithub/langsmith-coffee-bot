"""
STEP 5 - Grade the bot automatically (an "evaluation" or "experiment").

LangSmith runs the bot on every question in the dataset, then uses "evaluators"
(little grading functions) to score each answer. You get a score table in the UI.

We use two graders:
  1. mentions_key_fact  - plain Python: does the answer contain the key fact?
  2. is_friendly_and_short - "LLM-as-judge": we ask Claude to grade the tone.

Run it:   python step5_evaluate.py
"""

from dotenv import load_dotenv
import anthropic
from langsmith import Client

from bot import answer_question, VERSION

load_dotenv()
ls_client = Client()
judge = anthropic.Anthropic()


# The function LangSmith will test. It receives the dataset "inputs".
def target(inputs: dict) -> dict:
    return {"answer": answer_question(inputs["question"])}


# Grader 1: simple code check. Returns True (pass) or False (fail).
def mentions_key_fact(outputs: dict, reference_outputs: dict) -> bool:
    return reference_outputs["must_mention"].lower() in outputs["answer"].lower()


# Grader 2: ask Claude to judge the answer.
def is_friendly_and_short(inputs: dict, outputs: dict) -> bool:
    response = judge.messages.create(
        model="claude-opus-5-5",
        max_tokens=1000,
        output_config={"effort": "low"},
        messages=[{
            "role": "user",
            "content": (
                "You are grading a coffee shop support bot.\n"
                f"Customer asked: {inputs['question']}\n"
                f"Bot answered: {outputs['answer']}\n\n"
                "Is the answer friendly AND at most 2 sentences? Reply with only YES or NO."
            ),
        }],
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    return text.strip().upper().startswith("YES")


results = ls_client.evaluate(
    target,
    data="coffee-bot-tests",
    evaluators=[mentions_key_fact, is_friendly_and_short],
    experiment_prefix=f"coffee-bot-{VERSION}",  # e.g. "coffee-bot-v1" (VERSION lives in bot.py)
    max_concurrency=2,
)

print("\nDone! Open LangSmith -> Datasets & Experiments -> coffee-bot-tests to see the scores.")
