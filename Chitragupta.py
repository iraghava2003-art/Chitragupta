import base64
import hashlib
from io import BytesIO
import json
import os
import re
from datetime import datetime
import qrcode
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# ==========================================
# 1. CONFIGURATION & SECRETS
# ==========================================
API_KEY = st.secrets.get(
    "GEMINI_API_KEY",
    "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw",
).strip()
LIVE_APP_URL = "https://streamlit.app"
UPI_ID, WA_NUM = "9392584169-2@axl", "+91 9392584169"
ADMIN_EMAIL = "admin@chitragupta.ai"
PRO_CODE, ACAD_CODE = "Shasta", "Shasta6000"
DB_FILE, DIR = "users_db.json", "saved_scripts"
VID_DIR = "module_videos"
os.makedirs(DIR, exist_ok=True)
os.makedirs(VID_DIR, exist_ok=True)

client = genai.Client(api_key=API_KEY)

# ==========================================
# 2. LOGO, THEME & STYLING
# ==========================================
LOGO_SVG = (
    '<svg width="64" height="64" viewBox="0 0 120 120" '
    'xmlns="http://www.w3.org/2000/svg">'
    "<defs>"
    '<radialGradient id="bgGlow" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="1"/>'
    '<stop offset="100%" stop-color="#0B0F19" stop-opacity="1"/>'
    "</radialGradient>"
    '<linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#FFFDCB"/>'
    '<stop offset="30%" stop-color="#FACC15"/>'
    '<stop offset="70%" stop-color="#CA8A04"/>'
    '<stop offset="100%" stop-color="#854D0E"/>'
    "</linearGradient>"
    '<linearGradient id="flameC" x1="10%" y1="90%" x2="90%" y2="10%">'
    '<stop offset="0%" stop-color="#DC2626"/>'
    '<stop offset="35%" stop-color="#EA580C"/>'
    '<stop offset="70%" stop-color="#F97316"/>'
    '<stop offset="100%" stop-color="#FDE047"/>'
    "</linearGradient>"
    "</defs>"
    '<circle cx="60" cy="60" r="58" fill="url(#bgGlow)" stroke="url(#goldGrad)" stroke-width="3"/>'
    # C-shaped outer fire flame wrapping gracefully around the emblem
    '<path d="M96 34 C80 16, 40 16, 24 40 C10 60, 15 90, 36 103 '
    'C58 116, 84 108, 96 88 C82 98, 60 98, 44 86 '
    'C28 74, 28 52, 42 38 C56 24, 76 24, 88 36 '
    'C91 39, 98 37, 96 34 Z" fill="url(#flameC)"/>'
    # Inner dynamic flame tongues above the pen
    '<path d="M60 14 C52 25, 54 36, 62 42 C69 34, 70 23, 60 14 Z" fill="#FEF08A"/>'
    '<path d="M42 26 C35 35, 39 44, 46 48 C51 41, 51 32, 42 26 Z" fill="#F97316"/>'
    '<path d="M78 27 C84 35, 80 44, 73 48 C68 41, 69 33, 78 27 Z" fill="#FDE047"/>'
    # Fountain pen nib nested securely and artistically under the flames
    '<path d="M60 38 L76 74 L66 96 L54 96 L44 74 Z" fill="url(#goldGrad)" stroke="#FEF3C7" stroke-width="2"/>'
    '<line x1="60" y1="38" x2="60" y2="70" stroke="#0F172A" stroke-width="3"/>'
    '<circle cx="60" cy="70" r="5" fill="#0F172A"/>'
    '<circle cx="60" cy="70" r="2" fill="#FEF08A"/>'
    "</svg>"
)

b64_logo = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")
LOGO_DATA_URI = f"data:image/svg+xml;base64,{b64_logo}"

st.set_page_config(
    page_title="Chitragupta Studio",
    page_icon=LOGO_DATA_URI,
    layout="wide",
)

