import base64
import hashlib
import io
import json
import os
import re
from datetime import datetime
from io import BytesIO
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
)
LIVE_APP_URL = "https://streamlit.app"
UPI_ID, WA_NUM = "9392584169-2@axl", "+91 9392584169"
PRO_CODE, ACAD_CODE = "Shasta", "Shasta6000"
DB_FILE, DIR = "users_db.json", "saved_scripts"
os.makedirs(DIR, exist_ok=True)

client = genai.Client(api_key=API_KEY)

st.set_page_config(
    page_title="Chitragupta AI Studio", page_icon="🔥", layout="wide"
)

# ==========================================
# 2. LOGO, THEME & STYLING
# ==========================================
LOGO_SVG = (
    '<svg width="52" height="52" viewBox="0 0 120 120"'
    ' xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g"'
    ' x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%"'
    ' stop-color="#FFF099"/><stop offset="50%" stop-color="#FFD700"/><stop'
    ' offset="100%" stop-color="#B8860B"/></linearGradient><linearGradient'
    ' id="f" x1="0%" y1="100%" x2="100%" y2="0%"><stop offset="0%"'
    ' stop-color="#FF2A00"/><stop offset="50%" stop-color="#FF8C00"/><stop'
    ' offset="100%" stop-color="#FFEA00"/></linearGradient></defs><circle'
    ' cx="60" cy="60" r="54" fill="#0B0F19" stroke="url(#g)"'
    ' stroke-width="3.5"/><path d="M88 30 C68 12, 32 16, 20 46 C10 72, 26 102,'
    " 58 104 C74 105, 86 98, 92 88 C78 96, 56 96, 42 82 C28 68, 30 42, 48"
    ' 28 C60 20, 76 22, 88 30 Z" fill="url(#f)"/><path d="M82 18 C74 22, 68'
    ' 26, 74 32 C78 28, 84 26, 88 30 C88 24, 86 20, 82 18 Z"'
    ' fill="#FFEA00"/><path d="M62 34 L78 66 L68 90 L56 90 L46 66 Z"'
    ' fill="url(#g)" stroke="#78350F" stroke-width="1.2"/><line x1="62"'
    ' y1="34" x2="62" y2="64" stroke="#0B0F19" stroke-width="2"/><circle'
    ' cx="62" cy="64" r="3.5" fill="#0B0F19"/></svg>'
)
LOGO_HTML = (
    f'<div style="display:flex;align-items:center;gap:12px;">{LOGO_SVG}<div><div'
    ' style="font-size:20px;font-weight:900;color:#FFD700;">CHITRAGUPTA'
    ' AI</div><div style="font-size:11px;color:#94A3B8;font-weight:600;">✦ PRO'
    " FILM STUDIO &amp; ACADEMY</div></div></div>"
)

b64_logo = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")
pwa_manifest = {
    "name": "Chitragupta AI Studio",
    "short_name": "Chitragupta AI",
    "start_url": "./",
    "display": "standalone",
    "background_color": "#0D111A",
    "theme_color": "#F59E0B",
    "icons": [
        {
            "src": f"data:image/svg+xml;base64,{b64_logo}",
            "sizes": "512x512",
            "type": "image/svg+xml",
        }
    ],
}
mb64 = base64.b64encode(json.dumps(pwa_manifest).encode("utf-8")).decode(
    "utf-8"
)

