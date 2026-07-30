# 🪄 Automated Copywriting & Tone Transformer

An AI-powered content generation system that transforms a raw product description into professional, platform-tailored marketing copy — using the official **OpenAI** or **Google Gemini** SDKs, dynamic prompt engineering, and a polished Streamlit dashboard.

---

## Overview

Give it a product name, a description, and a target audience — pick a platform, a tone, and a length — and the app builds a fully custom prompt behind the scenes and returns ready-to-publish marketing copy, formatted the way that platform actually expects it (Twitter/X gets a 280-character punch, Email gets Subject/Greeting/Body/CTA/Signature, TikTok gets Hook/Caption/Hashtags, and so on).

It's built as a real, working product — not a demo shell — with input validation, error handling, logging, session history, and export options.

---

## Features

- **8 platforms** with distinct structural rules: LinkedIn, Instagram, Facebook, Twitter/X, Email, Website, YouTube, TikTok
- **10 tones**: Professional, Friendly, Luxury, Funny, Persuasive, Minimal, Bold, Formal, Casual, Confident
- **3 length presets**: Short, Medium, Long
- **Two LLM providers**: OpenAI (`gpt-4o-mini`) and Google Gemini (`gemini-2.0-flash`) — switch from the sidebar
- **Full parameter control**: Temperature, Top P, and Max Tokens sliders
- **Dynamic, non-hardcoded prompts** — assembled at runtime from platform rules, tone rules, and length guidance
- **Advanced generation tools**: standalone hashtag generator, headline generator, and CTA generator
- **Live content stats**: character count, word count, estimated reading time
- **Export options**: copy-from-textbox, download as `.txt`, download as `.md`
- **Session history**: every generation is stored for the session and browsable in the sidebar and a full history panel
- **Robust validation & error handling**: empty-field checks, missing/invalid API key detection, rate limit / timeout / connection / empty-response handling — all surfaced as friendly UI messages
- **Structured logging** to `app.log` (startup, API calls, generation time, errors) via Python `logging` + Rich console output
- **Polished SaaS-style UI**: gradient hero header, card layout, stat pills, colored status messages, loading spinners

---

## Project Structure

```
project/
├── app.py                     # Streamlit UI + orchestration
├── requirements.txt
├── .env                       # your local secrets (not committed)
├── .env.example                # template showing required variables
├── README.md
├── app.log                    # generated at runtime
├── prompts/
│   └── marketing_prompt.py    # all prompt engineering (platform/tone/length rules)
├── services/
│   ├── llm_service.py         # OpenAI + Google GenAI SDK calls, error translation
│   └── generator.py           # business logic: builds prompt -> calls LLM -> stats
├── utils/
│   ├── logger.py               # centralized logging (file + Rich console)
│   └── validators.py           # Pydantic input validation + API key checks
├── config.py                   # env loading, constants, dropdown options, defaults
└── assets/                     # (reserved for images/screenshots)
```

---

## Installation

1. **Clone or download** the project folder.
2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Environment Variables

Copy `.env.example` to `.env` and add the key for whichever provider you plan to use:

```env
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=AIza...
```

You only need **one** of the two — pick your provider from the app's sidebar. Keys are loaded via `python-dotenv` and are never hardcoded anywhere in the codebase.

---

## Running Locally

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (typically `http://localhost:8501`) in your browser.

---

## Screenshots

_Add screenshots of the running app here, e.g.:_

```
assets/screenshot-main.png
assets/screenshot-output.png
assets/screenshot-sidebar.png
```

---

## Technologies Used

| Layer | Technology |
|---|---|
| UI | Streamlit |
| LLM SDKs | Official `openai` SDK, Official `google-genai` SDK |
| Validation | Pydantic |
| Config | python-dotenv |
| Logging | Python `logging` + Rich |
| Language | Python 3.12+ |

---

## Future Improvements

- Add more providers (Anthropic Claude, Cohere) behind the same `llm_service` interface
- Persist session history to disk/database so it survives restarts
- A/B comparison view for multiple generations side-by-side
- Team/multi-user accounts with saved brand voice presets
- Batch generation from a CSV of products

---

Built as a portfolio-grade, production-ready reference implementation of an AI copywriting SaaS tool.
