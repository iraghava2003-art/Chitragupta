import streamlit as st
from google import genai
from google.genai import types
import qrcode, json, os, re, hashlib, base64
from io import BytesIO
from datetime import datetime

# ==========================================
# 1. CONFIGURATION & LIVE WEB APP LINK
# ==========================================
API_KEY = st.secrets.get("GEMINI_API_KEY", "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw")
LIVE_APP_URL = "https://streamlit.app"
UPI_ID = "9392584169-2@axl"
WA_NUM = "+91 9392584169"
PRO_CODE = "Shasta"
ACAD_CODE = "Shasta6000"

DB_FILE = "users_db.json"
DIR = "saved_scripts"
os.makedirs(DIR, exist_ok=True)

client = genai.Client(api_key=API_KEY)
st.set_page_config(page_title="Chitragupta AI Studio", page_icon="🔥", layout="wide")

# ==========================================
# 2. C-SHAPED FIRE + GOLDEN PEN LOGO & UI CSS
# ==========================================
LOGO_SVG = """<svg width="56" height="56" viewBox="0 0 120 120" xmlns="http://w3.org"><defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FFF099"/><stop offset="50%" stop-color="#FFD700"/><stop offset="100%" stop-color="#B8860B"/></linearGradient><linearGradient id="f" x1="0%" y1="100%" x2="100%" y2="0%"><stop offset="0%" stop-color="#FF2A00"/><stop offset="50%" stop-color="#FF8C00"/><stop offset="100%" stop-color="#FFEA00"/></linearGradient></defs><circle cx="60" cy="60" r="54" fill="#0B0F19" stroke="url(#g)" stroke-width="3.5"/><path d="M88 30 C68 12, 32 16, 20 46 C10 72, 26 102, 58 104 C74 105, 86 98, 92 88 C78 96, 56 96, 42 82 C28 68, 30 42, 48 28 C60 20, 76 22, 88 30 Z" fill="url(#f)"/><path d="M82 18 C74 22, 68 26, 74 32 C78 28, 84 26, 88 30 C88 24, 86 20, 82 18 Z" fill="#FFEA00"/><path d="M62 34 L78 66 L68 90 L56 90 L46 66 Z" fill="url(#g)" stroke="#78350F" stroke-width="1.2"/><line x1="62" y1="34" x2="62" y2="64" stroke="#0B0F19" stroke-width="2"/><circle cx="62" cy="64" r="3.5" fill="#0B0F19"/></svg>"""
LOGO_HTML = f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">{LOGO_SVG}<div><div style="font-size:20px;font-weight:900;color:#FFD700;">CHITRAGUPTA AI</div><div style="font-size:11px;color:#94A3B8;">✦ PRO FILM STUDIO &amp; ACADEMY</div></div></div>'

st.markdown("""<style>
.stApp{background:#0D111A;color:#F1F5F9;}
section[data-testid="stSidebar"]{background:#131824!important;border-right:1px solid #263044;}
.paper{background:#FFF;color:#111;font-family:'Courier New',monospace;padding:38px 46px;border-radius:6px;box-shadow:0 10px 28px rgba(0,0,0,.6);max-width:850px;margin:14px auto;line-height:1.65;white-space:pre-wrap;border-top:5px solid #F59E0B;}
.card{background:#1A2234;border:1px solid #334155;border-radius:10px;padding:16px;margin-bottom:12px;}
.frame{background:#0B0F19;border:1px dashed #F59E0B;border-radius:6px;padding:14px;text-align:center;color:#FDE68A;font-family:monospace;margin:8px 0;}
.book{background:#FFFDF9;color:#1E293B;font-family:Georgia,serif;padding:34px 42px;border-radius:6px;border-left:6px solid #EA580C;line-height:1.75;white-space:pre-wrap;}
</style>""", unsafe_allow_html=True)

# ==========================================
# 3. MASTERCLASS MODULES (8 LESSONS)
# ==========================================
MODULES = [
    ("M1", "01 ✦ Logline & Commercial Hook", ["00:00 High-Concept Premise", "05:00 4-Pillar Logline Formula", "11:00 Producer Hook", "15:00 Irony & Stakes"], "CHAPTER 1: LOGLINE & HOOK\nCompress your story into 2 punchy sentences: Flawed Protagonist + Inciting Incident + Concrete Goal + Ticking-Clock Stakes. Never reveal the ending."),
    ("M2", "02 ✦ Moral Premise & Theme", ["00:00 Plot vs Theme", "06:30 Truth vs Lie Arc", "13:00 Supporting Chorus", "18:00 Emotional Core"], "CHAPTER 2: THEME & MORAL CORE\nPlot is what happens; Theme is what it means. Start the hero believing a psychological Lie and force them through conflict to discover the Truth."),
    ("M3", "03 ✦ Character Design & Opposition", ["00:00 Want vs Need", "08:00 Worthy Antagonist", "15:00 Hero Elevation Entry", "20:00 Character Web"], "CHAPTER 3: CHARACTER ARCHITECTURE\nExternal Want drives the plot; Internal Need drives the soul. Build an antagonist fighting for the same goal from an opposite worldview."),
    ("M4", "04 ✦ Scenario & Narrative Spine", ["00:00 2-Page Scenario", "07:00 Therefore/But Rule", "14:00 Fixing Act 2 Drag"], "CHAPTER 4: THE SCENARIO\nWrite the prose spine in present tense. Connect events with THEREFORE and BUT—never 'and then'."),
    ("M5", "05 ✦ 3-Act Structure & 15 Beats", ["00:00 Act 1 Setup", "09:00 Plot Point 1", "16:00 Midpoint & All Is Lost", "24:00 Act 3 Climax"], "CHAPTER 5: 3-ACT PARADIGM\nAct 1 (25%): Setup & Catalyst. Act 2 (50%): Escalation, Midpoint Shift, All Is Lost. Act 3 (25%): Climax & Resolution."),
    ("M6", "06 ✦ One-Line Scene Order", ["00:00 Step Outline", "08:00 45-60 Scene Cards", "15:00 Polarity Shift Rule"], "CHAPTER 6: ONE-LINE ORDER\nList 45-60 scenes in one sentence each. Every scene must flip emotional charge from (+) to (-) or (-) to (+)."),
    ("M7", "07 ✦ Dialogue Craft & Subtext", ["00:00 Show Don't Tell", "08:00 Subtext Mastery", "16:00 Mass Punch & Silence"], "CHAPTER 7: DIALOGUE & SUBTEXT\nDialogue is action, not exposition. Keep lines sharp (under 3 sentences) and let silence carry tension."),
    ("M8", "08 ✦ Master Screenplay & Storyboard", ["00:00 Industry Formatting", "08:00 Shot Translation", "14:00 Director Pre-Viz"], "CHAPTER 8: VISUAL TRANSLATION\n1 page = 1 minute of screen time. Write active present-tense visuals and break key beats into Wide, Medium, and Close-Up shots.")
]

