# Voice technology options (honest comparison)

| Option | STT | TTS | Cost | Notes |
|---|---|---|---|---|
| **This project: Browser Web Speech API** | `SpeechRecognition` (bn-BD/en-US) | `speechSynthesis` | Free | Chrome/Edge best; Safari/Firefox support varies; mic needs HTTPS or localhost + permission; recognition may use browser vendor servers — check your privacy needs; Bangla voice availability depends on OS/browser voices |
| Whisper API / Groq Whisper | Server-side upload audio | separate TTS needed | Free tier / low cost, changes often | Better accuracy, works any browser; needs API key + audio upload + latency; **not implemented here — integration path below** |
| ElevenLabs | — | High-quality TTS incl. Bangla voices | Paid | Best voice quality; do not use without budget approval |
| Local Whisper (faster-whisper) | On your machine | Piper/espeak | Free, hardware cost | 8GB RAM: tiny/base models only, slow on old CPU |

## Optional server STT integration path (not faked in this repo)
1. UI records with `MediaRecorder`, POSTs audio to a new `/api/v1/transcribe` endpoint.
2. Backend sends audio to Groq/OpenAI Whisper with key from env (never committed), returns transcript.
3. Transcript goes through existing `/api/v1/chat`. Add rate limiting + file-size/type validation first.
This repo deliberately does **not** ship a fake transcribe endpoint.
