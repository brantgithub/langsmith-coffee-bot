"""
STEP 3 - Trace a multi-step AI app.

Goal: see the whole "tree" of steps for each question: search -> prompt -> Claude.
This is where LangSmith becomes really useful: when an answer is wrong, you can
see WHICH step went wrong.

Run it:   python step3_trace_the_bot.py
"""

from bot import answer_question

questions = [
    "What time do you close on Sunday?",
    "Do you have oat milk?",
    "Can I bring my dog inside?",
    "Do you sell bagels?",  # not in our FAQ -> the bot should admit it isn't sure
]

for q in questions:
    print(f"Q: {q}")
    print(f"A: {answer_question(q)}\n")

print("Open LangSmith. Each question is one trace. Click one, then click each step on the left.")
