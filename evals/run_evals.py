"""Eval for the rule-based chat brain (text in, text out).

25 prompts in evals/cases.json: Bangla script, English, and Banglish
(Roman Bangla). Each case checks intent, detected language (language
mirroring), human-handoff flag, tts_lang consistency, and — where relevant —
that the reply keeps its demo/sample labelling.

IMPORTANT SCOPE: this evaluates the text brain only. It says nothing about
microphone capture, browser speech-to-text accuracy, or text-to-speech
voice quality, which depend on the user's browser/OS (see README).

Run: python evals/run_evals.py   (no API key needed; LLM stub stays off)
"""
import json
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "eval.db")
for var in ("GEMINI_API_KEY", "OPENAI_API_KEY"):
    os.environ.pop(var, None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
cases = json.loads((Path(__file__).parent / "cases.json").read_text())

group = defaultdict(lambda: [0, 0])       # language group -> [passed, total]
intent_ok = lang_ok = 0

for case in cases:
    body = client.post("/api/v1/chat", json={
        "message": case["message"], "session_id": "eval"}).json()
    checks = {
        "intent": body["intent"] == case["expect_intent"],
        "language": body["language"] == case["expect_language"],
        "needs_human": body["needs_human"] == case["expect_needs_human"],
        "tts_lang": body["tts_lang"] == ("bn-BD" if body["language"] == "bn" else "en-US"),
        "demo_label": body["demo"] is True,
    }
    if "expect_reply_contains" in case:
        checks["reply_contains"] = case["expect_reply_contains"] in body["reply"]
    passed = all(checks.values())
    intent_ok += checks["intent"]
    lang_ok += checks["language"]
    group[case["group"]][0] += passed
    group[case["group"]][1] += 1
    failed = [k for k, v in checks.items() if not v]
    print(f"[{'PASS' if passed else 'FAIL'}] {case['id']:14s} "
          f"intent={body['intent']} lang={body['language']} "
          f"human={body['needs_human']}"
          + (f"  failed={failed} expected_intent={case['expect_intent']}" if failed else ""))

total_pass = sum(v[0] for v in group.values())
total = sum(v[1] for v in group.values())
print(f"\nCases: {total}")
for name in ("bangla", "english", "banglish"):
    passed, n = group[name]
    print(f"  {name:9s} {passed}/{n} = {passed / n:.1%}")
print(f"Intent accuracy: {intent_ok}/{total} = {intent_ok / total:.1%}")
print(f"Language-mirroring accuracy: {lang_ok}/{total} = {lang_ok / total:.1%}")
print(f"Overall (all checks): {total_pass}/{total} = {total_pass / total:.1%}")
