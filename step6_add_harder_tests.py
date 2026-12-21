"""
STEP 6a - Make the exam harder.

Our bot scored 6/6, which usually means the test is too easy. These new questions
use words that are NOT in the bot's keyword lists ("puppy" instead of "dog", etc.),
so they test the bot's weak spot: its very simple search.

Run it once:   python step6_add_harder_tests.py
Then re-run:   python step5_evaluate.py
"""

from dotenv import load_dotenv
from langsmith import Client

load_dotenv()
client = Client()

DATASET_NAME = "coffee-bot-tests"

harder_examples = [
    {"inputs": {"question": "Can I bring my puppy?"},                     "outputs": {"must_mention": "patio"}},
    {"inputs": {"question": "Can I get online here?"},                    "outputs": {"must_mention": "receipt"}},
    {"inputs": {"question": "When do you shut on Saturdays?"},            "outputs": {"must_mention": "4pm"}},
    {"inputs": {"question": "My drink tastes bad, can I get a new one?"}, "outputs": {"must_mention": "remake"}},
]

# Only add questions that aren't in the dataset yet (so running this twice is safe).
existing = {ex.inputs["question"] for ex in client.list_examples(dataset_name=DATASET_NAME)}
new = [ex for ex in harder_examples if ex["inputs"]["question"] not in existing]

if new:
    client.create_examples(dataset_name=DATASET_NAME, examples=new)
    print(f"Added {len(new)} harder examples. The dataset now has {len(existing) + len(new)}.")
else:
    print("The harder examples are already in the dataset - nothing to do.")
