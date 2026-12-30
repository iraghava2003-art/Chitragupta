import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import json, os, re, hashlib, base64, zipfile
from datetime import datetime

# ==========================================
# 1. CONFIGURATION & SECRETS
# ==========================================
API_KEY = st.secrets.get("GEMINI_API_KEY", "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw")
YOUR_UPI_ID = "9392584169-2@axl"
YOUR_WHATSAPP_NUMBER = "+91 9392584169"

PRO_ACCESS_CODE = "Shasta"
ACADEMY_ACCESS_CODE = "Shasta6000"

client = genai.Client(api_key=API_KEY)
USER_DB_FILE = "users_db.json"
SCRIPTS_FOLDER = "saved_scripts"
os.makedirs(SCRIPTS_FOLDER, exist_ok=True)

st.set_page_config(page_title="Chitragupta Studio | AI Screenwriting App", page_icon="🔥", layout="wide")

# ==========================================
# 2. CREATIVE LOGO (GOLDEN PEN WITH FIRE) & STUDIO UI CSS
# ==========================================
FIRE_PEN_SVG = """
<svg width="56" height="56" viewBox="0 0 120 120" xmlns="http://w3.org">
    <defs>
        <linearGradient id="goldNib" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#FFF099"/>
            <stop offset="50%" stop-color="#FFD700"/>
            <stop offset="100%" stop-color="#B8860B"/>
        </linearGradient>
        <linearGradient id="fireGrad" x1="50%" y1="100%" x2="50%" y2="0%">
            <stop offset="0%" stop-color="#FF3D00"/>
            <stop offset="55%" stop-color="#FF9100"/>
            <stop offset="100%" stop-color="#FFEA00"/>
        </linearGradient>
        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
    </defs>
    <circle cx="60" cy="62" r="52" fill="#0B0F19" stroke="url(#goldNib)" stroke-width="3.5"/>
    <circle cx="60" cy="62" r="44" fill="none" stroke="#334155" stroke-width="1" stroke-dasharray="4,4"/>
    <path d="M60 8 C46 26, 36 40, 44 58 C48 48, 54 44, 54 54 C54 38, 66 32, 64 20 C76 34, 82 48, 74 62 C84 50, 82 28, 60 8 Z" 
          fill="url(#fireGrad)" filter="url(#glow)"/>
    <path d="M60 28 L80 68 L68 96 L52 96 L40 68 Z" fill="url(#goldNib)" stroke="#78350F" stroke-width="1.5"/>
    <line x1="60" y1="28" x2="60" y2="66" stroke="#0B0F19" stroke-width="2.5"/>
    <circle cx="60" cy="66" r="4.5" fill="#0B0F19"/>
    <rect x="50" y="96" width="20" height="7" rx="2" fill="#D97706"/>
</svg>
"""

CUSTOM_LOGO_HTML = f"""
<div style="display: flex; align-items: center; gap: 14px; padding: 6px 4px; margin-bottom: 8px;">
    {FIRE_PEN_SVG}
    <div>
        <div style="font-size: 20px; font-weight: 900; letter-spacing: 0.6px; background: linear-gradient(90deg, #FFD700, #FF8C00); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1.15;">
            CHITRAGUPTA AI
        </div>
        <div style="font-size: 11px; color: #94A3B8; font-weight: 600; letter-spacing: 0.4px;">
            ✦ PRO FILM STUDIO &amp; ACADEMY
        </div>
    </div>
</div>
"""

APP_CSS = """
<style>
    @import url('https://googleapis.com');

    .stApp {
        background: radial-gradient(circle at top right, #171E2E 0%, #0D111A 100%);
        color: #F1F5F9;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    section[data-testid="stSidebar"] {
        background-color: #131824 !important;
        border-right: 1px solid #263044;
    }

    .app-install-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: linear-gradient(90deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #F59E0B66;
        border-radius: 12px;
        padding: 12px 20px;
        margin-bottom: 18px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);
    }

    .script-paper {
        background-color: #FFFFFF;
        color: #111111;
        font-family: 'Courier Prime', 'Courier New', monospace;
        padding: 48px 56px;
        border-radius: 6px;
        box-shadow: 0 14px 36px rgba(0,0,0,0.65);
        max-width: 860px;
        margin: 15px auto;
        line-height: 1.65;
        white-space: pre-wrap;
        border-top: 6px solid #F59E0B;
    }

    .studio-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #1A2234;
        padding: 14px 22px;
        border-radius: 10px;
        border: 1px solid #2E3A52;
        margin-bottom: 16px;
    }

    .sb-card {
        background: #1A2234;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 16px;
        box-shadow: 0 6px 16px rgba(0,0,0,0.35);
    }

    .sb-frame {
        background: linear-gradient(135deg, #0B0F19, #1E293B);
        border: 1px dashed #F59E0B;
        border-radius: 8px;
        padding: 18px;
        text-align: center;
        margin-bottom: 12px;
        color: #FDE68A;
        font-family: 'Courier Prime', monospace;
        font-size: 13px;
    }

    .video-player-box {
        background: linear-gradient(145deg, #090D16, #131B2E);
        border: 2px solid #F59E0B;
        border-radius: 14px;
        padding: 28px;
        margin: 15px 0;
        box-shadow: 0 14px 34px rgba(0,0,0,0.7);
    }

    .book-page-box {
        background: #FFFDF9;
        color: #1E293B;
        font-family: 'Georgia', serif;
        padding: 42px 52px;
        border-radius: 8px;
        border-left: 8px solid #EA580C;
        box-shadow: 0 10px 28px rgba(0,0,0,0.45);
        line-height: 1.8;
        font-size: 16px;
        white-space: pre-wrap;
    }

    .stButton>button {
        border-radius: 8px;
        font-weight: 700;
        transition: all 0.2s ease;
    }
</style>
"""
st.markdown(APP_CSS, unsafe_allow_html=True)

