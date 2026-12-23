# Bangla AI Voice Agent

Bangla + English voice support assistant: speak in the browser, get a spoken reply — in the language you spoke.

**[▶ Live demo](https://bangla-ai-voice-agent.onrender.com)** (Render free tier — first load may take ~50s; microphone needs Chrome/Edge) · [Demo video](demo/demo-video.mp4)

> **Headline result (measured 2026-12-24):** text-brain eval **21/25 = 84.0%** across Bangla script, English and Banglish prompts; language mirroring **24/25 = 96.0%**. The eval found and fixed two real bugs (19/25 → 21/25).
>
> **Demo project — sample business data only.** No real customers, orders, prices or metrics are claimed. Stack: FastAPI rule brain · browser Web Speech API (STT/TTS) · SQLite history · Docker. **Zero API keys required.**

## The problem

Many Bangladeshi customers are more comfortable speaking Bangla — or Banglish, Bangla written in Roman letters — than typing English support forms. For a small shop or course provider, paid voice APIs (per-minute STT/TTS) are a real barrier, and an English-only chatbot simply misses how customers actually talk: delivery charge, order status, price, returns, "manush er sathe kotha bolbo" (let me talk to a human).

## What I built

- **Speak or type** in Bangla script, Banglish, or English; the reply comes back in the same language, as text and spoken audio.
- **Support intents** a small business actually gets: delivery, price, order status, returns/exchange, course info, and human handoff (`needs_human` flag).
- **Conversation history** per session, with stats and handoff counts.
- **Honest demo data:** prices and policies are clearly labelled sample data; the agent never quotes a real price or order status.
- A documented upgrade path to server voice in [docs/voice-tech-options.md](docs/voice-tech-options.md) — documented, not faked.

## Architecture

```mermaid
flowchart LR
    U[User speaks Bangla/English] --> B[Browser Web Speech API STT<br/>bn-BD / en-US, Chrome best]
    B -->|transcript text only| API[FastAPI /api/v1/chat]
    T[Text input fallback] --> API
    API --> BRAIN[Rule brain: intent + language<br/>demo/sample business data]
    BRAIN -. optional env key .-> LLM[Gemini/OpenAI optional]
    API --> DB[(SQLite history)]
    API -->|reply + tts_lang| TTS[Browser speechSynthesis TTS]
    TTS --> U
```

Diagram source: [docs/architecture.mmd](docs/architecture.mmd). No audio reaches the server — only transcript text. The brain detects language (Bangla script / Banglish / English), matches intent, and returns the reply with the TTS language to speak it in.

## Key decisions & tradeoffs

- **Browser Web Speech instead of Whisper + paid TTS.** Free, zero keys, works today for a small business demo. The tradeoff is real: recognition and Bangla voice quality depend on the user's browser/OS, and Safari/Firefox support varies. Server STT (Whisper/Groq) and premium TTS are the documented next step, not a hidden claim.
- **Rule-based brain instead of an LLM by default.** Predictable, free, and it cannot wander outside the labelled demo data or invent a price. An LLM stub (`app/llm.py`) exists for when a key is provided; rules always work without one.
- **Banglish as a first-class language.** Roman-Bangla keywords and language detection, because that is how a large share of Bangladeshi users actually type and speak to support.
- **Text fallback always works.** Microphone needs HTTPS/localhost and permission; typing never breaks. A voice demo that dies without mic permission proves nothing.

## Measured results (2026-12-24)

25 labelled prompts in [`evals/cases.json`](evals/cases.json) — Bangla script, English, Banglish — run against the real `/api/v1/chat` endpoint, checking intent, language mirroring, human-handoff flag, `tts_lang` consistency, and demo labelling. Reproduce: `python evals/run_evals.py`

> **Scope, stated plainly:** this evaluates the **text brain only**. It says nothing about microphone capture, browser speech-to-text accuracy, or TTS voice quality — those depend on the user's browser/OS and I have not measured them, so I do not quote a number for them.

| Group | Result (all checks) |
|---|---|
| Bangla script | 7/8 = 87.5% |
| English | 8/9 = 88.9% |
| Banglish | 6/8 = 75.0% |
| Intent accuracy | 22/25 = 88.0% |
| Language-mirroring accuracy | 24/25 = 96.0% |
| **Overall** | **21/25 = 84.0%** |

Pytest: **10/10 pass** (`python -m pytest -q`).

## What broke, and what I learned

The eval earned its keep: it found **two real bugs** (19/25 before the fix). Substring matching made "hi" fire inside "this" — any question containing "this" became a greeting. And first-match intent ordering let a generic phrase beat a specific one. Fix: ASCII keywords match on word boundaries, and the longest matched keyword wins.

The 4 remaining failures are keyword-coverage limits, kept visible instead of teaching to the test: exchange phrasing in Bangla and English ("বদলে দিতে পারবেন?", "exchange this item"), Banglish "ferot" without "taka", and an unknown-topic Banglish prompt whose words are not in the language-detection list (answered with the English fallback). Adding the eval's own words would inflate the score and prove nothing; expanding synonym coverage and re-testing on fresh cases is the roadmap fix.

## Honest limitations

- **Not Whisper, not a natural Bangla voice.** Speech recognition and synthesis are the browser's; Bangla TTS quality depends on voices installed on the user's device, and if no Bangla voice exists the reply still shows as text.
- **Chrome/Edge recommended.** `SpeechRecognition` support varies in Safari/Firefox. Microphone requires HTTPS or localhost plus user permission.
- Browser vendors may process recognition audio per their own policies; this server only receives transcript text.
- Rule brain covers known support intents; out-of-vocabulary questions fall back or hand off to a human — by design, but it is a coverage limit (Banglish 6/8 shows it).
- SQLite history resets on ephemeral free tiers; use a persistent volume or Postgres for production.

## Roadmap

Server Whisper STT option · real business knowledge base (with the RAG assistant) · n8n handoff webhook · synonym coverage expansion with fresh-case re-test · voice scenario packs for shops/courses.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# open http://localhost:8000 (mic works on localhost; deployed site needs HTTPS)
```

Docker: `docker compose up --build`

## API

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/chat` | `{message, session_id, language?}` → reply, language, intent, tts_lang, needs_human |
| `GET /api/v1/history/{session_id}` | conversation history |
| `GET /api/v1/stats` | message/session/handoff counts |
| `GET /health`, `GET /docs` | health, OpenAPI |

## Environment

See [.env.example](.env.example). Optional `GEMINI_API_KEY` / `OPENAI_API_KEY` enable wiring `app/llm.py` (stub returns None by default; rules always work). Deployment: Render/Railway/HF Spaces Docker; platform HTTPS enables the microphone.

## Author

Md. Roni Mahabub — AI Engineer | AI Automation Engineer, Bangladesh ·
[GitHub](https://github.com/ronimahabub2021) ·
[LinkedIn](https://www.linkedin.com/in/ronimahabub) ·
[Portfolio](https://ronimahabub2021.github.io/Roni-Mahabub/)