LOGO_HTML = (
    f'<div style="display:flex;align-items:center;gap:16px;">{LOGO_SVG}'
    '<div><div style="font-size:24px;font-weight:900;letter-spacing:0.5px;color:#FACC15;">CHITRAGUPTA STUDIO</div>'
    '<div style="font-size:12px;color:#94A3B8;font-weight:700;letter-spacing:1px;">✦ SCRIPT WRITING STUDIO &amp; ACADEMY</div></div></div>'
)

pwa_manifest = {
    "name": "Chitragupta Studio",
    "short_name": "Chitragupta Studio",
    "start_url": "./",
    "display": "standalone",
    "background_color": "#0D111A",
    "theme_color": "#F59E0B",
    "icons": [
        {
            "src": LOGO_DATA_URI,
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any maskable",
        }
    ],
}
mb64 = base64.b64encode(
    json.dumps(pwa_manifest, separators=(",", ":")).encode("utf-8")
).decode("utf-8")

pwa_injection = f"""
<meta name="theme-color" content="#F59E0B">
<link rel="icon" type="image/svg+xml" href="{LOGO_DATA_URI}">
<link rel="apple-touch-icon" href="{LOGO_DATA_URI}">
<link rel="manifest" href="data:application/manifest+json;base64,{mb64}">
<style>
header {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
#MainMenu {{ visibility: hidden; }}
.stDeployButton {{ display: none !important; }}
.stApp {{ background: #0D111A; color: #F1F5F9; top: 0px !important; }}
section[data-testid="stSidebar"] {{ background:#131824!important; border-right:1px solid #263044; }}
.paper {{ background:#FFF; color:#111; font-family:'Courier New', monospace; padding:36px 44px; border-radius:6px; box-shadow:0 10px 28px rgba(0,0,0,.6); max-width:850px; margin:12px auto; line-height:1.65; white-space:pre-wrap; border-top:5px solid #F59E0B; }}
.card {{ background:#1A2234; border:1px solid #334155; border-radius:10px; padding:15px; margin-bottom:12px; }}
.frame {{ background:#0B0F19; border:1px dashed #F59E0B; border-radius:6px; padding:13px; text-align:center; color:#FDE68A; font-family:monospace; margin:8px 0; }}
</style>
"""
components.html(pwa_injection, height=0, width=0)

# ==========================================
# 3. MASTERCLASS MODULES
# ==========================================
MODULES = [
    ("M01", "01 ✦ Core Premise, Logline & High-Concept Hook"),
    ("M02", "02 ✦ Architecture of Character Development"),
    ("M03", "03 ✦ Theme, Moral Premise & Psychological Truth"),
    ("M04", "04 ✦ 3-Act Structure & Crucial Narrative Beats"),
    ("M05", "05 ✦ Scene Dynamics, Micro-Arcs & Polarity Shifts"),
    ("M06", "06 ✦ Conflict Types, Escalation & Ticking Clocks"),
    ("M07", "07 ✦ Cinematic Genres, Sub-Genres & Tone"),
    ("M08", "08 ✦ Subtext, Visual Storytelling & 'Show, Don't Tell'"),
    ("M09", "09 ✦ Master Dialogue Writing & Voice Differentiation"),
    ("M10", "10 ✦ Sub-Plots, B-Stories & Narrative Pacing"),
    ("M11", "11 ✦ Climax, Crisis & Emotional Resolution"),
    ("M12", "12 ✦ Master Screenplay Formatting & Auto-Storyboarding"),
]

# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================
def hpw(p: str) -> str:
    return hashlib.sha256(p.encode("utf-8")).hexdigest()


def load_db() -> dict:
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_db(d: dict) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def make_qr(amt: str, note: str) -> bytes:
    qr = qrcode.make(
        f"upi://pay?pa={UPI_ID}&pn=Chitragupta_Studio&am={amt}&cu=INR&tn={note}"
    )
    buf = BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()