# ==========================================
# 3. APP DOWNLOADER PACKAGE GENERATOR (WITH FIRE PEN LOGO)
# ==========================================
def build_installable_app_zip():
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("Chitragupta_App_Logo.svg", FIRE_PEN_SVG.strip())

        svg_b64 = base64.b64encode(FIRE_PEN_SVG.strip().encode("utf-8")).decode("utf-8")
        manifest = {
            "name": "Chitragupta AI Screenwriting Studio",
            "short_name": "Chitragupta AI",
            "start_url": ".",
            "display": "standalone",
            "background_color": "#0D111A",
            "theme_color": "#F59E0B",
            "icons": [
                {
                    "src": f"data:image/svg+xml;base64,{svg_b64}",
                    "sizes": "512x512",
                    "type": "image/svg+xml"
                }
            ]
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=4))

        launcher_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Chitragupta AI Studio App</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{svg_b64}">
<link rel="manifest" href="manifest.json">
<style>
  body {{ margin:0; background:#0D111A; color:#F8FAFC; font-family:sans-serif; display:flex; flex-direction:column; align-items:center; justify-content:center; height:100vh; text-align:center; }}
  .card {{ background:#1A2234; padding:40px; border-radius:16px; border:1px solid #F59E0B; max-width:440px; box-shadow:0 12px 32px rgba(0,0,0,0.6); }}
  h1 {{ color:#FFD700; margin-top:16px; }}
  p {{ color:#CBD5E1; line-height:1.6; }}
  code {{ background:#0B0F19; padding:8px 14px; border-radius:6px; display:block; margin:14px 0; color:#38BDF8; }}
</style>
</head>
<body>
  <div class="card">
    {FIRE_PEN_SVG}
    <h1>CHITRAGUPTA AI STUDIO</h1>
    <p>App Package Installed Successfully in your Device Files!</p>
    <p>To launch the local studio engine, run:</p>
    <code>streamlit run Chitragupta.py</code>
  </div>
</body>
</html>"""
        zf.writestr("Chitragupta_Studio_App.html", launcher_html)
        zf.writestr("requirements.txt", "streamlit\ngoogle-genai\nqrcode\npillow\n")

        if os.path.exists(__file__):
            with open(__file__, "r", encoding="utf-8") as src:
                zf.writestr("Chitragupta.py", src.read())

    return buf.getvalue()

def render_top_app_download_banner():
    col_b1, col_b2 = st.columns([3.2, 1.3])
    with col_b1:
        st.markdown("""
        <div class="app-install-bar">
            <div>
                <span style="color:#FBBF24; font-weight:800; font-size:14px;">📲 INSTALL CHITRAGUPTA STUDIO APP</span><br>
                <span style="color:#94A3B8; font-size:12px;">Download the complete App Package with Custom Fire-Pen Logo directly into your Device Files.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_b2:
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        st.download_button(
            label="⬇️ Download App (.zip)",
            data=build_installable_app_zip(),
            file_name="Chitragupta_AI_Studio_App.zip",
            mime="application/zip",
            use_container_width=True,
            type="primary"
        )

# ==========================================
# 4. MASTERCLASS CURRICULUM (PURE CONCEPTS, NO AUTHOR/BOOK NAMES)
# ==========================================
MASTERCLASS_MODULES = [
    {
        "id": "M1",
        "title": "Module 01 ✦ The Seed, Logline & Commercial Hook",
        "duration": "18 Mins Video Lesson + Workbook",
        "video_slides": [
            "00:00 — What separates a random story idea from a high-concept movie premise.",
            "04:30 — The 4-Pillar Logline Formula: Protagonist + Inciting Incident + Goal + Stakes.",
