import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import json
import os
import re
import tempfile
from datetime import datetime
from fpdf import FPDF
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

try:
    from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
except ImportError:
    from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

st.set_page_config(
    page_title="Chitragupta AI Studio",
    page_icon="✒️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

HIDE_STREAMLIT_STYLE = (
    "<style>"
    "#MainMenu {visibility: hidden;}"
    "header {visibility: hidden;}"
    "footer {visibility: hidden;}"
    ".stDeployButton {display: none;}"
    "[data-testid='stToolbar'] {visibility: hidden !important;}"
    "[data-testid='stDecoration'] {display: none !important;}"
    "[data-testid='stStatusWidget'] {visibility: hidden !important;}"
    ".block-container {padding-top: 1.5rem !important; padding-bottom: 1.5rem !important;}"
    "</style>"
)
st.markdown(HIDE_STREAMLIT_STYLE, unsafe_allow_html=True)

API_KEY = st.secrets.get("GEMINI_API_KEY", "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw")
YOUR_UPI_ID = "9392584169-2@axl"
YOUR_WHATSAPP_NUMBER = "+91 9392584169"
PRO_ACCESS_CODE = "Shasta"
LEARNING_ACCESS_CODE = "Shasta6000"

client = genai.Client(api_key=API_KEY)
USER_DB_FILE = "users_db.json"
SCRIPTS_FOLDER = "saved_scripts"
os.makedirs(SCRIPTS_FOLDER, exist_ok=True)

CUSTOM_LOGO_HTML = (
    '<div style="display: flex; align-items: center; gap: 14px; '
    'background: linear-gradient(135deg, #141E30, #243B55); padding: 16px 20px; '
    'border-radius: 14px; border: 1px solid #FFD70055; margin-bottom: 18px; '
    'box-shadow: 0 4px 15px rgba(0,0,0,0.25);">'
    '<svg width="58" height="58" viewBox="0 0 100 100" xmlns="http://w3.org">'
    '<defs><linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#FFE066"/><stop offset="100%" stop-color="#D4AF37"/>'
    '</linearGradient></defs>'
    '<circle cx="50" cy="50" r="46" fill="#0F172A" stroke="url(#goldGrad)" stroke-width="3.5"/>'
    '<circle cx="50" cy="50" r="36" fill="none" stroke="#FFD700" stroke-width="1.5" stroke-dasharray="5,4"/>'
    '<path d="M50 18 L66 56 L50 78 L34 56 Z" fill="url(#goldGrad)"/>'
    '<line x1="50" y1="45" x2="50" y2="78" stroke="#0F172A" stroke-width="2.5"/>'
    '<circle cx="50" cy="45" r="4" fill="#0F172A"/>'
    '<path d="M76 20 L78 26 L84 28 L78 30 L76 36 L74 30 L68 28 L74 26 Z" fill="#38BDF8"/>'
    '</svg>'
    '<div>'
    '<div style="font-size: 26px; font-weight: 800; color: #FFD700; letter-spacing: 0.5px; line-height: 1.2;">'
    'CHITRAGUPTA <span style="color: #FFFFFF;">AI STUDIO</span>'
    '</div>'
    '<div style="font-size: 13px; color: #CBD5E1; margin-top: 3px;">'
    'Voice &amp; Text Movie Script &amp; Screenplay Master Academy'
    '</div></div></div>'
)

MASTER_CURRICULUM = [
    "Lesson 01: Story Seed, Core Premise & High-Concept Logline",
    "Lesson 02: Central Theme, Moral Argument & Core Dramatic Conflict",
    "Lesson 03: Genre Mechanics, Audience Psychology & Commercial Pulse",
    "Lesson 04: Character Web, Hero-Opponent Dynamics, Flaws & Transformation Arc",
    "Lesson 05: Synopsis & One-Page Narrative Treatment",
    "Lesson 06: Three-Act Paradigm (Setup, Confrontation, Resolution, Plot Points & Midpoint)",
    "Lesson 07: The 22 Structural Building Blocks & 15 Commercial Story Beats",
    "Lesson 08: Scenario Building & Scene-by-Scene Step Outline (Index Cards)",
    "Lesson 09: Narrative Complexity, Subplots, Mid-Movie Twists & Interval Bang",
    "Lesson 10: Scene Architecture, Visual Storytelling, Pacing & Subtext",
    "Lesson 11: Dialogue Craft (Emotional Depth, Rhythm, Subtext & High-Impact Punch Lines)",
    "Lesson 12: Master Script Formatting (INT./EXT., Visual Action, Transitions & Industry Rules)",
    "Lesson 13: Script Doctoring, Rewriting & Elevating Weak Scenes",
    "Lesson 14: Complete End-to-End Master Blueprint (From Raw Seed to Final Screenplay)"
]

PURE_CRAFT_DIRECTIVE = (
    "You are an elite Film Academy Dean and Master Screenwriter. "
    "Teach using the deepest, most practical screenwriting methodologies covering: "
    "- 3-Act dramatic structure, inciting incidents, plot points, midpoints, and climax architecture. "
    "- Deep character construction: psychological and moral flaws, conscious desire vs subconscious need, "
    "symmetrical opponent design, 22 structural story steps, and 15 beat-sheet pacing. "
    "- Commercial & emotional cinema craft: powerful story seeds, family and human sentiment, "
    "high-voltage dramatic tension, interval-bang engineering, mass-appeal punch dialogues, and audience emotional payoff. "
    "- Scene-level value shifts, turning points, visual subtext, and industry-standard master scene formatting. "
    "STRICT NEGATIVE CONSTRAINT: "
    "NEVER mention any real-world screenwriting author names, theorist names, or book titles "
    "(do NOT mention Syd Field, John Truby, Paruchuri Gopala Krishna, Robert McKee, Blake Snyder, Joseph Campbell, or any book titles). "
    "Present all concepts seamlessly as pure, timeless principles of cinema craft."
)

LANG_TTS_MAP = {
    "Telugu": "te",
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Bengali": "bn",
    "Gujarati": "gu",
    "Tanglish": "en",
    "Hinglish": "hi"
}


def load_users():
    if os.path.exists(USER_DB_FILE):
        with open(USER_DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_users(users):
    with open(USER_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)


def generate_qr(upi_id, amount, note):
    qr = qrcode.make(f"upi://pay?pa={upi_id}&pn=Chitragupta_AI&am={amount}&cu=INR&tn={note}")
    buf = BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()


def save_script(user_name, genre, text):
    clean = re.sub(r'[^a-zA-Z0-9]', '_', user_name)
    fname = f"{clean}_{genre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(os.path.join(SCRIPTS_FOLDER, fname), "w", encoding="utf-8") as f:
        f.write(text)
    return fname


def create_pdf_bytes(title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", "B", 16)
    safe_title = title.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 10, safe_title)
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    safe_content = content.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 7, safe_content)
    return pdf.output(dest="S").encode("latin-1")


def text_to_audio_bytes(text, lang_code="en"):
    clean_text = re.sub(r'[#*`_>-]', ' ', text)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()[:2500]
    buf = BytesIO()
    try:
        tts = gTTS(text=clean_text, lang=lang_code, slow=False)
    except Exception:
        tts = gTTS(text=clean_text, lang="en", slow=False)
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.getvalue()


def build_ai_lecture_video(slides_data, tts_lang="en"):
    temp_dir = tempfile.mkdtemp()
    clips = []
    width, height = 1280, 720

    for idx, slide in enumerate(slides_data):
        title = slide.get("title", f"Slide {idx+1}")
        bullets = slide.get("bullets", [])
        narration = slide.get("narration", title)

        img = Image.new("RGB", (width, height), color=(15, 23, 42))
        draw = ImageDraw.Draw(img)
        draw.rectangle([30, 30, width - 30, height - 30], outline=(255, 215, 0), width=4)
        draw.rectangle([30, 30, width - 30, 130], fill=(30, 41, 59))

        try:
            title_font = ImageFont.truetype("arial.ttf", 34)
            body_font = ImageFont.truetype("arial.ttf", 26)
        except Exception:
            title_font = ImageFont.load_default()
            body_font = ImageFont.load_default()

        draw.text((60, 60), f"Slide {idx+1}: {title[:55]}", fill=(255, 215, 0), font=title_font)

        y_pos = 175
        for b in bullets[:6]:
            wrapped = [b[i:i+75] for i in range(0, len(b), 75)]
            for line_i, w_line in enumerate(wrapped):
                prefix = "- " if line_i == 0 else "   "
                draw.text((70, y_pos), f"{prefix}{w_line}", fill=(241, 245, 249), font=body_font)
                y_pos += 40
            y_pos += 15

        img_path = os.path.join(temp_dir, f"slide_{idx}.png")
        img.save(img_path)

        audio_path = os.path.join(temp_dir, f"audio_{idx}.mp3")
        try:
            tts = gTTS(text=narration, lang=tts_lang, slow=False)
            tts.save(audio_path)
        except Exception:
            tts = gTTS(text=title, lang="en", slow=False)
            tts.save(audio_path)

        audio_clip = AudioFileClip(audio_path)
        img_clip = ImageClip(img_path).set_duration(audio_clip.duration + 0.5).set_audio(audio_clip)
        clips.append(img_clip)

    final_video = concatenate_videoclips(clips, method="compose")
    out_video_path = os.path.join(temp_dir, "screenplay_lecture.mp4")
    final_video.write_videofile(out_video_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

    with open(out_video_path, "rb") as vf:
        return vf.read()


defaults = {
    "logged_in": False,
    "current_user": {},
    "script": "",
    "fname": "script.txt",
    "current_lesson_idx": 0,
    "lesson_book": "",
    "lesson_slides": [],
    "lesson_lang": "Telugu",
    "slide_idx": 0,
    "lesson_video": None,
    "practical_out": "",
    "doubt_history": []
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if not st.session_state.logged_in:
    st.markdown(CUSTOM_LOGO_HTML, unsafe_allow_html=True)
