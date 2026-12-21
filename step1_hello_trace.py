"""
STEP 1 - Your very first trace (no AI needed, costs nothing).

Goal: see that LangSmith records what your functions receive and return.

Run it:   python step1_hello_trace.py
Then open https://smith.langchain.com -> Tracing -> your project.
"""

from dotenv import load_dotenv
from langsmith import traceable

load_dotenv()  # loads LANGSMITH_API_KEY etc. from your .env file


@traceable  # <- this single line is the magic. It "records" the function.
def make_greeting(name: str) -> str:
    return f"Hello, {name}! Welcome to LangSmith."


@traceable
def shout(text: str) -> str:
    return text.upper() + "!!!"


@traceable(name="My first pipeline")
def greet_loudly(name: str) -> str:
    greeting = make_greeting(name)  # this shows up as a "child" step
    return shout(greeting)          # and so does this one


if __name__ == "__main__":
    result = greet_loudly("World")
    print(result)
    print("\nDone! Now go look at the trace in LangSmith (it can take ~5 seconds to appear).")