pwa_injection = f"""
<meta name="theme-color" content="#F59E0B">
<link rel="manifest" href="data:application/manifest+json;base64,{mb64}">
<style>
/* Hide Streamlit Header, Footer, and Deploy Button */
header {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
#MainMenu {{ visibility: hidden; }}
.stDeployButton {{ display: none !important; }}
.stApp {{ background: #0D111A; color: #F1F5F9; top: 0px !important; }}
section[data-testid="stSidebar"] {{ background:#131824!important; border-right:1px solid #263044; }}
.paper {{ background:#FFF; color:#111; font-family:'Courier New', monospace; padding:36px 44px; border-radius:6px; box-shadow:0 10px 28px rgba(0,0,0,.6); max-width:850px; margin:12px auto; line-height:1.65; white-space:pre-wrap; border-top:5px solid #F59E0B; }}
.card {{ background:#1A2234; border:1px solid #334155; border-radius:10px; padding:15px; margin-bottom:12px; }}
.frame {{ background:#0B0F19; border:1px dashed #F59E0B; border-radius:6px; padding:13px; text-align:center; color:#FDE68A; font-family:monospace; margin:8px 0; }}
.book {{ background:#FFFDF9; color:#1E293B; font-family:Georgia, serif; padding:32px 40px; border-radius:6px; border-left:6px solid #EA580C; line-height:1.75; white-space:pre-wrap; }}
</style>
"""
components.html(pwa_injection, height=0, width=0)

# ==========================================
# 3. MASTERCLASS MODULES
# ==========================================
MODULES = [
    (
        "M1",
        "01 ✦ Story Core & Logline",
        ["00:00 Story Seed", "05:00 Logline Formula", "11:00 Commercial Hook"],
        (
            "CHAPTER 1: STORY CORE & LOGLINE\nCompress your movie into 2 punchy"
            " sentences: Flawed Hero + Inciting Incident + Concrete Goal +"
            " Ticking-Clock Stakes. Never reveal the climax."
        ),
    ),
    (
        "M2",
        "02 ✦ Core Theme & Moral Premise",
        [
            "00:00 Plot vs Theme",
            "06:30 Internal Lie vs Truth",
            "13:00 Moral Argument",
        ],
        (
            "CHAPTER 2: CORE THEME & MORAL PREMISE\nPlot is what happens; Theme"
            " is what it means. Start the hero believing a psychological Lie"
            " and force them through conflict to discover the Truth."
        ),
    ),
    (
        "M3",
        "03 ✦ Character Architecture",
        [
            "00:00 Want vs Need",
            "08:00 Worthy Opponent",
            "15:00 Character Web",
        ],
        (
            "CHAPTER 3: CHARACTER ARCHITECTURE\nWant drives the physical plot;"
            " Need drives emotional healing. Build an antagonist fighting for"
            " the same goal from an opposing moral worldview."
        ),
    ),
    (
        "M4",
        "04 ✦ Scene Outline & Narrative Spine",
        ["00:00 Narrative Arc", "07:00 Therefore / But Rule"],
        (
            "CHAPTER 4: NARRATIVE SPINE\nWrite the prose spine in present tense."
            " Connect every event with THEREFORE and BUT—never 'and then'."
        ),
    ),
    (
        "M5",
        "05 ✦ 3-Act Structure & Beats",
        [
            "00:00 Act 1 Setup",
            "09:00 Plot Point 1",
            "16:00 Midpoint & All Is Lost",
        ],
        (
            "CHAPTER 5: 3-ACT PARADIGM\nAct 1 (25%): Setup & Catalyst. Act 2"
            " (50%): Escalation, Midpoint Shift, All Is Lost. Act 3 (25%):"
            " Final Battle & Resolution."
        ),
    ),
    (
        "M6",
        "06 ✦ Sequence & Polarity Shift",
        ["00:00 Grouping Sequences", "08:00 (+) to (-) Turns"],
        (
            "CHAPTER 6: SEQUENCE & POLARITY SHIFT\nOrganize major dramatic"
            " sequences. Every sequence must flip the hero's emotional or"
            " tactical charge from (+) to (-) or (-) to (+)."
        ),
    ),
    (
        "M7",
        "07 ✦ Single-Line Scene Breakdown",
        ["00:00 Scene Cards", "08:00 Show Don't Tell"],
        (
            "CHAPTER 7: SINGLE-LINE SCENE BREAKDOWN\nList every scene (45-60"
            " scenes) in one crisp line: Location, Conflict, Outcome. Keep"
            " dialogue tight and use subtext."
        ),
    ),
    (
        "M8",
        "08 ✦ Master Screenplay & Storyboard",
        ["00:00 Script Formatting", "08:00 Camera Direction"],
        (
            "CHAPTER 8: MASTER SCREENPLAY & STORYBOARD\n1 page = 1 minute of"
            " screen time. Write active present-tense visuals and translate"
            " key beats into Wide, Low-Angle, and Close-Up camera shots."
        ),
    ),
]

# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================


def hpw(p):
    return hashlib.sha256(p.encode()).hexdigest()


def load_db():
    return (
        json.load(open(DB_FILE, "r", encoding="utf-8"))
        if os.path.exists(DB_FILE)
        else {}
    )


def save_db(d):
    json.dump(
        d, open(DB_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False
    )


def make_qr(amt, note):
    qr = qrcode.make(
        f"upi://pay?pa={UPI_ID}&pn=Chitragupta_AI&am={amt}&cu=INR&tn={note}"
    )
    b = BytesIO()
    qr.save(b, format="PNG")
    return b.getvalue()


def build_app_html():
    b64 = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")
    m = {
        "name": "Chitragupta AI Studio",
        "short_name": "Chitragupta AI",
        "start_url": LIVE_APP_URL,
        "display": "standalone",
        "background_color": "#0D111A",
        "theme_color": "#F59E0B",
        "icons": [
            {
                "src": f"data:image/svg+xml;base64,{b64}",
                "sizes": "512x512",
                "type": "image/svg+xml",
            }
        ],
    }
    mb64 = base64.b64encode(json.dumps(m).encode("utf-8")).decode("utf-8")
    return (
        "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta"
        ' name="viewport" content="width=device-width,initial-scale=1.0"><title>Chitragupta'
        f' AI</title><link rel="icon"'
        f' href="data:image/svg+xml;base64,{b64}"><link rel="manifest"'
        f' href="data:application/manifest+json;base64,{mb64}"><meta'
        f' http-equiv="refresh" content="1;url={LIVE_APP_URL}"></head><body'
        ' style="background:#0D111A;color:#FFD700;display:flex;align-items:center;justify-content:center;height:100vh;font-family:sans-serif;text-align:center;"><div>'
        f"{LOGO_SVG}<h2>CHITRAGUPTA AI</h2><a href='{LIVE_APP_URL}'"
        ' style="background:#F59E0B;color:#000;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:bold;">Launch'
        " Studio</a></div></body></html>"
    )


def save_proj(email, title, genre, steps, sb):
    cu = re.sub(r"[^a-zA-Z0-9]", "_", email)
    ct = re.sub(r"[^a-zA-Z0-9]", "_", title or "Untitled")
    fn = f"{cu}__{ct}_{genre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    txt = (
        f"PROJECT: {title.upper()} | GENRE: {genre}\n"
        + "=" * 50
        + "\n\n"
        + "\n\n".join(
            f"### {k} ###\n{v}" for k, v in steps.items() if v.strip()
        )
    )
    open(os.path.join(DIR, fn + ".txt"), "w", encoding="utf-8").write(txt)
    json.dump(
        {"steps": steps, "storyboard": sb},
        open(os.path.join(DIR, fn + ".json"), "w", encoding="utf-8"),
        indent=2,
        ensure_ascii=False,
    )
    return fn + ".txt", txt


STEPS = [
    "01 ✦ Story Core & Logline",
    "02 ✦ Core Theme & Moral Premise",
    "03 ✦ Character Architecture",
    "04 ✦ Scene Outline & Narrative Spine",
    "05 ✦ 3-Act Structure & Beats",
    "06 ✦ Sequence & Polarity Shift",
    "07 ✦ Single-Line Scene Breakdown",
    "08 ✦ Master Screenplay & Storyboard",
]

for k, v in [
    ("logged_in", False),
    ("user", {}),
    ("steps", {s: "" for s in STEPS}),
    ("sb", []),
    ("title", "UNTITLED"),
    ("theme", "Light"),
    ("fsize", 15),
    ("idx", 0),
]:
    if k not in st.session_state:
        st.session_state[k] = v

