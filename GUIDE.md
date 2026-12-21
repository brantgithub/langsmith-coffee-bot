# LangSmith for Absolute Beginners: Step-by-Step Guide

No experience needed. Do the steps in order. Each one takes 5–15 minutes.

---

## Part 0: What is LangSmith, in plain English?

When you build an app with an AI model (like Claude or ChatGPT), the AI is a **black box**.
You send text in, text comes out. If the answer is bad, you don't know why.

**LangSmith is like a flight recorder for AI apps.** It records:

| What it records | Why you care |
|---|---|
| Every input and output | See *exactly* what the AI was told and what it said |
| Every step of your app | Find *which* step broke |
| Time and tokens (≈ cost) | Spot slow or expensive calls |
| Test scores | Prove a change made the app *better*, not worse |

Four words you'll see everywhere:

- **Trace**: one complete recording of your app handling one request.
- **Run**: one step inside a trace (a trace is a tree of runs).
- **Dataset**: a list of test questions plus the answers you expect.
- **Experiment / Evaluation**: running your app on a dataset and scoring it automatically.

---

## Part 1: One-time setup

### 1.1 Create a LangSmith account (free)
1. Go to **https://smith.langchain.com** and sign up. The free "Developer" plan is enough.
2. Click the **⚙️ Settings** icon (bottom left), open **API Keys**, then click **Create API Key**.
3. Copy the key (it starts with `lsv2_...`). Keep it secret, like a password.

### 1.2 Get access to Claude (the AI model)
1. Go to **https://platform.claude.com** and create an account. This is separate from a claude.ai chat account.
2. Add a few dollars of credit under **Billing**. This whole tutorial costs well under $1.
3. Under **API Keys**, create a key and copy it (it starts with `sk-ant-...`).

> If you have Anthropic's `ant` command-line tool installed, you can run `ant auth login` instead of making a key. Then delete the `ANTHROPIC_API_KEY` line from `.env`.
> If you use Claude Code: should it warn you that its own `/login` is expiring, run `/login` before you continue. Otherwise Claude Code may switch to this API sign-in on its own and bill your Console account.

### 1.3 Install Python stuff
Open **PowerShell** in this project folder (in File Explorer, type `powershell` in the address bar and press Enter). Then run:

```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pip install -r requirements.txt
```

- Line 1 creates a private "box" for this project's libraries (a *virtual environment*).
- Line 2 turns the box on. You'll see `(.venv)` at the start of the line. **Do this every time you open a new PowerShell window.**
- Line 3 installs LangSmith, the Claude library, and a helper that reads your keys.

> If line 2 shows a red error about "running scripts is disabled", run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and try again.

### 1.4 Add your keys
1. Copy `.env.example` and rename the copy to **`.env`**.
2. Open `.env` in Notepad. Paste your two keys where it says `paste-...-here`. Save.

`.gitignore` already stops `.env` from being uploaded to GitHub. **Never put keys directly in your code.**

---

## Part 2: The lessons

### Step 1: Your first trace (free, no AI)
```powershell
python step1_hello_trace.py
```
Now open smith.langchain.com, click **Tracing** (or **Projects**), and open **coffee-bot**.

✅ **What to look for:** one trace called **"My first pipeline"**. Click it. On the left there's a little tree:
`My first pipeline → make_greeting → shout`. Click each one to see its **Input** and **Output**.

🧠 **What you learned:** putting `@traceable` above a function records it. Functions called inside it show up nested underneath.

---

### Step 2: Trace a real AI call
```powershell
python step2_first_llm_trace.py
```
✅ **What to look for:** a trace named **ChatAnthropic**. Open it and find:
- the **exact message** sent to Claude
- Claude's **reply**
- **tokens** (how much text went in and out, which is what you pay for)
- **latency** (how many seconds it took)

🧠 **What you learned:** `wrap_anthropic(client)` records every AI call automatically. You don't change anything else.

---

### Step 3: Trace a multi-step app
Open `bot.py` and skim it. It's a tiny support bot for a fake coffee shop. It works in 3 steps:
**find matching FAQs → build a prompt → ask Claude.** Then run:
```powershell
python step3_trace_the_bot.py
```
✅ **What to look for:** 4 traces, one per question. Open the **"Do you sell bagels?"** trace:
1. Click **Find relevant FAQs**. The output is an **empty list**, because we have no FAQ about bagels.
2. Click **Build prompt**. You'll see `(no matching FAQ found)`.
3. Click **Ask Claude**. It correctly says it isn't sure.

🧠 **What you learned:** this is **debugging with traces**. If the bot gave a weird answer, you'd look at each step to find out whether the *search* failed or the *AI* failed. Without LangSmith you'd be guessing.

🎯 **Try it:** in the LangSmith trace list, filter by the tag `coffee-bot`. Tags and metadata (`version: v1`) help you find traces later.

---

