import streamlit as st
from google import genai
from google.genai import types
import qrcode, json, os, re, hashlib, base64, zipfile
from io import BytesIO
from datetime import datetime

# 1. CONFIG & SECRETS
API_KEY = st.secrets.get("GEMINI_API_KEY", "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw")
UPI_ID, WA_NUM = "9392584169-2@axl", "+91 9392584169"
PRO_CODE, ACAD_CODE = "Shasta", "Shasta6000"
DB_FILE, DIR = "users_db.json", "saved_scripts"
os.makedirs(DIR, exist_ok=True)

client = genai.Client(api_key=API_KEY)
st.set_page_config(page_title="Chitragupta AI Studio", page_icon="🔥", layout="wide")

# 2. FIRE-PEN SVG LOGO & DARK STUDIO THEME
LOGO_SVG = """<svg width="52" height="52" viewBox="0 0 120 120" xmlns="http://w3.org"><defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FFF099"/><stop offset="100%" stop-color="#B8860B"/></linearGradient><linearGradient id="f" x1="50%" y1="100%" x2="50%" y2="0%"><stop offset="0%" stop-color="#FF3D00"/><stop offset="55%" stop-color="#FF9100"/><stop offset="100%" stop-color="#FFEA00"/></linearGradient></defs><circle cx="60" cy="62" r="52" fill="#0B0F19" stroke="url(#g)" stroke-width="4"/><path d="M60 8 C46 26,36 40,44 58 C48 48,54 44,54 54 C54 38,66 32,64 20 C76 34,82 48,74 62 C84 50,82 28,60 8 Z" fill="url(#f)"/><path d="M60 28 L80 68 L68 96 L52 96 L40 68 Z" fill="url(#g)"/><circle cx="60" cy="66" r="4" fill="#0B0F19"/></svg>"""
LOGO_HTML = f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">{LOGO_SVG}<div><div style="font-size:19px;font-weight:900;color:#FFD700;">CHITRAGUPTA AI</div><div style="font-size:11px;color:#94A3B8;">✦ PRO FILM STUDIO &amp; ACADEMY</div></div></div>'

st.markdown("""<style>
.stApp{background:#0D111A;color:#F1F5F9;}
section[data-testid="stSidebar"]{background:#131824!important;border-right:1px solid #263044;}
.paper{background:#FFF;color:#111;font-family:'Courier New',monospace;padding:36px 44px;border-radius:6px;box-shadow:0 10px 28px rgba(0,0,0,.6);max-width:840px;margin:12px auto;line-height:1.6;white-space:pre-wrap;border-top:5px solid #F59E0B;}
.card{background:#1A2234;border:1px solid #334155;border-radius:10px;padding:16px;margin-bottom:12px;}
.frame{background:#0B0F19;border:1px dashed #F59E0B;border-radius:6px;padding:14px;text-align:center;color:#FDE68A;font-family:monospace;margin:8px 0;}
.book{background:#FFFDF9;color:#1E293B;font-family:Georgia,serif;padding:32px 40px;border-radius:6px;border-left:6px solid #EA580C;line-height:1.75;white-space:pre-wrap;}
</style>""", unsafe_allow_html=True)

# 3. MASTERCLASS DATA (8 MODULES - NO AUTHOR/BOOK NAMES)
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

# 4. HELPERS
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

def build_app_zip():
    b = BytesIO()
    b64 = base64.b64encode(LOGO_SVG.encode()).decode()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Chitragupta_Logo.svg", LOGO_SVG)
        z.writestr("manifest.json", json.dumps({"name": "Chitragupta AI Studio", "short_name": "Chitragupta", "display": "standalone", "icons": [{"src": f"data:image/svg+xml;base64,{b64}", "sizes": "512x512", "type": "image/svg+xml"}]}))
        z.writestr("Chitragupta_App.html", f"<html><body style='background:#0D111A;color:#FFD700;text-align:center;padding:50px;font-family:sans-serif;'>{LOGO_SVG}<h1>CHITRAGUPTA AI STUDIO</h1><p style='color:#fff;'>Installed in Files! Run: <code>streamlit run Chitragupta.py</code></p></body></html>")
        z.writestr("requirements.txt", "streamlit\ngoogle-genai\nqrcode\npillow\n")
        if os.path.exists(__file__):
            with open(__file__, "r", encoding="utf-8") as src:
                z.writestr("Chitragupta.py", src.read())
    return b.getvalue()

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

# TOP INSTALL APP BAR
c_top1, c_top2 = st.columns([3.5, 1.2])
c_top1.markdown("📲 **Install Chitragupta Studio App** — Download App Package with Fire-Pen Logo directly to your Files.")
c_top2.download_button("⬇️ Download App (.zip)", build_app_zip(), "Chitragupta_AI_App.zip", "application/zip", use_container_width=True, type="primary")

# 5. AUTH SCREEN
if not st.session_state.logged_in:
    _, col, _ = st.columns([1, 1.3, 1])
    with col:
        st.markdown(LOGO_HTML, unsafe_allow_html=True)
        t1, t2 = st.tabs(["🔐 Sign In", "✨ Create Account"])
        db = load_db()
        with t1:
            le, lp = st.text_input("Email:"), st.text_input("Password:", type="password")
            if st.button("🚀 Enter Studio", use_container_width=True, type="primary"):
                ek = le.strip().lower()
                if ek in db and db[ek]["password"] in (hpw(lp), lp):
                    st.session_state.logged_in, st.session_state.user = True, db[ek]
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials!")
        with t2:
            rn, re_m, rph, rp = st.text_input("Full Name:"), st.text_input("Email Address:"), st.text_input("10-Digit Phone:", max_chars=10), st.text_input("New Password:", type="password")
            if st.button("⚡ Register", use_container_width=True, type="primary"):
                ek = re_m.strip().lower()
                if not rn.strip() or "@" not in ek or not re.match(r"^[6-9]\d{9}$", rph.strip()) or not rp:
                    st.error("❌ Fill all fields correctly!")
                elif ek in db:
                    st.error("⚠️ Email already registered!")
                else:
                    db[ek] = {"name": rn.strip(), "email": ek, "phone": rph.strip(), "password": hpw(rp), "is_pro": False, "is_academy": False}
                    save_db(db)
                    st.success("🎉 Account created! Switch to Sign In.")

# 6. MAIN STUDIO
else:
    u, db = st.session_state.user, load_db()
    is_acad = u.get("is_academy", False)
    is_pro = u.get("is_pro", False) or is_acad

    with st.sidebar:
        st.markdown(LOGO_HTML, unsafe_allow_html=True)
        badge = "🎓 ACADEMY + PRO" if is_acad else ("🔥 PRO STUDIO" if is_pro else "🌱 FREE PLAN")
