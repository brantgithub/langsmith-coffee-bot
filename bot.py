"""
bot.py - the little app we will observe with LangSmith.

It's a tiny customer-support bot for a made-up coffee shop, "Bean There".
It works in 3 steps (this is called a "pipeline"):

    1. find_relevant_faqs()  -> look up which FAQ entries match the question
    2. build_prompt()        -> turn the question + FAQs into instructions for the AI
    3. ask_claude()          -> send it to Claude and get an answer

Every function has @traceable on top. That one line is what makes the step
show up in LangSmith, nested inside the step that called it.
"""

import sys
from dotenv import load_dotenv
import anthropic
from langsmith import traceable
from langsmith.wrappers import wrap_anthropic

load_dotenv()  # reads your keys from the .env file
sys.stdout.reconfigure(encoding="utf-8")  # lets Windows print emoji in Claude's answers

MODEL = "claude-opus-5-5"
VERSION = "v2"  # bump this every time you change the bot, so experiments are easy to tell apart

# wrap_anthropic() = "record every call this client makes in LangSmith".
# You still use the client exactly like normal.
client = wrap_anthropic(anthropic.Anthropic())

# Our "knowledge base". In a real app this might be a database or documents.
FAQS = [
    {"topic": "hours", "keywords": ["open", "close", "hours", "time", "sunday", "weekend",
                                    "saturday", "shut", "weekday", "monday", "friday"],  # v2: added
     "answer": "We're open Monday-Friday 7am-6pm and Saturday-Sunday 8am-4pm."},
    {"topic": "wifi", "keywords": ["wifi", "wi-fi", "internet", "password",
                                   "online", "wireless", "laptop"],  # v2: added
     "answer": "Free Wi-Fi! The network is 'BeanThere-Guest' and the password is on your receipt."},
    {"topic": "milk", "keywords": ["milk", "oat", "almond", "soy", "dairy", "vegan"],
     "answer": "We offer whole, skim, oat, almond and soy milk. Plant milks cost $0.50 extra."},
    {"topic": "pets", "keywords": ["dog", "dogs", "pet", "pets", "cat",
                                   "puppy", "puppies", "animal"],  # v2: added
     "answer": "Dogs are welcome on our patio, and we have free puppy cups!"},
    {"topic": "refunds", "keywords": ["refund", "wrong", "mistake", "return", "money back",
                                      "bad", "new one", "replace"],  # v2: added
     "answer": "If your order isn't right, tell the barista and we'll remake it or refund you."},
]


@traceable(name="Find relevant FAQs", run_type="retriever")
def find_relevant_faqs(question: str) -> list[dict]:
    """Super simple search: keep FAQs whose keywords appear in the question."""
    q = question.lower()
    return [faq for faq in FAQS if any(word in q for word in faq["keywords"])]


@traceable(name="Build prompt")
def build_prompt(question: str, faqs: list[dict]) -> str:
    if faqs:
        facts = "\n".join(f"- {faq['answer']}" for faq in faqs)
    else:
        facts = "(no matching FAQ found)"
    return (
        "You are the friendly support assistant for the coffee shop 'Bean There'.\n"
        "Answer the customer in 1-2 short sentences using ONLY the facts below.\n"
        "If the facts don't answer the question, say you're not sure and suggest "
        "they ask a barista.\n\n"
        f"Facts:\n{facts}\n\nCustomer question: {question}"
    )


@traceable(name="Ask Claude")
def ask_claude(prompt: str) -> str:
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=2000,
        output_config={"effort": "low"},  # simple task -> low effort = faster & cheaper
        # If Claude ever declines a request, retry automatically on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        return "Sorry, I can't help with that one. Please ask a barista!"
    return "".join(block.text for block in response.content if block.type == "text")


@traceable(name="Coffee shop bot", tags=["coffee-bot"], metadata={"version": VERSION})
def answer_question(question: str) -> str:
    """The whole pipeline. This becomes the top-level ("parent") trace."""
    faqs = find_relevant_faqs(question)
    prompt = build_prompt(question, faqs)
    return ask_claude(prompt)


if __name__ == "__main__":
    print(answer_question("Can I bring my dog?"))
