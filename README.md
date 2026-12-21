# Bangla AI Voice Agent

Bangla + English voice support assistant: speak in the browser, get a spoken reply. **Demo project — sample business data only.**

**Live Demo:** https://bangla-ai-voice-agent.onrender.com (Render free tier — first load may take ~50s to wake)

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

## Deployment (free tier)
Render/Railway/HF Spaces Docker deploy; HTTPS from the platform enables mic. SQLite history resets on ephemeral free tiers — use a persistent volume or Postgres for production. Verify live URL + mic before claiming a live demo.

## Roadmap
Server Whisper STT option · real business knowledge base · n8n handoff webhook · voice scenario packs for shops/courses.

## Author
Md. Roni Mahabub — AI Engineer | AI Automation Engineer, Bangladesh
GitHub: https://github.com/ronimahabub2021 · Portfolio: https://ronimahabub2021.github.io/Roni-Mahabub/
