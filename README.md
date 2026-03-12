# Voice-to-Voice Translator

A real-time voice translation app that lets you speak in one language and hear the response in another — built with Streamlit and powered entirely by free cloud APIs.

## Supported Languages

- English
- Swahili
- Zulu

All 6 direction pairs are supported (e.g. Swahili → Zulu, Zulu → English, etc.)

## How It Works

The app runs a 3-stage pipeline:

```
Record audio
    ↓
Groq Whisper large-v3  →  transcribed text
    ↓
Groq Llama 3.3 70B     →  translated text
    ↓
Microsoft Edge-TTS     →  spoken audio
```

## Tech Stack

| Component | Tool |
|---|---|
| UI | Streamlit |
| Audio recorder | streamlit-audiorec |
| Speech-to-text | Groq Whisper large-v3 |
| Translation | Groq Llama 3.3 70B Versatile |
| Text-to-speech | Microsoft Edge-TTS |
| Containerization | Docker |

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/VoiceToVoiceTranslate.git
cd VoiceToVoiceTranslate
```

### 2. Add your API key

Create a `.env` file in the root directory:

```
GROQ_API_KEY=your-groq-api-key-here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com)

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run translator.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

## Running with Docker

```bash
docker compose up --build
```

Make sure your `.env` file is present — docker-compose will pick it up automatically.

## Project Structure

```
VoiceToVoiceTranslate/
├── translator.py       # Main app
├── requirements.txt    # Python dependencies
├── Dockerfile
├── docker-compose.yml
├── .env                # API keys (never committed)
├── .env.example        # Template for required keys
└── .gitignore
```

## Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key from console.groq.com (free) |