c1, c2 = st.columns([4, 1])
c1.markdown(LOGO_HTML, unsafe_allow_html=True)
c2.download_button(
    "⬇️ Install App",
    build_app_html(),
    "Chitragupta_AI.html",
    "text/html",
    use_container_width=True,
    type="primary",
)
st.markdown("---")

# ==========================================
# 5. AUTHENTICATION
# ==========================================
if not st.session_state.logged_in:
    _, col, _ = st.columns([1, 1.3, 1])
    with col:
        st.subheader("Welcome to Chitragupta Studio")
        t1, t2 = st.tabs(["🔐 Sign In", "✨ Create Account"])
        db = load_db()
        with t1:
            le, lp = st.text_input("Email:"), st.text_input(
                "Password:", type="password"
            )
            if st.button(
                "🚀 Enter Studio", use_container_width=True, type="primary"
            ):
                ek = le.strip().lower()
                if ek in db and db[ek]["password"] in (hpw(lp), lp):
                    st.session_state.logged_in = True
                    st.session_state.user = db[ek]
                    st.rerun()
                else:
                    st.error("Invalid email or password!")
        with t2:
            rn, rem, rph, rp = (
                st.text_input("Full Name:"),
                st.text_input("Email:"),
                st.text_input("10-Digit Phone:", max_chars=10),
                st.text_input("Password:", type="password"),
            )
            if st.button(
                "⚡ Create Account", use_container_width=True, type="primary"
            ):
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
    with st.sidebar:
        tier_label = (
            "🎓 ACADEMY + PRO"
            if is_acad
            else ("🔥 PRO STUDIO" if is_pro else "🌱 FREE PLAN")
        )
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
            st.rerun()

    # ==========================================
    # 6. MAIN STUDIO WORKSPACE
    # ==========================================
    if nav == "✒️ Interactive Writing Studio":
        st.subheader(
            f"📜 {st.session_state.title.upper()} — Written by {u['name']}"
        )
        cA, cB = st.columns(2)
        genre = cA.selectbox(
            "🎭 Genre:",
            [
                "Action",
                "Thriller",
                "Romance",
                "Comedy",
                "Sci-Fi",
                "Horror",
                "Drama",
            ],
        )
        step_select = st.radio(
            "Select Writing Stage:",
            STEPS,
            index=st.session_state.idx,
            horizontal=True,
            label_visibility="collapsed",
        )
        st.session_state.idx = STEPS.index(step_select)

        # Multi-modal Input Tabs
        tab_v, tab_t, tab_i = st.tabs(
            ["🎙️ Voice Input", "⌨️ Text Input", "🖼️ Photo/Document Upload"]
        )
        aud_file = tab_v.audio_input("Record your spoken ideas:")
        txt_input = tab_t.text_area(
            "Type your notes or narrative beats (or leave blank to process/build"
            " from previous pages):",
            height=95,
        )
        img_files = tab_i.file_uploader(
            "Upload handwritten script pages, notes, or storyboards (Images/PDFs):",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "pdf"],
        )

        prev_context = "\n".join(
            f"[{k}]\n{v}"
            for k, v in list(st.session_state.steps.items())[
                : st.session_state.idx
            ]
            if v.strip()
        )

        if st.button(
            f"🔥 Process & Generate Stage: {step_select}",
            use_container_width=True,
            type="primary",
        ):
            enforce_rule = (
                " STRICT RULE: Generate the entire output strictly and purely in"
                " the English language. Do not use any non-English scripts,"
                " terms, or translations. Ensure all content is professional,"
                " structured, and grammatically correct English."
            )

            try:
                if step_select == "08 ✦ Master Screenplay & Storyboard":
                    prompt_text = (
                        f"Expert Hollywood Screenwriter & Director. Title:"
                        f" {st.session_state.title}, Writer: {u['name']},"
                        f" Genre: {genre}.{enforce_rule}\nPrevious stages"
                        " context:\n"
                        f"{prev_context}\nAnalyze all inputs (audio/text/images)"
                        " provided. Return valid JSON containing two keys:"
                        " 'screenplay' (complete industry-formatted screenplay"
                        " including Scene Headings, Action Lines, Character"
                        " Names, Parentheticals, Dialogue, and Transitions) and"
                        " 'storyboard' (a list of 6 distinct visual shot objects,"
                        " each containing 'shot_number', 'camera_angle',"
                        " 'visual_action', 'lighting_mood', and"
                        " 'dialogue_audio')."
                    )

                    content_parts = [prompt_text]
                    if aud_file:
                        content_parts.append(
                            types.Part.from_bytes(
                                data=aud_file.getvalue(), mime_type="audio/wav"
                            )
                        )
                    if txt_input.strip():
                        content_parts.append(f"\nNotes: {txt_input}")

                    if img_files:
                        content_parts.append("\nReference Documents / Images:")
                        for img in img_files:
                            bytes_data = img.read()
                            mime = (
                                "application/pdf"
                                if img.type == "application/pdf"
                                else "image/jpeg"
                            )
                            content_parts.append(
                                types.Part.from_bytes(
                                    data=bytes_data, mime_type=mime
                                )
                            )

                    if (
                        not aud_file
                        and not txt_input.strip()
                        and not img_files
                        and not prev_context.strip()
                    ):
                        st.warning(
                            "Record voice, type text, or upload document/image"
                            " pages first!"
                        )
                        st.stop()

                    with st.spinner(
                        "Analyzing multi-modal inputs and generating Master"
                        " Screenplay & Auto-Storyboard..."
                    ):
                        config = types.GenerateContentConfig(
                            response_mime_type="application/json"
                        )
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=content_parts,
                            config=config,
                        )
                        data = json.loads(response.text)
                        st.session_state.steps[step_select] = data.get(
                            "screenplay", ""
                        )
                        st.session_state.sb = data.get("storyboard", [])

                else:
                    prompt_text = (
                        f"Master Screenplay Consultant. Title:"
                        f" {st.session_state.title}, Genre: {genre},"
                        f" Stage: {step_select}.{enforce_rule}\nPrevious"
                        " stages context:\n"
                        f"{prev_context}\nReview all provided inputs"
                        " (audio/text/images) and synthesize them into a"
                        " detailed, structured industry document specifically"
                        " tailored for this stage."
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
                        content_parts.append("\nReference Documents / Images:")
                        for img in img_files:
                            bytes_data = img.read()
                            mime = (
                                "application/pdf"
                                if img.type == "application/pdf"
                                else "image/jpeg"
                            )
                            content_parts.append(
                                types.Part.from_bytes(
                                    data=bytes_data, mime_type=mime
                                )
                            )

                    if (
                        not aud_file
                        and not txt_input.strip()
                        and not img_files
                        and not prev_context.strip()
                    ):
                        st.warning(
                            "Provide voice, text, or document/image input"
                            " first!"
                        )
                        st.stop()

                    with st.spinner(f"Processing and generating {step_select}..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash", contents=content_parts
                        )
                        st.session_state.steps[step_select] = response.text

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

        # Display and Editing Section
        output_content = st.session_state.steps[step_select]
        if output_content:
            st.markdown("---")
            bg_color = (
                "#FFFFFF" if st.session_state.theme == "Light" else "#1A2234"
            )
            fg_color = (
                "#111111" if st.session_state.theme == "Light" else "#F1F5F9"
            )

            if step_select == "08 ✦ Master Screenplay & Storyboard":
                tab_doc, tab_board, tab_edit = st.tabs(
                    [
                        "Master Screenplay Document",
                        "Auto Storyboard & Camera Angles",
                        "Edit Screenplay",
                    ]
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
                edited_text = tab_edit.text_area(
                    "Edit Master Screenplay:", output_content, height=450
                )
                if tab_edit.button("Save Screenplay Edits"):
                    st.session_state.steps[step_select] = edited_text
                    st.rerun()
            else:
                tab_view, tab_modify = st.tabs(
                    [f"{step_select} Document", "Edit Document"]
                )
                tab_view.markdown(
                    f'<div class="paper" style="background:{bg_color};color:{fg_color};font-size:{st.session_state.fsize}px;">{output_content}</div>',
                    unsafe_allow_html=True,
                )
                edited_stage = tab_modify.text_area(
                    f"Edit {step_select}:", output_content, height=350
                )
                if tab_modify.button("Save Stage Edits"):
                    st.session_state.steps[step_select] = edited_stage
                    st.rerun()

            if (
                st.session_state.idx < len(STEPS) - 1
                and st.button(
                    f"Proceed to Next Stage: {STEPS[st.session_state.idx + 1]}",
                    type="primary",
                )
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
            if c_download2.button(
                "Reset All Writing Stages", use_container_width=True
            ):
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
                "Unlock all 8 Pin-to-Pin Video Lessons, AI Mentor & Workbook"
                " with ₹6,000 Academy Membership."
            )
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Pin-to-Pin Curriculum")
            for m in MODULES:
                st.markdown(f"✦ {m[1]}")
        with col2:
            st.subheader("Instant Activation (₹6,000)")
            st.image(
                make_qr("6000", f"Acad_{u['phone']}"),
                caption="Scan & Pay ₹6,000 via UPI",
                width=240,
            )
            st.info(
                f"1. Pay via UPI QR.\n2. Send screenshot to WhatsApp"
                f" {WA_NUM}.\n3. Enter Activation Code below:"
            )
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
        if is_acad:
            st.success(
                "Academy Unlocked! Step-by-step Video Lessons, Book Chapters &"
                " AI Mentor ready."
            )
            full_workbook = "\n\n".join(
                f"{m[1]}\n{'-'*40}\n{m[3]}" for m in MODULES
            )
            st.download_button(
                "Download Complete Masterclass Book (.txt)",
                full_workbook,
                "Masterclass_Workbook.txt",
                use_container_width=True,
                type="primary",
            )
            selected_module_title = st.selectbox(
                "Select Step-by-Step Module:", [m[1] for m in MODULES]
            )
            mod_data = next(
                m for m in MODULES if m[1] == selected_module_title
            )
            t_vid, t_book, t_ment = st.tabs(
                ["Video-Style Lesson", "Book Chapter", "AI Mentor"]
            )
            with t_vid:
                slider_val = st.select_slider(
                    "Lesson Timeline:",
                    options=list(range(len(mod_data[2]))),
                    format_func=lambda i: f"Part {i+1}",
                )
                st.info(f"Now Playing: {mod_data[2][slider_val]}")
                if st.button(
                    "Generate Full Video Lecture Script", type="primary"
                ):
                    with st.spinner("Preparing lecture..."):
                        res = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=(
                                f"Deliver a detailed film-school lecture for"
                                f" {mod_data[1]} covering {mod_data[2]} and"
                                f" {mod_data[3]}. Strictly use ONLY English"
                                " words. Never mention any author or book"
                                " names."
                            ),
                        )
                        st.markdown(
                            f'<div class="card">{res.text}</div>',
                            unsafe_allow_html=True,
                        )
            with t_book:
                st.markdown(
                    f'<div class="book">{mod_data[3]}</div>',
                    unsafe_allow_html=True,
                )
                st.download_button(
                    f"Download {mod_data[0]} Notes",
                    f"{mod_data[1]}\n\n{mod_data[3]}",
                    f"{mod_data[0]}_Notes.txt",
                )
            with t_ment:
                user_exercise = st.text_area(
                    "Paste your practice work for AI Mentor review:"
                )
                if st.button("Evaluate Work") and user_exercise.strip():
                    with st.spinner("Evaluating..."):
                        res = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=(
                                f"Mentor for {mod_data[1]} ({mod_data[3]})."
                                " Critique and improve this student work"
                                f" strictly using ONLY English words, without"
                                f" naming authors/books:\n{user_exercise}"
                            ),
                        )
                        st.markdown(
                            f'<div class="card">{res.text}</div>',
                            unsafe_allow_html=True,
                        )

    # ==========================================
    # 8. SAVED PROJECTS
    # ==========================================
    elif nav == "🗂️ Saved Projects":
        st.header("Saved Project Binder")
        cu = re.sub(r"[^a-zA-Z0-9]", "_", u["email"])
        project_files = sorted(
            [
                f
                for f in os.listdir(DIR)
                if f.startswith(cu + "__") and f.endswith(".txt")
            ],
            reverse=True,
        )
        if not project_files:
            st.info("No saved projects yet.")
        else:
            sel_project = st.selectbox("Select Project:", project_files)
            project_path = os.path.join(DIR, sel_project)
            colA, colB = st.columns(2)
            if colA.button(
                "Load All Stages into Studio",
                use_container_width=True,
                type="primary",
            ):
                json_path = project_path.replace(".txt", ".json")
                if os.path.exists(json_path):
                    json_data = json.load(
                        open(json_path, "r", encoding="utf-8")
                    )
                    st.session_state.steps = json_data.get(
                        "steps", st.session_state.steps
                    )
                    st.session_state.sb = json_data.get("storyboard", [])
                st.success(
                    "Loaded! Switch to 'Interactive Writing Studio'."
                )
            if colB.button("Delete Project", use_container_width=True):
                os.remove(project_path)
                if os.path.exists(project_path.replace(".txt", ".json")):
                    os.remove(project_path.replace(".txt", ".json"))
                st.rerun()
            st.markdown(
                f'<div class="paper">{open(project_path, "r", encoding="utf-8").read()}</div>',
                unsafe_allow_html=True,
            )

    # ==========================================
    # 9. MEMBERSHIP PLANS
    # ==========================================
    elif nav == "💎 Membership Plans":
        st.header("Studio Membership Plans")
        colA, colB = st.columns(2)
        with colA:
            chosen_plan = st.radio(
                "Choose Plan:",
                [
                    "Monthly Pro — ₹200",
                    "Yearly Pro — ₹1000",
                    "Masterclass Academy + Pro — ₹6000",
                ],
            )
            plan_amt = (
                "200"
                if "200" in chosen_plan
                else ("1000" if "1000" in chosen_plan else "6000")
            )
            st.image(
                make_qr(plan_amt, f"Plan_{plan_amt}_{u['phone']}"),
                caption=f"Scan & Pay ₹{plan_amt}",
                width=240,
            )
        with colB:
            st.info(
                f"1. Pay via UPI QR.\n2. Send screenshot to WhatsApp"
                f" {WA_NUM}.\n3. Enter Activation Code below for instant access:"
            )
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

    # ==========================================
    # 10. SETTINGS & ACCOUNT
    # ==========================================
    elif nav == "⚙️ Settings & Account":
        st.header("Studio Settings & Account")
        tab_prof, tab_theme, tab_pass = st.tabs(
            ["Profile", "Paper Settings", "Password"]
        )
        with tab_prof:
            new_name, new_phone = st.text_input(
                "Writer Name:", u["name"]
            ), st.text_input("Phone:", u["phone"], max_chars=10)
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
            st.session_state.theme = st.select_slider(
                "Paper Theme:", options=["Light", "Dark"]
            )
            st.session_state.fsize = st.slider(
                "Font Size:", 12, 20, st.session_state.fsize
            )
        with tab_pass:
            old_p, new_p = st.text_input(
                "Old Password:", type="password"
            ), st.text_input("New Password:", type="password")
            if st.button("Change Password"):
                if db[u["email"]]["password"] in (
                    hpw(old_p),
                    old_p,
                ) and len(new_p) >= 4:
                    db[u["email"]]["password"] = hpw(new_p)
                    save_db(db)
                    st.success("Password changed!")
                else:
                    st.error(
                        "Check old password or new password length (minimum 4"
                        " characters)."
                    )
