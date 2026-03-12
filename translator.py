import os
import asyncio
import tempfile
from pathlib import Path
import streamlit as st
from st_audiorec import st_audiorec
import edge_tts
from groq import Groq

# Load .env file
_env = Path(__file__).parent / ".env"
if _env.exists():
    for line in _env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

# ----------------------------
# Language config
# ----------------------------
LANGUAGES = {
    "English": {"voice": "en-US-JennyNeural", "whisper_code": "en"},
    "Swahili": {"voice": "sw-KE-ZuriNeural",  "whisper_code": "sw"},
    "Zulu":    {"voice": "zu-ZA-ThandoNeural", "whisper_code": "zu"},
}

# ----------------------------
# Transcribe via Groq Whisper API (free)
# ----------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def transcribe_audio(audio_bytes: bytes, language_code: str = "en") -> str:
    if not GROQ_API_KEY:
        st.error("Missing GROQ_API_KEY in .env file.")
        return ""
    client = Groq(api_key=GROQ_API_KEY)
    try:
        result = client.audio.transcriptions.create(
            model="whisper-large-v3",
            file=("audio.wav", audio_bytes, "audio/wav"),
            language=language_code,
        )
        return result.text.strip()
    except Exception as e:
        st.error(f"Whisper API error: {e}")
        return ""

# ----------------------------
# Translate via Groq (free, fast)
# ----------------------------
def translate_text(text: str, language: str) -> str:
    if not GROQ_API_KEY:
        st.error("Missing GROQ_API_KEY in .env file.")
        return ""
    client = Groq(api_key=GROQ_API_KEY)
    try:
        result = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": f"Translate the following text into {language}. Return ONLY the {language} translation, nothing else."},
                {"role": "user", "content": text},
            ],
            temperature=0,
            max_tokens=500,
        )
        content = result.choices[0].message.content
        return content.strip() if content else ""
    except Exception as e:
        st.error(f"Translation error: {e}")
        return ""

# ----------------------------
# Text-to-Speech
# ----------------------------
async def _synthesize_async(text: str, voice: str, output_path: str):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)

def text_to_speech(text: str, voice: str) -> str:
    output_path = os.path.join(tempfile.gettempdir(), "translated_output.mp3")
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(_synthesize_async(text, voice, output_path))
    finally:
        loop.close()
    return output_path

# ----------------------------
# Streamlit UI
# ----------------------------
st.set_page_config(page_title="Voice-to-Voice Translator", layout="wide")
st.title("Voice-to-Voice Translator")
st.caption("🎤 Speak and translate between English, Swahili, and Zulu.")

col1, divider, col2 = st.columns([10, 1, 10])
with divider:
    st.markdown(
        "<div style='border-left: 2px solid #ccc; height: 500px; margin: auto;'></div>",
        unsafe_allow_html=True
    )

with col1:
    st.subheader("Input Audio")
    lang_options = list(LANGUAGES.keys())
    lcol, rcol = st.columns(2)
    with lcol:
        from_lang = st.selectbox("From", lang_options, index=0)
    with rcol:
        to_lang = st.selectbox("To", lang_options, index=1)
    audio_bytes = st_audiorec()


st.divider()

with col2:
    st.subheader("Output Audio")
    if "output_audio" in st.session_state:
        st.audio(st.session_state["output_audio"], format="audio/mp3", autoplay=True)
        if "source_text" in st.session_state:
            st.caption(f"**{from_lang}:** {st.session_state['source_text']}")
        if "translated_text" in st.session_state:
            st.caption(f"**{st.session_state.get('to_lang', to_lang)}:** {st.session_state['translated_text']}")
    else:
        st.info("Translation will appear here after recording.")


# ----------------------------
# Pipeline trigger
# ----------------------------
if from_lang == to_lang:
    st.warning("Please select different languages.")

if audio_bytes and audio_bytes != st.session_state.get("last_audio") and from_lang != to_lang:
    st.session_state["last_audio"] = audio_bytes
    with st.spinner("Translating and transcribing...", show_time=True):
        source_text = transcribe_audio(audio_bytes, LANGUAGES[from_lang]["whisper_code"])
        if source_text:
            st.session_state["source_text"] = source_text
            translated_text = translate_text(source_text, to_lang)
            if translated_text:
                st.session_state["translated_text"] = translated_text
                st.session_state["to_lang"] = to_lang
                audio_path = text_to_speech(translated_text, LANGUAGES[to_lang]["voice"])
                with open(audio_path, "rb") as f:
                    st.session_state["output_audio"] = f.read()
                st.rerun()
