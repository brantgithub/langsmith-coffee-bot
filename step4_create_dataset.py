"""
STEP 4 - Create a test dataset.

A "dataset" is just a list of example questions + what a good answer must contain.
Think of it like an answer key for an exam we'll give our bot in Step 5.

Run it once:   python step4_create_dataset.py
"""

from dotenv import load_dotenv
from langsmith import Client

load_dotenv()
client = Client()

DATASET_NAME = "coffee-bot-tests"

examples = [
    # inputs = what we ask the bot; outputs = what a correct answer must mention
    {"inputs": {"question": "When are you open on Saturday?"},       "outputs": {"must_mention": "8am"}},
    {"inputs": {"question": "What's the wifi password?"},           "outputs": {"must_mention": "receipt"}},
    {"inputs": {"question": "Is almond milk extra?"},               "outputs": {"must_mention": "0.50"}},
    {"inputs": {"question": "Are pets allowed?"},                   "outputs": {"must_mention": "patio"}},
    {"inputs": {"question": "My latte was wrong, what can I do?"},  "outputs": {"must_mention": "remake"}},
    {"inputs": {"question": "Do you sell bagels?"},                 "outputs": {"must_mention": "barista"}},
]

if client.has_dataset(dataset_name=DATASET_NAME):
    print(f"Dataset '{DATASET_NAME}' already exists - nothing to do.")
else:
    dataset = client.create_dataset(DATASET_NAME, description="Test questions for the Bean There coffee bot")
    client.create_examples(dataset_id=dataset.id, examples=examples)
    print(f"Created dataset '{DATASET_NAME}' with {len(examples)} examples.")

print("See it in LangSmith under: Datasets & Experiments.")
