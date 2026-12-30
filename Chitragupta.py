import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types
import qrcode
import json
import os
import re
import hashlib
import base64
from io import BytesIO
from datetime import datetime

# 1. CONFIG & SECRETS
API_KEY = st.secrets.get(
    "GEMINI_API_KEY", "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw"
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

# 2. C-SHAPED FIRE + GOLDEN PEN LOGO & UI THEME
LOGO_SVG = '<svg width="52" height="52" viewBox="0 0 120 120" xmlns="http://w3.org"><defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FFF099"/><stop offset="50%" stop-color="#FFD700"/><stop offset="100%" stop-color="#B8860B"/></linearGradient><linearGradient id="f" x1="0%" y1="100%" x2="100%" y2="0%"><stop offset="0%" stop-color="#FF2A00"/><stop offset="50%" stop-color="#FF8C00"/><stop offset="100%" stop-color="#FFEA00"/></linearGradient></defs><circle cx="60" cy="60" r="54" fill="#0B0F19" stroke="url(#g)" stroke-width="3.5"/><path d="M88 30 C68 12, 32 16, 20 46 C10 72, 26 102, 58 104 C74 105, 86 98, 92 88 C78 96, 56 96, 42 82 C28 68, 30 42, 48 28 C60 20, 76 22, 88 30 Z" fill="url(#f)"/><path d="M82 18 C74 22, 68 26, 74 32 C78 28, 84 26, 88 30 C88 24, 86 20, 82 18 Z" fill="#FFEA00"/><path d="M62 34 L78 66 L68 90 L56 90 L46 66 Z" fill="url(#g)" stroke="#78350F" stroke-width="1.2"/><line x1="62" y1="34" x2="62" y2="64" stroke="#0B0F19" stroke-width="2"/><circle cx="62" cy="64" r="3.5" fill="#0B0F19"/></svg>'
LOGO_HTML = f'<div style="display:flex;align-items:center;gap:12px;">{LOGO_SVG}<div><div style="font-size:20px;font-weight:900;color:#FFD700;">CHITRAGUPTA AI</div><div style="font-size:11px;color:#94A3B8;font-weight:600;">✦ PRO FILM STUDIO &amp; ACADEMY</div></div></div>'

# PWA MANIFEST INJECTION & CSS TO HIDE STREAMLIT BRANDING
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
    
    .stApp {{
        background: #0D111A;
        color: #F1F5F9;
        top: 0px !important;
    }}
    section[data-testid="stSidebar"]{{background:#131824!important;border-right:1px solid #263044;}}
    .paper{{background:#FFF;color:#111;font-family:'Courier New',monospace;padding:36px 44px;border-radius:6px;box-shadow:0 10px 28px rgba(0,0,0,.6);max-width:850px;margin:12px auto;line-height:1.65;white-space:pre-wrap;border-top:5px solid #F59E0B;}}
    .card{{background:#1A2234;border:1px solid #334155;border-radius:10px;padding:15px;margin-bottom:12px;}}
    .frame{{background:#0B0F19;border:1px dashed #F59E0B;border-radius:6px;padding:13px;text-align:center;color:#FDE68A;font-family:monospace;margin:8px 0;}}
    .book{{background:#FFFDF9;color:#1E293B;font-family:Georgia,serif;padding:32px 40px;border-radius:6px;border-left:6px solid #EA580C;line-height:1.75;white-space:pre-wrap;}}
</style>
"""
components.html(pwa_injection, height=0, width=0)

# 3. MASTERCLASS MODULES (8 LESSONS)
MODULES = [
    (
        "M1",
        "01 ✦ Katha Beejam & Logline",
        ["00:00 Story Seed", "05:00 Logline Formula", "11:00 Commercial Hook", "15:00 Stakes & Irony"],
        "CHAPTER 1: KATHA BEEJAM & LOGLINE\nCompress your movie into 2 punchy sentences: Flawed Hero + Inciting Incident + Concrete Goal + Ticking-Clock Stakes. Never reveal the climax.",
    ),
    (
        "M2",
        "02 ✦ Moral Premise & Theme",
        ["00:00 Plot vs Theme", "06:30 Internal Lie vs Truth", "13:00 Character Chorus", "18:00 Emotional Core"],
        "CHAPTER 2: THEME & MORAL ARCHITECTURE\nPlot is what happens; Theme is what it means. Start the hero believing a psychological Lie and force them through conflict to discover the Truth.",
    ),
    (
        "M3",
        "03 ✦ Character Design & Opposition",
        ["00:00 Want vs Need", "08:00 Worthy Villain", "15:00 Hero Elevation Entry", "20:00 Character Web"],
        "CHAPTER 3: CHARACTER ARCHITECTURE\nWant drives the physical plot; Need drives emotional healing. Build an antagonist fighting for the same goal from an opposing moral worldview.",
    ),
    (
        "M4",
        "04 ✦ Scenario & Narrative Spine",
        ["00:00 2-Page Scenario", "07:00 Therefore / But Rule", "14:00 Fixing Act 2 Drag"],
        "CHAPTER 4: THE SCENARIO\nWrite the prose spine in present tense. Connect every event with THEREFORE and BUT—never 'and then'.",
    ),
    (
        "M5",
        "05 ✦ 3-Act Structure & 15 Beats",
        ["00:00 Act 1 Setup", "09:00 Plot Point 1", "16:00 Midpoint & All Is Lost", "24:00 Act 3 Climax"],
        "CHAPTER 5: 3-ACT PARADIGM\nAct 1 (25%): Setup & Catalyst. Act 2 (50%): Escalation, Midpoint Shift, All Is Lost. Act 3 (25%): Final Battle & Resolution.",
    ),
    (
        "M6",
        "06 ✦ Scenic Order & Polarity Shift",
        ["00:00 Grouping Sequences", "08:00 (+) to (-) Turns", "15:00 Commercial Pacing"],
        "CHAPTER 6: SCENIC ORDER\nOrganize major dramatic sequences. Every sequence must flip the hero's emotional or tactical charge from (+) to (-) or (-) to (+).",
    ),
    (
        "M7",
        "07 ✦ Single-Line Order & Subtext",
        ["00:00 45-60 Scene Cards", "08:00 Show Don't Tell", "16:00 Sharp Dialogues & Silence"],
        "CHAPTER 7: SINGLE-LINE ORDER & DIALOGUE\nList every scene (45-60 scenes) in one crisp line: Location, Conflict, Outcome. Keep dialogue under 3 lines and use subtext.",
    ),
    (
        "M8",
        "08 ✦ Master Bound Script & Shot Design",
        ["00:00 Industry Page Rules", "08:00 Camera Angles", "14:00 Storyboard Pre-Viz"],
        "CHAPTER 8: MASTER BOUND SCRIPT\n1 page = 1 minute of screen time. Write active present-tense visuals and translate key beats into Wide, Low-Angle, and Close-Up camera shots.",
    ),
]

# 4. HELPERS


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
        d,
        open(DB_FILE, "w", encoding="utf-8"),
        indent=2,
        ensure_ascii=False,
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
    return f'<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Chitragupta AI</title><link rel="icon" href="data:image/svg+xml;base64,{b64}"><link rel="manifest" href="data:application/manifest+json;base64,{mb64}"><meta http-equiv="refresh" content="1;url={LIVE_APP_URL}"></head><body style="background:#0D111A;color:#FFD700;display:flex;align-items:center;justify-content:center;height:100vh;font-family:sans-serif;text-align:center;"><div>{LOGO_SVG}<h2>CHITRAGUPTA AI</h2><a href="{LIVE_APP_URL}" style="background:#F59E0B;color:#000;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:bold;">Launch Studio</a></div></body></html>'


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
    "01 ✦ Katha Beejam & Logline",
    "02 ✦ Core Theme",
    "03 ✦ Character Design",
    "04 ✦ Scenario",
    "05 ✦ 3-Act Structure",
    "06 ✦ Scenic Order",
    "07 ✦ Single-Line Order",
    "08 ✦ Master & Bound Script",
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

# 5. SIGN IN / CREATE ACCOUNT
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
                    st.session_state.logged_in, st.session_state.user = (
                        True,
                        db[ek],
                    )
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password!")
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
                    st.error("
                elif ek in db:
                    st.error("⚠️ Email already registered!")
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
                    st.success("🎉 Account created! Switch to Sign In.")

# 6. MAIN STUDIO WORKSPACE
else:
    u, db = st.session_state.user, load_db()
    is_acad = u.get("is_academy", False)
    is_pro = u.get("is_pro", False) or is_acad
    with st.sidebar:
        st.info(
            f"✍️ {u['name']}\n\n{'🎓 ACADEMY + PRO' if is_acad else ('🔥 PRO STUDIO' if is_pro else '🌱 FREE PLAN')}"
        )
        nav = st.radio(
            "Nav",
            [
                "✒️ 8-Page Script & Storyboard Studio",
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

    # VIEW 1: 8 SEPARATE PAGES + AUTO STORYBOARD & CAMERA ANGLES
    if nav == "✒️ 8-Page Script & Storyboard Studio":
        st.subheader(f"📜 {st.session_state.title.upper()} — Written by {u['name']}")
        c1, c2 = st.columns(2)
        genre = c1.selectbox(
            "🎭 Genre:",
            [
                "Mass Action",
                "Thriller",
                "Love Story",
                "Comedy",
                "Sci-Fi",
                "Horror",
                "Drama",
            ],
        )
        lang = c2.selectbox(
            "🌐 Output Language:",
            [
                "Auto-Detect (Spoken/Typed)",
                "Tanglish (Telugu in English Letters)",
                "Hinglish (Hindi in English Letters)",
                "Telugu (తెలుగు)",
                "English",
                "Hindi (हिन्दी)",
                "Tamil (தமிழ்)",
                "Kannada (ಕನ್ನಡ)",
                "Malayalam (മലയാളം)",
                "Marathi",
                "Bengali",
                "Gujarati",
                "Punjabi",
            ],
        )
        step = st.radio(
            "Select Page:",
            STEPS,
            index=st.session_state.idx,
            horizontal=True,
            label_visibility="collapsed",
        )
        st.session_state.idx = STEPS.index(step)
        tv, tt = st.tabs(
            ["🎙️ Voice Input (Any Language)", "⌨️ Text Input (Any Language)"]
        )
        aud = tv.audio_input("Speak your idea in any language:")
        txt = tt.text_area(
            "Type your notes (or leave blank to build from previous pages):",
            height=95,
        )
        prev_ctx = "\n".join(
            f"[{k}]\n{v}"
            for k, v in list(st.session_state.steps.items())[
                : st.session_state.idx
            ]
            if v.strip()
        )
        if st.button(
            f"🔥 Generate Page: {step}", use_container_width=True, type="primary"
        ):
            free_langs = [
                "Auto-Detect (Spoken/Typed)",
                "Tanglish (Telugu in English Letters)",
                "Telugu (తెలుగు)",
                "English",
            ]
            if not is_pro and lang not in free_langs:
                st.error(
                    "🔒 Upgrade to PRO in Membership Plans to unlock all"
                    " additional languages!"
                )
            else:
                if "Auto-Detect" in lang:
                    l_rule = (
                        "Detect the exact language or script style spoken/typed"
                        " (including Tanglish/Hinglish) and write strictly in"
                        " that SAME style."
                    )
                elif "Tanglish" in lang:
                    l_rule = (
                        "Write natural Telugu sentences and dialogues strictly"
                        " using English alphabet letters (WhatsApp Tanglish"
                        " style)."
                    )
                elif "Hinglish" in lang:
                    l_rule = (
                        "Write natural Hindi sentences and dialogues strictly"
                        " using English alphabet letters (Hinglish style)."
                    )
                else:
                    l_rule = f"Write strictly in {lang}."
                try:
                    if step == "08 ✦ Master & Bound Script":
                        p = (
                            f"Expert screenwriter & film director. Title:"
                            f"{st.session_state.title}, By:{u['name']},"
                            f" Genre:{genre}. {l_rule}\nPrior"
                            f" Pages:\n{prev_ctx}\nReturn valid JSON with two"
                            " keys: 'screenplay' (complete industry-formatted"
                            " Master & Bound Screenplay with Scene Numbers,"
                            " Sluglines, Action, Characters, Dialogues, Camera"
                            " Transitions) and 'storyboard' (list of 6 shot"
                            " objects with keys: shot_number, camera_angle,"
                            " visual_action, lighting_mood, dialogue_audio)."
                        )
                        cfg = types.GenerateContentConfig(
                            response_mime_type="application/json"
                        )
                        inp = (
                            [
                                types.Part.from_bytes(
                                    data=aud.getvalue(), mime_type="audio/wav"
                                ),
                                p,
                            ]
                            if aud
                            else f"{p}\nNotes:{txt}"
                        )
                        if (
                            not aud
                            and not txt.strip()
                            and not prev_ctx.strip()
                        ):
                            st.warning(
                                "⚠️ Record voice, type an idea, or complete"
                                " earlier pages first!"
                            )
                            st.stop()
                        with st.spinner(
                            "🔥 Generating Master Bound Script & Auto"
                            " Storyboard..."
                        ):
                            res = client.models.generate_content(
                                model="gemini-2.5-flash", contents=inp, config=cfg
                            )
                            data = json.loads(res.text)
                            st.session_state.steps[step] = data.get(
                                "screenplay", ""
                            )
                            st.session_state.sb = data.get("storyboard", [])
                    else:
                        p = (
                            f"Master screenplay consultant. Title:"
                            f"{st.session_state.title}, Genre:{genre},"
                            f" Page:{step}. {l_rule}\nPrior"
                            f" Pages:\n{prev_ctx}\nWrite a detailed, structured"
                            " industry document specifically for {step}."
                        )
                        inp = (
                            [
                                types.Part.from_bytes(
                                    data=aud.getvalue(), mime_type="audio/wav"
                                ),
                                p,
                            ]
                            if aud
                            else f"{p}\nInput:{txt}"
                        )
                        if (
                            not aud
                            and not txt.strip()
                            and not prev_ctx.strip()
                        ):
                            st.warning(
                                "⚠️ Provide voice or text input first!"
                            )
                            st.stop()
                        with st.spinner(f"✨ Crafting {step}..."):
                            res = client.models.generate_content(
                                model="gemini-2.5-flash", contents=inp
                            )
                            st.session_state.steps[step] = res.text
                    save_proj(
                        u["email"],
                        st.session_state.title,
                        genre,
                        st.session_state.steps,
                        st.session_state.sb,
                    )
                    st.success(f"✅ {step} generated and saved!")
                except Exception as e:
                    st.error(f"Error: {e}")
        out = st.session_state.steps[step]
        if out:
            st.markdown("---")
            bg = (
                "#FFFFFF" if st.session_state.theme == "Light" else "#1A2234"
            )
            fg = (
                "#111111" if st.session_state.theme == "Light" else "#F1F5F9"
            )
            if step == "08 ✦ Master & Bound Script":
                t_p, t_s, t_e = st.tabs([
                    "📜 Master & Bound Script Page",
                    "🎞️ Auto Storyboard & Camera Angles",
                    "✏️ Edit Script",
                ])
                t_p.markdown(
                    f'<div class="paper" style="background:{bg};color:{fg};font-size:{st.session_state.fsize}px;">{out}</div>',
                    unsafe_allow_html=True,
                )
                with t_s:
                    if not st.session_state.sb:
                        st.info("No storyboard frames generated yet.")
                    else:
                        cols = st.columns(2)
                        for i, s in enumerate(st.session_state.sb):
                            cols[i % 2].markdown(
                                f"""<div class="frame">
                                <b>{s.get("shot_number", f"SHOT {i+1}")} | 🎥 {s.get("camera_angle", "")}</b><br>
                                {s.get("visual_action", "")}<br>
                                💡 {s.get("lighting_mood", "")}<br>
                                🔊 {s.get("dialogue_audio", "")}
                            </div>""",
                                unsafe_allow_html=True,
                            )
                ed = t_e.text_area("Edit Bound Script:", out, height=380)
                if t_e.button("💾 Save Script Edits"):
                    st.session_state.steps[step] = ed
                    st.rerun()
            else:
                t_v, t_e = st.tabs([f"📄 {step} Page", "✏️ Edit Page"])
                t_v.markdown(
                    f'<div class="paper" style="background:{bg};color:{fg};font-size:{st.session_state.fsize}px;">{out}</div>',
                    unsafe_allow_html=True,
                )
                ed = t_e.text_area("Edit Page:", out, height=300)
                if t_e.button("💾 Save Page"):
                    st.session_state.steps[step] = ed
                    st.rerun()
            if (
                st.session_state.idx < len(STEPS) - 1
                and st.button(
                    f"➡️ Next Page: {STEPS[st.session_state.idx + 1]}",
                    type="primary",
                )
            ):
                st.session_state.idx += 1
                st.rerun()
            _, full_txt = save_proj(
                u["email"],
                st.session_state.title,
                genre,
                st.session_state.steps,
                st.session_state.sb,
            )
            c_d1, c_d2 = st.columns(2)
            c_d1.download_button(
                "📥 Download Complete Bound Bible (.txt)",
                full_txt,
                f"{st.session_state.title}_Bound_Script.txt",
                use_container_width=True,
            )
            if c_d2.button("🗑️ Reset All Pages", use_container_width=True):
                st.session_state.steps = {s: "" for s in STEPS}
                st.session_state.sb = []
                st.session_state.idx = 0
                st.rerun()

    # VIEW 2: ₹6,000 MASTERCLASS ACADEMY
    elif nav == "🎓 Masterclass Academy (₹6000)":
        st.header("🎓 Screenwriting Masterclass Academy")
        if not is_acad:
            st.warning(
                "🔒 Unlock all 8 Pin-to-Pin Video Lessons, AI Mentor & Workbook"
                " with ₹6,000 Academy Membership."
            )
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("📚 Pin-to-Pin Curriculum")
                for m in MODULES:
                    st.markdown(f"✦ {m[1]}")
            with c2:
                st.subheader("💳 Instant Activation (₹6,000)")
                st.image(
                    make_qr("6000", f"Acad_{u['phone']}"),
                    caption="Scan & Pay ₹6,000 via UPI",
                    width=240,
                )
                st.info(
                    f"1. Pay via UPI QR.\n2. Send screenshot to WhatsApp"
                    f" {WA_NUM}.\n3. Enter Activation Code below:"
                )
                ac = st.text_input("Activation Code:", type="password")
                if st.button("🎓 Activate Now", type="primary"):
                    if ac == ACAD_CODE:
                        db[u["email"]]["is_academy"] = db[u["email"]][
                            "is_pro"
                        ] = True
                        save_db(db)
                        st.session_state.user["is_academy"] = st.session_state.user[
                            "is_pro"
                        ] = True
                        st.rerun()
                    else:
                        st.error("❌ Invalid Activation Code!")
        else:
            st.success(
                "🎓 Academy Unlocked! Step-by-step Video Lessons, Book Chapters &"
                " AI Mentor ready."
            )
            ebook = "\n\n".join(
                f"{m[1]}\n{'-'*40}\n{m[3]}" for m in MODULES
            )
            st.download_button(
                "📘 Download Complete Masterclass Book (.txt)",
                ebook,
                "Masterclass_Workbook.txt",
                use_container_width=True,
                type="primary",
            )
            sel = st.selectbox(
                "Select Step-by-Step Module:", [m[1] for m in MODULES]
            )
            mod = next(m for m in MODULES if m[1] == sel)
            tv, tb, tm = st.tabs(
                ["🎥 Video-Style Lesson", "📖 Book Chapter", "🤖 AI Mentor"]
            )
            with tv:
                sl = st.select_slider(
                    "Lesson Timeline:",
                    options=list(range(len(mod[2]))),
                    format_func=lambda i: f"Part {i+1}",
                )
                st.info(f"▶ Now Playing: {mod[2][sl]}")
                if st.button(
                    "🎙️ Generate Full Video Lecture Script", type="primary"
                ):
                    with st.spinner("Preparing lecture..."):
                        res = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=(
                                f"Deliver a detailed film-school lecture for"
                                f" {mod[1]} covering {mod[2]} and {mod[3]}."
                                " Never mention any author or book names."
                            ),
                        )
                        st.markdown(
                            f'<div class="card">{res.text}</div>',
                            unsafe_allow_html=True,
                        )
            with tb:
                st.markdown(
                    f'<div class="book">{mod[3]}</div>', unsafe_allow_html=True
                )
                st.download_button(
                    f"📥 Download {mod[0]} Notes",
                    f"{mod[1]}\n\n{mod[3]}",
                    f"{mod[0]}_Notes.txt",
                )
            with tm:
                ex = st.text_area("Paste your practice work for AI Mentor review:")
                if st.button("✅ Evaluate Work") and ex.strip():
                    with st.spinner("Evaluating..."):
                        res = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=(
                                f"Mentor for {mod[1]} ({mod[3]}). Critique and"
                                " improve this student work without naming"
                                f" authors/books:\n{ex}"
                            ),
                        )
                        st.markdown(
                            f'<div class="card">{res.text}</div>',
                            unsafe_allow_html=True,
                        )

    # VIEW 3: SAVED PROJECTS
    elif nav == "🗂️ Saved Projects":
        st.header("🗂️ Saved Project Binder")
        cu = re.sub(r"[^a-zA-Z0-9]", "_", u["email"])
        files = sorted(
            [
                f
                for f in os.listdir(DIR)
                if f.startswith(cu + "__") and f.endswith(".txt")
            ],
            reverse=True,
        )
        if not files:
            st.info("No saved projects yet.")
        else:
            sf = st.selectbox("Select Project:", files)
            fp = os.path.join(DIR, sf)
            c1, c2 = st.columns(2)
            if c1.button(
                "📂 Load All 8 Pages into Studio",
                use_container_width=True,
                type="primary",
            ):
                jp = fp.replace(".txt", ".json")
                if os.path.exists(jp):
                    jd = json.load(open(jp, "r", encoding="utf-8"))
                    st.session_state.steps, st.session_state.sb = (
                        jd.get("steps", st.session_state.steps),
                        jd.get("storyboard", []),
                    )
                    st.success(
                        "✅ Loaded! Switch to '✒️ 8-Page Script & Storyboard"
                        " Studio'."
                    )
            if c2.button("🗑️ Delete", use_container_width=True):
                os.remove(fp)
                if os.path.exists(fp.replace(".txt", ".json")):
                    os.remove(fp.replace(".txt", ".json"))
                st.rerun()
            st.markdown(
                f'<div class="paper">{open(fp, "r", encoding="utf-8").read()}</div>',
                unsafe_allow_html=True,
            )

    # VIEW 4: MEMBERSHIP PLANS
    elif nav == "💎 Membership Plans":
        st.header("💎 Studio Membership Plans")
        c1, c2 = st.columns(2)
        with c1:
            pl = st.radio(
                "Choose Plan:",
                [
                    "Monthly Pro — ₹200",
                    "Yearly Pro — ₹1000",
                    "Masterclass Academy + Pro — ₹6000",
                ],
            )
            amt = (
                "200"
                if "200" in pl
                else ("1000" if "1000" in pl else "6000")
            )
            st.image(
                make_qr(amt, f"Plan_{amt}_{u['phone']}"),
                caption=f"Scan & Pay ₹{amt} (or approved discounted amount)",
                width=240,
            )
        with c2:
            st.info(
                f"1. Pay via UPI QR.\n2. Send screenshot to WhatsApp"
                f" {WA_NUM}.\n3. Enter Activation Code below for instant access:"
            )
            cd = st.text_input("Activation Code:", type="password")
            if st.button("✅ Activate On-Time", type="primary"):
                if cd == ACAD_CODE:
                    db[u["email"]]["is_academy"] = db[u["email"]][
                        "is_pro"
                    ] = True
                    save_db(db)
                    st.session_state.user["is_academy"] = st.session_state.user[
                        "is_pro"
                    ] = True
                    st.rerun()
                elif cd == PRO_CODE:
                    db[u["email"]]["is_pro"] = True
                    save_db(db)
                    st.session_state.user["is_pro"] = True
                    st.rerun()
                else:
                    st.error("❌ Invalid Activation Code!")

    # VIEW 5: SETTINGS & ACCOUNT
    elif nav == "⚙️ Settings & Account":
        st.header("⚙️ Settings & Account")
        t1, t2, t3 = st.tabs(["👤 Profile", "🎨 Paper Settings", "🔒 Password"])
        with t1:
            nn, np = st.text_input("Writer Name:", u["name"]), st.text_input(
                "Phone:", u["phone"], max_chars=10
            )
            if (
                st.button("💾 Save Profile")
                and nn.strip()
                and re.match(r"^[6-9]\d{9}$", np.strip())
            ):
                db[u["email"]]["name"], db[u["email"]]["phone"] = (
                    nn.strip(),
                    np.strip(),
                )
                save_db(db)
                st.session_state.user["name"], st.session_state.user[
                    "phone"
                ] = nn.strip(), np.strip()
                st.success("✅ Profile updated!")
        with t2:
            st.session_state.theme = st.selectbox(
                "Paper Theme:",
                ["Light", "Dark"],
                index=0 if st.session_state.theme == "Light" else 1,
            )
            st.session_state.fsize = st.slider(
                "Font Size:", 12, 20, st.session_state.fsize
            )
        with t3:
            op, nwp = st.text_input("Old Password:", type="password"), st.text_input(
                "New Password:", type="password"
            )
            if st.button("🔑 Change Password"):
                if db[u["email"]]["password"] in (hpw(op), op) and len(nwp) >= 4:
                    db[u["email"]]["password"] = hpw(nwp)
                    save_db(db)
                    st.success("✅ Password changed!")
                else:
                    st.error(
                        "❌ Check old password or new password length (min 4)."
                    )
```
