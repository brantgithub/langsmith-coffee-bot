# ☕ Observing & Evaluating an LLM App with LangSmith

A small, fully working project that shows how to **trace, debug and evaluate** an AI application
using [LangSmith](https://smith.langchain.com) and [Claude](https://platform.claude.com).

The app is a customer-support bot for a fictional coffee shop, *Bean There*.
It answers questions with a 3-step pipeline, and every step is recorded in LangSmith:

```
Coffee shop bot (parent trace)
├── Find relevant FAQs   (retriever: keyword search over a small knowledge base)
├── Build prompt         (combines the question + matching facts)
└── Ask Claude           (LLM call: tokens, latency and cost are captured)
```

## What this project demonstrates

- **Tracing** with `@traceable` and `wrap_anthropic`: nested, step-by-step visibility into every request
- **Debugging**: finding whether a bad answer came from retrieval or from the model
- **Datasets**: a versioned set of test questions with reference answers
- **Automated evaluation** with two evaluator types:
  - a deterministic code check (`mentions_key_fact`)
  - an **LLM-as-judge** grader (`is_friendly_and_short`)
- **Experiment comparison**: measuring whether a prompt change actually improved quality (v1 vs v2)

## Screenshots

| Trace tree | Evaluation results | v1 vs v2 comparison |
|---|---|---|
| ![trace](screenshots/trace.png) | ![experiment](screenshots/experiment.png) | ![compare](screenshots/compare.png) |

## Results

| Experiment | Dataset | Change | mentions_key_fact | is_friendly_and_short |
|---|---|---|---|---|
| coffee-bot-v1 | 6 basic questions | baseline | 6/6 | 6/6 |
| coffee-bot-v1 | 10 questions (+4 harder) | none: same bot, harder test | 7/10 * | 10/10 |
| coffee-bot-v2 | 10 questions | expanded retrieval keywords | **10/10** | 10/10 |

\* Really 6/10. One answer passed the keyword check by accident: it said it was *"not sure about our remake policy"*, so the word "remake" matched. This is a good reminder that automated graders need spot-checking too.

**What happened:** the original bot scored perfectly on easy questions. The harder questions used words its keyword search didn't know ("puppy", "online", "shut"), so the retriever returned nothing and the bot said "I'm not sure". The traces showed the failure was in **retrieval, not the LLM**, so the fix went into the search step, and v2 recovered to 10/10.

**Limitation:** v2's fix adds the exact words the test uses, which risks "teaching to the test". A production version would use semantic search (embeddings) and test on held-out questions the fix never saw.

## Project structure

| File | What it does |
|---|---|
| `step1_hello_trace.py` | First trace on plain Python functions (no AI, free) |
| `step2_first_llm_trace.py` | Traces a single Claude call |
| `bot.py` | The coffee-shop support bot (3-step traced pipeline) |
| `step3_trace_the_bot.py` | Runs the bot on sample questions |
| `step4_create_dataset.py` | Creates the `coffee-bot-tests` dataset |
| `step5_evaluate.py` | Runs an experiment with two evaluators |
| `step6_add_harder_tests.py` | Adds 4 harder questions that expose the retrieval weakness |
| `GUIDE.md` | Beginner-friendly step-by-step walkthrough |

## Run it yourself

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your LangSmith + Anthropic keys
python step1_hello_trace.py
```

Full walkthrough: see **[GUIDE.md](GUIDE.md)**.

## Tech

Python · LangSmith SDK · Anthropic Python SDK · Claude Opus 5.5

## What I learned

_Write 2–3 sentences in your own words. For example: what surprised you when you first saw a trace,
or what the v1→v2 comparison taught you._
