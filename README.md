# Bangla AI Voice Agent

Bangla + English voice support assistant: speak in the browser, get a spoken reply. **Demo project — sample business data only.**

## Problem → Solution → Result
**Problem:** Many Bangladeshi customers are more comfortable speaking Bangla than typing English support forms, and paid voice APIs are a barrier for small businesses.
**Solution:** Free browser Web Speech API for speech-to-text (bn-BD/en-US) and text-to-speech, with a FastAPI chat brain that understands Bangla script, Banglish, and English support intents (delivery, price, order status, returns, course, human handoff).
**Result:** A working, testable voice-support demo that runs with **zero API keys**, keeps conversation history, and documents exactly where paid/server voice would plug in. No real customers, orders, or metrics are claimed.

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

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# open http://localhost:8000  (mic works on localhost; deployed site needs HTTPS)
```
Docker: `docker compose up --build`

## API
| Endpoint | Purpose |
|---|---|
| `POST /api/v1/chat` | `{message, session_id, language?}` → reply, language, intent, tts_lang, needs_human |
| `GET /api/v1/history/{session_id}` | conversation history |
| `GET /api/v1/stats` | message/session/handoff counts |
| `GET /health`, `GET /docs` | health, OpenAPI |

## Voice limits (read before demoing)
- **Chrome/Edge recommended.** `SpeechRecognition` support varies in Safari/Firefox; text input always works.
- Microphone requires **HTTPS or localhost** + user permission.
- Bangla TTS quality depends on voices installed in the user's browser/OS; if no bn voice exists, reply still shows as text.
- No audio reaches this server — only transcript text. Browser vendors may process recognition audio per their own policies.
- Server STT (Whisper/Groq) and premium TTS (ElevenLabs) are documented in `docs/voice-tech-options.md`, **not** faked here.

## Brain & data honesty
Rule-based intents in `app/brain.py` with clearly labelled demo/sample prices/policies. It never quotes real prices or order status. Optional LLM: set `GEMINI_API_KEY`/`OPENAI_API_KEY` in `.env` and wire `app/llm.py` (stub returns None by default; rules always work).

## Tests
```bash
python -m pytest -q
```
Measured 2026-12-24: **10/10 pytest tests pass.**

## Evaluation (measured 2026-12-24)

```bash
python evals/run_evals.py
```

25 labelled prompts in [`evals/cases.json`](evals/cases.json) — Bangla
script, English, and Banglish (Roman Bangla) — run against the real
`/api/v1/chat` endpoint, checking intent, language mirroring, human-handoff
flag, `tts_lang` consistency, and demo labelling. **Scope: this evaluates
the text brain only.** It says nothing about microphone capture, browser
speech-to-text accuracy, or TTS voice quality, which depend on the user's
browser/OS.

| Group | Result (all checks) |
|---|---|
| Bangla script | 7/8 = 87.5% |
| English | 8/9 = 88.9% |
| Banglish | 6/8 = 75.0% |
| Intent accuracy | 22/25 = 88.0% |
| Language-mirroring accuracy | 24/25 = 96.0% |
| **Overall** | **21/25 = 84.0%** |

The eval found and fixed two real bugs (before: 19/25): substring matching
made "hi" fire inside "this" (any question containing "this" became a
greeting), and first-match intent ordering let a generic phrase beat a
specific one — now ASCII keywords match on word boundaries and the longest
matched keyword wins. The 4 remaining failures are keyword-coverage limits,
kept visible instead of teaching to the test: exchange phrasing in Bangla
and English ("বদলে দিতে পারবেন?", "exchange this item"), Banglish "ferot"
without "taka", and an unknown-topic Banglish prompt whose words are not in
the language-detection list (answered with the English fallback). Expanding
synonym coverage and re-testing on fresh cases is the roadmap fix.

## Deployment (free tier)
Render/Railway/HF Spaces Docker deploy; HTTPS from the platform enables mic. SQLite history resets on ephemeral free tiers — use a persistent volume or Postgres for production. Verify live URL + mic before claiming a live demo.

## Roadmap
Server Whisper STT option · real business knowledge base · n8n handoff webhook · voice scenario packs for shops/courses.

## Author
Md. Roni Mahabub — AI Engineer | AI Automation Engineer, Bangladesh
GitHub: https://github.com/ronimahabub2021 · Portfolio: https://ronimahabub2021.github.io/Roni-Mahabub/