def save_proj(email: str, title: str, genre: str, steps: dict, sb: list):
    cu = re.sub(r"[^a-zA-Z0-9]", "_", email)
    ct = re.sub(r"[^a-zA-Z0-9]", "_", title or "Untitled")
    fn = f"{cu}__{ct}_{genre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    txt = (
        f"PROJECT: {(title or 'UNTITLED').upper()} | GENRE: {genre}\n"
        + "=" * 50
        + "\n\n"
        + "\n\n".join(
            f"### {k} ###\n{v}" for k, v in steps.items() if v.strip()
        )
    )
    with open(os.path.join(DIR, fn + ".txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    with open(os.path.join(DIR, fn + ".json"), "w", encoding="utf-8") as f:
        json.dump({"steps": steps, "storyboard": sb}, f, indent=2, ensure_ascii=False)
    return fn + ".txt", txt


STEPS = [m[1] for m in MODULES]

for k, v in [
    ("logged_in", False),
    ("user", {}),
    ("steps", {s: "" for s in STEPS}),
    ("sb", []),
    ("title", "UNTITLED"),
    ("theme", "Light"),
    ("fsize", 15),
    ("idx", 0),
    ("lang", "English"),
]:
    if k not in st.session_state:
        st.session_state[k] = v

st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown("---")

# ==========================================
# 5. AUTHENTICATION & PERSISTENT SESSION
# ==========================================
if not st.session_state.logged_in:
    _, col, _ = st.columns([1, 1.3, 1])
    with col:
        st.subheader("Welcome to Chitragupta Studio")
        t1, t2 = st.tabs(["🔐 Sign In", "✨ Create Account"])
        db = load_db()
        with t1:
            le = st.text_input("Email:", key="login_email")
            lp = st.text_input("Password:", type="password", key="login_password")
            if st.button("🚀 Enter Studio", use_container_width=True, type="primary"):
                ek = le.strip().lower()
                if ek in db and db[ek]["password"] in (hpw(lp), lp):
                    st.session_state.logged_in = True
                    st.session_state.user = db[ek]
                    st.rerun()
                else:
                    st.error("Invalid email or password!")
        with t2:
            rn = st.text_input("Full Name:", key="reg_name")
            rem = st.text_input("Email:", key="reg_email")
            rph = st.text_input("10-Digit Phone:", max_chars=10, key="reg_phone")
            rp = st.text_input("Password:", type="password", key="reg_password")
            if st.button("⚡ Create Account", use_container_width=True, type="primary"):
                ek = rem.strip().lower()
                if (
                    not rn.strip()
                    or "@" not in ek
                    or not re.match(r"^[6-9]\d{9}$", rph.strip())
                    or not rp
                ):
                    st.error("Fill all fields correctly!")
                elif ek in db:
                    st.error("Email already registered!")
                else:
                    db[ek] = {
                        "name": rn.strip(),
                        "email": ek,
                        "phone": rph.strip(),
                        "password": hpw(rp),
                        "is_pro": False,
                        "is_academy": False,
                    }
                    save_db(db)
                    st.success("Account created! Switch to Sign In.")
else:
    u = st.session_state.user
    db = load_db()
    is_acad = u.get("is_academy", False)
    is_pro = u.get("is_pro", False) or is_acad
    is_admin = u.get("email", "").lower() == ADMIN_EMAIL

    with st.sidebar:
        tier_label = (
            "🎓 ACADEMY + PRO"
            if is_acad
            else ("🔥 PRO STUDIO" if is_pro else "🌱 FREE PLAN")
        )
        if is_admin:
            tier_label += " 👑 (ADMIN)"
        st.info(f"✍️ {u['name']}\n\n{tier_label}")
        nav = st.radio(
            "Navigation",
            [
                "✒️ Interactive Writing Studio",
                "🎓 Masterclass Academy (₹6000)",
                "🗂️ Saved Projects",
                "💎 Membership Plans",
                "⚙️ Settings & Account",
            ],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.session_state.title = st.text_input(
            "🎬 Project Title:", value=st.session_state.title
        )
        done = sum(1 for v in st.session_state.steps.values() if v.strip())
        st.caption(f"📊 Pages Completed: {done} / {len(STEPS)}")
        st.progress(done / len(STEPS))
        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = {}
            st.rerun()

    # ==========================================
    # 6. MAIN STUDIO WORKSPACE
    # ==========================================
    if nav == "✒️ Interactive Writing Studio":
        st.subheader(
            f"📜 {st.session_state.title.upper()} — Written by {u['name']}"
        )

        if not is_pro:
            st.error(
                "🔒 **Membership Required:** Activate **Monthly Pro (₹200)** or "
                "higher to unlock the Interactive Writing Studio."
            )
            st.info("Go to '💎 Membership Plans' to activate your account.")
            st.stop()

        cA, _ = st.columns(2)
        genre = cA.selectbox(
            "🎭 Genre:",
            ["Action", "Thriller", "Romance", "Comedy", "Sci-Fi", "Horror", "Drama"],
        )

        step_select = st.radio(
            "Select Writing Stage:",
            STEPS,
            index=st.session_state.idx,
            horizontal=True,
            label_visibility="collapsed",
        )
        st.session_state.idx = STEPS.index(step_select)

        tab_v, tab_t, tab_i = st.tabs(
            ["🎙️ Voice Input", "⌨️ Text Input", "🖼️ Photo/Document Upload"]
        )
        aud_file = tab_v.audio_input("Record your spoken ideas:")
        txt_input = tab_t.text_area(
            "Type your notes or narrative beats (or leave blank to build from previous pages):",
            height=95,
            key="main_text_input"
        )
        img_files = tab_i.file_uploader(
            "Upload handwritten script pages, notes, or storyboards (Images/PDFs):",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "pdf"],
            key="main_img_uploader"
        )

        prev_context = "\n".join(
            f"[{k}]\n{v}"
            for k, v in list(st.session_state.steps.items())[: st.session_state.idx]
            if v.strip()
        )

        enforce_rule = (
            " STRICT RULE: Generate the entire output strictly and purely in "
            "English. Do not use any non-English scripts, terms, or translations."
        )

        if step_select == "12 ✦ Master Screenplay Formatting & Auto-Storyboarding":
            st.info(
                "ℹ️ **Note on Stage 12:** Use the AI button below to generate "
                "Auto-Storyboard shots from your notes and previous stages."
            )
            if st.button("🤖 Auto-Generate Storyboard Frames from Notes", type="primary"):
                try:
                    prompt_text = (
                        f"Expert Hollywood Storyboard Artist. Title: {st.session_state.title}, "
                        f"Writer: {u['name']}, Genre: {genre}.{enforce_rule}\n"
                        f"Previous stages context:\n{prev_context}\nNotes: {txt_input}\n"
                        "Return valid JSON with key 'storyboard' (list of 6 shot objects: "
                        "shot_number, camera_angle, visual_action, lighting_mood, dialogue_audio)."
                    )
                    content_parts = [prompt_text]
                    if aud_file:
                        content_parts.append(
                            types.Part.from_bytes(
                                data=aud_file.getvalue(), mime_type="audio/wav"
                            )
                        )
                    if img_files:
                        for img in img_files:
                            mime = "application/pdf" if img.type == "application/pdf" else "image/jpeg"
                            content_parts.append(
                                types.Part.from_bytes(data=img.getvalue(), mime_type=mime)
                            )

                    with st.spinner("Generating Auto-Storyboard Sequence..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=content_parts,
                            config=types.GenerateContentConfig(
                                response_mime_type="application/json"
                            ),
                        )
                        data = json.loads(response.text or "{}")
                        st.session_state.sb = data.get("storyboard", [])
                        st.success("Auto-Storyboard generated successfully!")
                except Exception as e:
                    st.error(f"Storyboarding Error: {e}")
        else:
            if st.button(f"🔥 Process & Generate Stage: {step_select}", type="primary"):
                try:
                    prompt_text = (
                        f"Master Screenplay Consultant. Title: {st.session_state.title}, "
                        f"Genre: {genre}, Stage: {step_select}.{enforce_rule}\n"
                        f"Previous stages context:\n{prev_context}"
                    )
                    content_parts = [prompt_text]
                    if aud_file:
                        content_parts.append(
                            types.Part.from_bytes(
                                data=aud_file.getvalue(), mime_type="audio/wav"
                            )
                        )
                    if txt_input.strip():
                        content_parts.append(f"\nInput Notes: {txt_input}")
                    if img_files:
                        for img in img_files:
                            mime = "application/pdf" if img.type == "application/pdf" else "image/jpeg"
                            content_parts.append(
                                types.Part.from_bytes(data=img.getvalue(), mime_type=mime)
                            )

                    if (
                        not aud_file
                        and not txt_input.strip()
                        and not img_files
                        and not prev_context.strip()
                    ):
                        st.warning("Provide voice, text, or document/image input first!")
                        st.stop()

                    with st.spinner(f"Processing and generating {step_select}..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash", contents=content_parts
                        )
                        st.session_state.steps[step_select] = response.text or ""

                    save_proj(
                        u["email"],
                        st.session_state.title,
                        genre,
                        st.session_state.steps,
                        st.session_state.sb,
                    )
                    st.success(f"{step_select} processed and saved successfully!")
                except Exception as e:
                    st.error(f"Execution Error: {e}")

        output_content = st.session_state.steps[step_select]
        st.markdown("---")
        bg_color = "#FFFFFF" if st.session_state.theme == "Light" else "#1A2234"
        fg_color = "#111111" if st.session_state.theme == "Light" else "#F1F5F9"

        if step_select == "12 ✦ Master Screenplay Formatting & Auto-Storyboarding":
            tab_doc, tab_board, tab_edit = st.tabs(
                ["Master Screenplay Document", "Auto Storyboard & Camera Angles", "Edit Screenplay"]
            )
            tab_doc.markdown(
                f'<div class="paper" style="background:{bg_color};color:{fg_color};font-size:{st.session_state.fsize}px;">{output_content}</div>',
                unsafe_allow_html=True,
            )
            with tab_board:
                if not st.session_state.sb:
                    st.info("No storyboard frames generated yet.")
                else:
                    cols = st.columns(2)
                    for idx_s, frame_data in enumerate(st.session_state.sb):
                        cols[idx_s % 2].markdown(
                            f"""<div class="frame">
                            <b>{frame_data.get("shot_number", f"SHOT {idx_s+1}")} | 🎥 {frame_data.get("camera_angle", "")}</b><br>
                            {frame_data.get("visual_action", "")}<br>
                            💡 {frame_data.get("lighting_mood", "")}<br>
                            🔊 {frame_data.get("dialogue_audio", "")}
                            </div>""",
                            unsafe_allow_html=True,
                        )
            edited_text = tab_edit.text_area("Edit Master Screenplay:", output_content, height=450)
            if tab_edit.button("Save Screenplay Edits"):
                st.session_state.steps[step_select] = edited_text
                st.rerun()
        else:
            tab_view, tab_modify = st.tabs([f"{step_select} Document", "Edit Document"])
            tab_view.markdown(
                f'<div class="paper" style="background:{bg_color};color:{fg_color};font-size:{st.session_state.fsize}px;">{output_content}</div>',
                unsafe_allow_html=True,
            )
            edited_stage = tab_modify.text_area("Edit Stage Content:", output_content, height=350)
            if tab_modify.button("Save Stage Edits"):
                st.session_state.steps[step_select] = edited_stage
                st.rerun()

        if st.session_state.idx < len(STEPS) - 1 and st.button(
            f"Proceed to Next Stage: {STEPS[st.session_state.idx + 1]}", type="primary"
        ):
            st.session_state.idx += 1
            st.rerun()

        _, complete_text = save_proj(
            u["email"],
            st.session_state.title,
            genre,
            st.session_state.steps,
            st.session_state.sb,
        )
        c_download1, c_download2 = st.columns(2)
        c_download1.download_button(
            "Download Complete Screenplay Bible (.txt)",
            complete_text,
            f"{st.session_state.title}_Full_Screenplay.txt",
            use_container_width=True,
        )
        if c_download2.button("Reset All Writing Stages", use_container_width=True):
            st.session_state.steps = {s: "" for s in STEPS}
            st.session_state.sb = []
            st.session_state.idx = 0
            st.rerun()

    # ==========================================
    # 7. MASTERCLASS ACADEMY
    # ==========================================
    elif nav == "🎓 Masterclass Academy (₹6000)":
        st.header("Screenwriting Masterclass Academy")
        if not is_acad:
            st.warning(
                "🔒 **Academy Membership Locked:** Unlock all 12 Masterclass "
                "Video Modules, MP4 uploads, and AI Mentor with ₹6,000."
            )

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("12-Module Master Curriculum")
            for m in MODULES:
                st.markdown(f"✦ **{m[1]}**")
        with col2:
            st.subheader("Instant Activation (₹6,000)")
            st.image(
                make_qr("6000", f"Acad_{u['phone']}"),
                caption="Scan & Pay ₹6,000 via UPI",
                width=240,
            )
            if is_admin:
                act_code = st.text_input("Activation Code:", type="password")
                if st.button("Activate Now", type="primary"):
                    if act_code == ACAD_CODE:
                        db[u["email"]]["is_academy"] = True
                        db[u["email"]]["is_pro"] = True
                        save_db(db)
                        st.session_state.user["is_academy"] = True
                        st.session_state.user["is_pro"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Activation Code!")
            else:
                st.info(
                    f"Complete UPI payment and share screenshot with Admin on WhatsApp ({WA_NUM})."
                )

        if is_acad:
            st.success("🎓 Masterclass Academy Unlocked!")
            st.session_state.lang = st.selectbox(
                "🌐 Select Book & Mentor Language:",
                ["English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Bengali", "Marathi"],
            )
            selected_module_title = st.selectbox("Select Masterclass Module:", STEPS)
            mod_data = next(m for m in MODULES if m[1] == selected_module_title)
            mod_id = mod_data[0]

            t_vid_up, t_vid_play, t_ment = st.tabs(
                ["📤 Upload MP4 Lesson Video", "🎬 Watch Lesson Video", "🤖 AI Mentor Review"]
            )
            with t_vid_up:
                uploaded_vid = st.file_uploader(f"Upload MP4 for {mod_id}:", type=["mp4"])
                if uploaded_vid and st.button(f"Save Video for {mod_id}"):
                    vid_path = os.path.join(VID_DIR, f"{mod_id}_lesson.mp4")
                    with open(vid_path, "wb") as f:
                        f.write(uploaded_vid.getbuffer())
                    st.success(f"Video saved for {mod_id}!")
            with t_vid_play:
                vid_path = os.path.join(VID_DIR, f"{mod_id}_lesson.mp4")
                if os.path.exists(vid_path):
                    st.video(vid_path)
                else:
                    st.warning("No video uploaded for this module yet.")
            with t_ment:
                user_exercise = st.text_area("Paste your practice work for AI Mentor review:")
                if st.button("Evaluate Work") and user_exercise.strip():
                    with st.spinner("Analyzing with AI Mentor..."):
                        res = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=[
                                f"Expert AI Mentor for {mod_data[1]}. Review in {st.session_state.lang}: {user_exercise}"
                            ],
                        )
                        st.markdown(
                            f'<div class="card"><h4>🤖 AI Mentor Response:</h4>{res.text}</div>',
                            unsafe_allow_html=True,
                        )

    # ==========================================
    # 8. SAVED PROJECTS
    # ==========================================
    elif nav == "🗂️ Saved Projects":
        st.header("Saved Project Binder")
        cu = re.sub(r"[^a-zA-Z0-9]", "_", u["email"])
        project_files = sorted(
            [f for f in os.listdir(DIR) if f.startswith(cu + "__") and f.endswith(".txt")],
            reverse=True,
        )
        if not project_files:
            st.info("No saved projects yet.")
        else:
            sel_project = st.selectbox("Select Project:", project_files)
            project_path = os.path.join(DIR, sel_project)
            colA, colB = st.columns(2)
            if colA.button("Load All Stages into Studio", use_container_width=True, type="primary"):
                json_path = project_path.replace(".txt", ".json")
                if os.path.exists(json_path):
                    with open(json_path, "r", encoding="utf-8") as f:
                        json_data = json.load(f)
                    st.session_state.steps = json_data.get("steps", st.session_state.steps)
                    st.session_state.sb = json_data.get("storyboard", [])
                st.success("Loaded! Switch to 'Interactive Writing Studio'.")
            if colB.button("Delete Project", use_container_width=True):
                os.remove(project_path)
                json_path = project_path.replace(".txt", ".json")
                if os.path.exists(json_path):
                    os.remove(json_path)
                st.rerun()
            with open(project_path, "r", encoding="utf-8") as f:
                content = f.read()
            st.markdown(f'<div class="paper">{content}</div>', unsafe_allow_html=True)

    # ==========================================
    # 9. MEMBERSHIP PLANS
    # ==========================================
    elif nav == "💎 Membership Plans":
        st.header("Studio Membership Plans")
        colA, colB = st.columns(2)
        with colA:
            chosen_plan = st.radio(
                "Choose Plan:",
                ["Monthly Pro — ₹200", "Yearly Pro — ₹1000", "Masterclass Academy + Pro — ₹6000"],
            )
            plan_amt = "200" if "200" in chosen_plan else ("1000" if "1000" in chosen_plan else "6000")
            st.image(
                make_qr(plan_amt, f"Plan_{plan_amt}_{u['phone']}"),
                caption=f"Scan & Pay ₹{plan_amt}",
                width=240,
            )
        with colB:
            if is_admin:
                code_input = st.text_input("Activation Code:", type="password")
                if st.button("Activate On-Time", type="primary"):
                    if code_input == ACAD_CODE:
                        db[u["email"]]["is_academy"] = True
                        db[u["email"]]["is_pro"] = True
                        save_db(db)
                        st.session_state.user["is_academy"] = True
                        st.session_state.user["is_pro"] = True
                        st.rerun()
                    elif code_input == PRO_CODE:
                        db[u["email"]]["is_pro"] = True
                        save_db(db)
                        st.session_state.user["is_pro"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Activation Code!")
            else:
                st.info(
                    f"Complete UPI payment and share screenshot with Admin on WhatsApp ({WA_NUM})."
                )

    # ==========================================
    # 10. SETTINGS & ACCOUNT
    # ==========================================
    elif nav == "⚙️ Settings & Account":
        st.header("Studio Settings & Account")
        tab_prof, tab_theme, tab_pass = st.tabs(["Profile", "Paper Settings", "Password"])
        with tab_prof:
            new_name = st.text_input("Writer Name:", u["name"])
            new_phone = st.text_input("Phone:", u["phone"], max_chars=10)
            if (
                st.button("Save Profile")
                and new_name.strip()
                and re.match(r"^[6-9]\d{9}$", new_phone.strip())
            ):
                db[u["email"]]["name"] = new_name.strip()
                db[u["email"]]["phone"] = new_phone.strip()
                save_db(db)
                st.session_state.user["name"] = new_name.strip()
                st.session_state.user["phone"] = new_phone.strip()
                st.success("Profile updated!")
        with tab_theme:
            st.session_state.theme = st.select_slider("Paper Theme:", options=["Light", "Dark"])
            st.session_state.fsize = st.slider("Font Size:", 12, 20, st.session_state.fsize)
        with tab_pass:
            old_p = st.text_input("Old Password:", type="password")
            new_p = st.text_input("New Password:", type="password")
            if st.button("Change Password"):
                if db[u["email"]]["password"] in (hpw(old_p), old_p) and len(new_p) >= 4:
                    db[u["email"]]["password"] = hpw(new_p)
                    save_db(db)
                    st.success("Password changed!")
                else:
                    st.error("Check old password or new password length (min 4 chars).")