### Step 4: Make a test dataset
```powershell
python step4_create_dataset.py
```
✅ **What to look for:** under **Datasets & Experiments** there's a new dataset, **coffee-bot-tests**, with 6 examples. Each one has a question (input) and a key fact the answer must mention (reference output).

🧠 **What you learned:** a dataset is your **answer key**. You write it once and reuse it every time you change the bot.

---

### Step 5: Automatically grade your bot
```powershell
python step5_evaluate.py
```
✅ **What to look for:** open **coffee-bot-tests**, then the **Experiments** tab. You'll see an experiment named `coffee-bot-v1-...` with two score columns:
- **mentions_key_fact**: did the answer contain the right fact? (graded by plain Python)
- **is_friendly_and_short**: is it friendly and short? (graded by Claude acting as a judge, called **"LLM-as-judge"**)

Click any row to see the full trace behind that score.

🧠 **What you learned:** **evaluation** turns "I *think* my bot is good" into "my bot scores 6/6".

---

### Step 6 (the important one): Improve and compare
This is the loop real AI engineers repeat every day.

A perfect score usually means the test is too easy. So first make the test harder, then fix the bot, then prove the fix worked.

1. **Make the exam harder.** Run `python step6_add_harder_tests.py`. It adds 4 questions that use words the bot's search doesn't know, like "puppy" instead of "dog".
2. **Re-test the old bot.** Run `python step5_evaluate.py`. The v1 bot's score **drops** (7/10 in our run), because its keyword search can't find the right facts.
3. **Fix the bot.** In `bot.py`, add the missing words to each FAQ's `keywords` list. Then change `VERSION = "v1"` to `VERSION = "v2"` at the top. The experiment name follows the version automatically.
4. **Re-test the new bot.** Run `python step5_evaluate.py` again (10/10 in our run).
5. **Compare.** In LangSmith, open **coffee-bot-tests → Experiments**, tick the **v1 run with 10 examples** and the **v2** run, and click **Compare**. Green means better, red means worse.

🧠 **What you learned:** you can now **prove** a change helped. That's the main skill to show off.

⚠️ **Two honest lessons from our run:**
- **Graders can be fooled.** In v1, "My drink tastes bad" *passed* even though the bot said it was *"not sure about our remake policy"*. The word "remake" was in the answer, so the simple check said yes. Always read some answers yourself.
- **Watch out for "teaching to the test".** We added exactly the words our test uses, so of course v2 passes. A customer asking about their "pooch" would still fail. Real apps fix the root cause with smarter search (called *embeddings*), and keep some test questions back to check the fix works on questions it hasn't seen.

---

## Part 3: Put it on GitHub

1. Create a free account at **https://github.com**.
2. Click **+**, then **New repository**. Name it e.g. `langsmith-coffee-bot`. Keep it **Public**. **Don't** tick "Add a README" (you already have one). Click **Create repository**.
3. In PowerShell, inside this folder, run these one at a time (replace `YOUR-USERNAME`):

```powershell
git init
```
```powershell
git add .
```
```powershell
git status
```
⚠️ **Check the list `git status` prints. `.env` must NOT be in it.** If it is, stop and ask for help.
```powershell
git commit -m "LangSmith beginner project: tracing and evaluating a Claude support bot"
```
```powershell
git branch -M main
```
```powershell
git remote add origin https://github.com/YOUR-USERNAME/langsmith-coffee-bot.git
```
```powershell
git push -u origin main
```

### Add screenshots (makes it 10× more impressive)
Take screenshots (`Win + Shift + S`) of:
1. the trace tree from Step 3,
2. the experiment scores from Step 5,
3. the v1 vs v2 comparison from Step 6.

Save them in a folder called `screenshots/` as `trace.png`, `experiment.png`, `compare.png`.
The README already links to those names. Then run `git add .`, then `git commit -m "Add screenshots"`, then `git push`.

⚠️ Before you share a screenshot, check that no API key is visible in it.

---

## Part 4: Post on LinkedIn
Open `LINKEDIN_POST.md`, edit the bracketed bits, and attach your best screenshot (the comparison view works best).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| No traces appear | Check `.env` has `LANGSMITH_TRACING=true` and the right key. Wait 10 seconds and refresh. |
| `401` / `authentication` error | A key is wrong or has extra spaces. Copy it again. |
| `credit balance is too low` | Add credit under Billing at platform.claude.com. |
| `ModuleNotFoundError` | You forgot `.\.venv\Scripts\Activate.ps1` in this window. |
| Traces in wrong project | `LANGSMITH_PROJECT` in `.env` decides the project name. |
| `403 Forbidden` from LangSmith, or nothing shows | Your account may be on another server. Look at your browser address bar: for `eu.smith.langchain.com` or `aws.smith.langchain.com`, uncomment the matching `LANGSMITH_ENDPOINT` line in `.env`. |
