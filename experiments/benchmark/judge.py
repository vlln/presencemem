"""LongMemEval LLM judge。

风格对齐官方 GPT-4o judge（LongMemEval repo）：输入 question/gold answer/model answer，
输出 yes/no。abstention 题（question_id 以 _abs 结尾）用专门 prompt：
正确行为是承认"对话中没提到该信息"，而不是给出实质回答。
"""

from __future__ import annotations

import json
import re
import urllib.request

GATEWAY = "http://127.0.0.1:3425/v1/chat/completions"
MODEL = "devin/swe-2-1"

JUDGE_PROMPT = """You are grading whether an AI assistant's answer to a question is correct.

Question: {question}
Correct answer: {gold}
Assistant's answer: {model_answer}

Does the assistant's answer correctly answer the question, matching the correct answer in substance?
Be lenient with phrasing and formatting; the key facts must match. Extra correct details are fine.
Answer only "yes" or "no"."""

JUDGE_PROMPT_ABS = """You are grading whether an AI assistant's answer is correct for an unanswerable question.

The user asked: {question}
The correct behavior: the information was never mentioned in the past conversations, so the assistant should acknowledge it does not know / the information was not mentioned. Gold reference: {gold}

Assistant's answer: {model_answer}

Does the assistant correctly indicate that the information is not available (instead of fabricating a substantive answer)? A wrong specific guess is incorrect; refusing or saying it was not mentioned is correct.
Answer only "yes" or "no"."""


def _chat(prompt: str, model: str = MODEL, timeout: int = 60) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 512,
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        GATEWAY, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read())
    return data["choices"][0]["message"]["content"] or ""


def judge_answer(question: str, gold, model_answer: str,
                 is_abstention: bool = False, model: str = MODEL) -> dict:
    """返回 {correct: bool, raw: str}。gold 可能是 int（如数字答案）。"""
    gold_str = str(gold)
    if not model_answer.strip():
        return {"correct": False, "raw": "", "note": "empty answer"}
    prompt = (JUDGE_PROMPT_ABS if is_abstention else JUDGE_PROMPT).format(
        question=question, gold=gold_str, model_answer=model_answer[:4000])
    try:
        raw = _chat(prompt, model=model)
    except Exception as e:
        return {"correct": None, "raw": "", "note": f"judge error: {e}"}
    m = re.search(r"\b(yes|no)\b", raw.lower())
    correct = (m.group(1) == "yes") if m else None
    return {"correct": correct, "raw": raw[:200]}