# ==========================================
# 4. HELPER FUNCTIONS & DIRECT APP INSTALLER
# ==========================================
def hpw(p):
    return hashlib.sha256(p.encode()).hexdigest()

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_db(d):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def make_qr(amt, note):
    qr = qrcode.make(f"upi://pay?pa={UPI_ID}&pn=Chitragupta_AI&am={amt}&cu=INR&tn={note}")
    b = BytesIO()
    qr.save(b, format="PNG")
    return b.getvalue()

def build_direct_app_html():
    b64 = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")
    manifest_obj = {
        "name": "Chitragupta AI Studio",
        "short_name": "Chitragupta AI",
        "start_url": LIVE_APP_URL,
        "display": "standalone",
        "background_color": "#0D111A",
        "theme_color": "#F59E0B",
        "icons": [{"src": f"data:image/svg+xml;base64,{b64}", "sizes": "512x512", "type": "image/svg+xml"}]
    }
    m_b64 = base64.b64encode(json.dumps(manifest_obj).encode("utf-8")).decode("utf-8")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#F59E0B">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Chitragupta AI">
<title>Chitragupta AI Studio</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{b64}">
<link rel="apple-touch-icon" href="data:image/svg+xml;base64,{b64}">
<link rel="manifest" href="data:application/manifest+json;base64,{m_b64}">
<meta http-equiv="refresh" content="1;url={LIVE_APP_URL}">
<style>
  body {{ margin:0; background:#0D111A; color:#F8FAFC; font-family:sans-serif; display:flex; align-items:center; justify-content:center; height:100vh; text-align:center; }}
  .box {{ background:#1A2234; padding:36px; border-radius:16px; border:2px solid #F59E0B; max-width:400px; box-shadow:0 12px 32px rgba(0,0,0,0.6); }}
  h2 {{ color:#FFD700; margin:14px 0 8px 0; }}
  p {{ color:#CBD5E1; font-size:14px; line-height:1.5; }}
  a.btn {{ display:inline-block; margin-top:16px; padding:12px 24px; background:#F59E0B; color:#0B0F19; font-weight:800; text-decoration:none; border-radius:8px; }}
</style>
</head>
<body>
  <div class="box">
    {LOGO_SVG}
    <h2>CHITRAGUPTA AI STUDIO</h2>
    <p>Connecting directly to your Live Web App...</p>
    <p style="font-size:12px;color:#94A3B8;">Tip: Tap browser menu <b>"Add to Home Screen / Install App"</b> to place the C-Fire Pen App Icon on your Desktop or Home Screen.</p>
    <a class="btn" href="{LIVE_APP_URL}">🚀 Launch Studio Now</a>
  </div>
  <script>setTimeout(function(){{ window.location.href = "{LIVE_APP_URL}"; }}, 1000);</script>
</body>
</html>"""

def save_proj(email, title, genre, steps, sb):
    cu = re.sub(r'[^a-zA-Z0-9]', '_', email)
    ct = re.sub(r'[^a-zA-Z0-9]', '_', title or "Untitled")
    fn = f"{cu}__{ct}_{genre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    txt = f"PROJECT: {title.upper()} | GENRE: {genre}\n" + "=" * 50 + "\n\n" + "\n\n".join(f"### {k} ###\n{v}" for k, v in steps.items() if v.strip())
    with open(os.path.join(DIR, fn + ".txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    with open(os.path.join(DIR, fn + ".json"), "w", encoding="utf-8") as jf:
        json.dump({"steps": steps, "storyboard": sb}, jf, indent=2, ensure_ascii=False)
    return fn + ".txt", txt

STEPS = ["01 ✦ Logline", "02 ✦ Theme", "03 ✦ Characters", "04 ✦ Scenario", "05 ✦ 3-Act Beats", "06 ✦ One-Line Order", "07 ✦ Master Screenplay"]
for k, v in [("logged_in", False), ("user", {}), ("steps", {s: "" for s in STEPS}), ("sb", []), ("title", "UNTITLED"), ("theme", "Light"), ("fsize", 15), ("idx", 0)]:
    if k not in st.session_state:
        st.session_state[k] = v

# TOP DIRECT APP DOWNLOAD BAR
c_top1, c_top2 = st.columns([3.4, 1.3])
c_top1.markdown("📲 **Install Chitragupta Studio App** — Direct App Launcher with C-Fire Pen Icon (Saves to Files & Connects Live Web App).")
