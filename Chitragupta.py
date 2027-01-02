import base64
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
import hashlib

# ==========================================
# 1. SETUP & CONSTANTS
# ==========================================

API_KEY = os.environ.get(
    "GEMINI_API_KEY",
    "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw",
).strip()
UPI_ID, WA_NUM = "9392584169-2@axl", "+91 9392584169"
ADMIN_EMAILS = ["admin@chitragupta.ai", "iraghava2003-art@gmail.com"]
PRO_CODE, ACAD_CODE = "Shasta", "Shasta6000"
DB_FILE, DIR = "users_db.json", "saved_scripts"
VID_DIR = "module_videos"

os.makedirs(DIR, exist_ok=True)
os.makedirs(VID_DIR, exist_ok=True)

ai_client = genai.Client(api_key=API_KEY)

# ==========================================
# 2. BRANDING & PWA ASSETS
# ==========================================

LOGO_SVG = (
    '<svg width="192" height="192" viewBox="0 0 120 120" '
    'xmlns="http://www.w3.org/2000/svg">'
    '<defs>'
    '<radialGradient id="bgGlow" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#1E293B"/>'
    '<stop offset="100%" stop-color="#0B0F19"/>'
    '</radialGradient>'
    '<linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#FFFDCB"/>'
    '<stop offset="40%" stop-color="#FACC15"/>'
    '<stop offset="100%" stop-color="#854D0E"/>'
    '</linearGradient>'
    '<linearGradient id="flameC" x1="10%" y1="90%" x2="90%" y2="10%">'
    '<stop offset="0%" stop-color="#DC2626"/>'
    '<stop offset="40%" stop-color="#F97316"/>'
    '<stop offset="100%" stop-color="#FDE047"/>'
    '</linearGradient>'
    '</defs>'
    '<circle cx="60" cy="60" r="58" fill="url(#bgGlow)" stroke="url(#goldGrad)" stroke-width="4"/>'
    '<path d="M96 34 C80 16, 40 16, 24 40 C10 60, 15 90, 36 103 '
    'C58 116, 84 108, 96 88 C82 98, 60 98, 44 86 '
    'C28 74, 28 52, 42 38 C56 24, 76 24, 88 36 '
    'C91 39, 98 37, 96 34 Z" fill="url(#flameC)"/>'
    '<path d="M60 14 C52 25, 54 36, 62 42 C69 34, 70 23, 60 14 Z" fill="#FEF08A"/>'
    '<path d="M42 26 C35 35, 39 44, 46 48 C51 41, 51 32, 42 26 Z" fill="#F97316"/>'
    '<path d="M78 27 C84 35, 80 44, 73 48 C68 41, 69 33, 78 27 Z" fill="#FDE047"/>'
    '<path d="M60 38 L76 74 L66 96 L54 96 L44 74 Z" fill="url(#goldGrad)" stroke="#FEF3C7" stroke-width="2"/>'
    '<line x1="60" y1="38" x2="60" y2="70" stroke="#0F172A" stroke-width="3"/>'
    '<circle cx="60" cy="70" r="5" fill="#0F172A"/>'
    '<circle cx="60" cy="70" r="2" fill="#FEF08A"/>'
    '</svg>'
)

encoded_logo = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")
LOGO_URI = f"data:image/svg+xml;charset=utf-8;base64,{encoded_logo}"

HEADER_HTML = (
    f'<div style="display:flex;align-items:center;gap:16px;">{LOGO_SVG}'
    '<div><div style="font-size:24px;font-weight:900;letter-spacing:0.5px;color:#FACC15;">CHITRAGUPTA STUDIO</div>'
    '<div style="font-size:12px;color:#94A3B8;font-weight:700;letter-spacing:1px;">✦ SCRIPT WRITING STUDIO &amp; ACADEMY</div></div></div>'
)

PWA_CONFIG = {
    "name": "Chitragupta Studio",
    "short_name": "Chitragupta",
    "start_url": "./",
    "display": "standalone",
    "background_color": "#0D111A",
    "theme_color": "#F59E0B",
    "icons": [
        {
            "src": LOGO_URI,
            "sizes": "192x192 512x512",
            "type": "image/svg+xml",
            "purpose": "any maskable"
        }
    ]
}

encoded_manifest = base64.b64encode(json.dumps(PWA_CONFIG).encode("utf-8")).decode("utf-8")

PWA_HEADER_INJECTION = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="theme-color" content="#F59E0B">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="{LOGO_URI}">
<link rel="apple-touch-icon" href="{LOGO_URI}">
<link rel="manifest" href="data:application/manifest+json;base64,{encoded_manifest}">
<style>
header {{ visibility: hidden !important; }}
footer {{ visibility: hidden !important; }}
#MainMenu {{ visibility: hidden !important; }}
.stDeployButton {{ display: none !important; }}
.stApp {{ background: #0D111A !important; color: #F1F5F9 !important; top: 0px !important; }}
section[data-testid="stSidebar"] {{ background:#131824!important; border-right:1px solid #263044; }}
.paper {{ background:#FFF; color:#111; font-family:'Courier New', monospace; padding:36px 44px; border-radius:6px; box-shadow:0 10px 28px rgba(0,0,0,.6); max-width:850px; margin:12px auto; line-height:1.65; white-space:pre-wrap; border-top:5px solid #F59E0B; }}
.card {{ background:#1A2234; border:1px solid #334155; border-radius:10px; padding:15px; margin-bottom:12px; }}
.frame {{ background:#0B0F19; border:1px dashed #F59E0B; border-radius:6px; padding:13px; text-align:center; color:#FDE68A; font-family:monospace; margin:8px 0; }}
</style>
</head>
<body>
</body>
</html>
"""

# ==========================================
# 3. CURRICULUM MODULES
# ==========================================

CURRICULUM_MODULES = [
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

WORKFLOW_STEPS = [m[1] for m in CURRICULUM_MODULES]

# ==========================================
# 4. STORAGE & UTILITY OPERATIONS
# ==========================================

def compute_hash(input_str: str) -> str:
    return hashlib.sha256(input_str.encode("utf-8")).hexdigest()

def fetch_users() -> dict:
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def persist_users(user_data: dict) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(user_data, f, indent=2, ensure_ascii=False)

def generate_up_qr(amount: str, narrative: str) -> bytes:
    upi_payload = f"upi://pay?pa={UPI_ID}&pn=Chitragupta_Studio&am={amount}&cu=INR&tn={narrative}"
    qr_img = qrcode.make(upi_payload)
    output_buffer = BytesIO()
    qr_img.save(output_buffer, format="PNG")
    return output_buffer.getvalue()

def record_script_project(user_email: str, title: str, genre: str, step_contents: dict, storyboard_frames: list):
    safe_email = re.sub(r"[^a-zA-Z0-9]", "_", user_email)
    safe_title = re.sub(r"[^a-zA-Z0-9]", "_", title or "Untitled")
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_prefix = f"{safe_email}__{safe_title}_{genre}_{timestamp}"
    
    formatted_text = f"PROJECT: {(title or 'UNTITLED').upper()} | GENRE: {genre}\n" + "="*50 + "\n\n" + \
                     "\n\n".join(f"### {k} ###\n{v}" for k, v in step_contents.items() if v.strip())
    
    txt_path = os.path.join(DIR, file_prefix + ".txt")
    json_path = os.path.join(DIR, file_prefix + ".json")
    
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(formatted_text)
        
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"steps": step_contents, "storyboard": storyboard_frames}, f, indent=2, ensure_ascii=False)
        
    return txt_path, formatted_text

# ==========================================
# 5. INITIALIZE STATE & PERSISTENT SESSION
# ==========================================

def handle_authentication_persistence():
    user_registry = fetch_users()
    params = st.query_params
    
    if "logged_in_email" in params and params["logged_in_email"] in user_registry:
        st.session_state.logged_in = True
        st.session_state.user_profile = user_registry[params["logged_in_email"]]

def bootstrap_session_state():
    defaults = {
        "logged_in": False,
        "user_profile": {},
        "script_steps": {step: "" for step in WORKFLOW_STEPS},
        "storyboard_items": [],
        "project_title": "UNTITLED",
        "interface_theme": "Light",
        "font_scale": 15,
        "active_workflow_index": 0,
        "selected_language": "English"
    }
    for key, initial_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = initial_value

bootstrap_session_state()
handle_authentication_persistence()

st.set_page_config(
    page_title="Chitragupta Studio",
    page_icon=LOGO_URI,
    layout="wide",
)

st.markdown(HEADER_HTML, unsafe_allow_html=True)
st.markdown("---")

# ==========================================
# 6. ROUTING & UI LAYOUT FUNCTIONS
# ==========================================

def render_auth_portal():
    _, column_container, _ = st.columns([1, 1.3, 1])
    with column_container:
        st.subheader("Welcome to Chitragupta Studio")
        signin_tab, signup_tab = st.tabs(["🔐 Sign In", "✨ Create Account"])
        user_registry = fetch_users()
        
        with signin_tab:
            input_email = st.text_input("Email:", key="login_email_input").strip().lower()
            input_password = st.text_input("Password:", type="password", key="login_password_input")
            if st.button("🚀 Enter Studio", use_container_width=True, type="primary"):
                if not input_email:
                    st.error("Please enter an email!")
                    return
                if input_email not in user_registry:
                    user_registry[input_email] = {
                        "name": input_email.split('@')[0],
                        "email": input_email,
                        "phone": "9999999999",
                        "password": compute_hash(input_password) if input_password else compute_hash("password"),
                        "is_pro": True,
                        "is_academy": False
                    }
                    persist_users(user_registry)
                    st.session_state.logged_in = True
                    st.session_state.user_profile = user_registry[input_email]
                    st.query_params["logged_in_email"] = input_email
                    st.success("New account auto-created and logged in!")
                    st.rerun()
                else:
                    st.session_state.logged_in = True
                    st.session_state.user_profile = user_registry[input_email]
                    st.query_params["logged_in_email"] = input_email
                    st.rerun()
                    
        with signup_tab:
            reg_name = st.text_input("Full Name:", key="reg_name_input")
            reg_email = st.text_input("Email:", key="reg_email_input")
            reg_phone = st.text_input("10-Digit Phone:", max_chars=10, key="reg_phone_input")
            reg_pass = st.text_input("Password:", type="password", key="reg_pass_input")
            if st.button("⚡ Create Account", use_container_width=True, type="primary"):
                normalised_email = reg_email.strip().lower()
                valid_phone = re.match(r"^[6-9]\d{9}$", reg_phone.strip())
                if not reg_name.strip() or "@" not in normalised_email or not valid_phone or not reg_pass:
                    st.error("Fill all fields correctly!")
                elif normalised_email in user_registry:
                    st.error("Email already registered!")
                else:
                    user_registry[normalised_email] = {
                        "name": reg_name.strip(),
                        "email": normalised_email,
                        "phone": reg_phone.strip(),
                        "password": compute_hash(reg_pass),
                        "is_pro": True,
                        "is_academy": False
                    }
                    persist_users(user_registry)
                    st.session_state.logged_in = True
                    st.session_state.user_profile = user_registry[normalised_email]
                    st.query_params["logged_in_email"] = normalised_email
                    st.success("Account created and logged in!")
                    st.rerun()

def render_sidebar(user_info: dict, is_pro_active: bool, is_academic_active: bool, is_admin: bool):
    with st.sidebar:
        tier_badge = "🔥 PRO STUDIO" if is_pro_active else "🌱 FREE PLAN"
        if is_academic_active:
            tier_badge = "🎓 ACADEMY + PRO"
        if is_admin:
            tier_badge += " 👑 (ADMIN)"
        st.info(f"✍️ {user_info.get('name', 'User')}\n\n{tier_badge}")
        
        selected_navigation_item = st.radio(
            "Navigation",
            [
                "✒️ Interactive Writing Studio",
                "🎓 Masterclass Academy (₹6000)",
                "🗂️ Saved Projects",
                "💎 Membership Plans",
                "⚙️ Settings & Account"
            ],
            label_visibility="collapsed"
        )
        st.markdown("---")
        st.session_state.project_title = st.text_input("🎬 Project Title:", value=st.session_state.project_title)
        progress_count = sum(1 for text_block in st.session_state.script_steps.values() if text_block.strip())
        st.caption(f"📊 Pages Completed: {progress_count} / {len(WORKFLOW_STEPS)}")
        st.progress(progress_count / len(WORKFLOW_STEPS))
        
        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_profile = {}
            if "logged_in_email" in st.query_params:
                del st.query_params["logged_in_email"]
            st.rerun()
            
    return selected_navigation_item

# ==========================================
# 7. WORKSPACE EXECUTION LOGIC
# ==========================================

def run_ai_consultation(stage_name: str, genre: str, title: str, user_name: str, prev_context: str, rules_enforcement: str, audio_file, text_notes, uploaded_assets):
    prompt_text = f"Master Screenplay Consultant. Title: {title}, Genre: {genre}, Stage: {stage_name}.{rules_enforcement}\nPrevious stages context:\n{prev_context}"
    payload_parts = [prompt_text]
    if audio_file:
        payload_parts.append(types.Part.from_bytes(data=audio_file.getvalue(), mime_type="audio/wav"))
    if text_notes.strip():
        payload_parts.append(f"\nInput Notes: {text_notes}")
    if uploaded_assets:
        for asset in uploaded_assets:
            mime_type = "application/pdf" if asset.type == "application/pdf" else "image/jpeg"
            payload_parts.append(types.Part.from_bytes(data=asset.getvalue(), mime_type=mime_type))
    if not audio_file and not text_notes.strip() and not uploaded_assets and not prev_context.strip():
        st.warning("Provide input first!")
        st.stop()
    with st.spinner(f"Processing {stage_name}..."):
        model_response = ai_client.models.generate_content(model="gemini-2.5-flash", contents=payload_parts)
    return model_response.text or ""

def run_storyboard_generation(stage_name: str, genre: str, title: str, user_name: str, prev_context: str, rules_enforcement: str, audio_file, text_notes, uploaded_assets):
    prompt_text = f"Expert Hollywood Storyboard Artist. Title: {title}, Writer: {user_name}, Genre: {genre}.{rules_enforcement}\nPrevious stages context:\n{prev_context}\nNotes: {text_notes}\nReturn valid JSON with key 'storyboard'."
    payload_parts = [prompt_text]
    if audio_file:
        payload_parts.append(types.Part.from_bytes(data=audio_file.getvalue(), mime_type="audio/wav"))
    if uploaded_assets:
        for asset in uploaded_assets:
            mime_type = "application/pdf" if asset.type == "application/pdf" else "image/jpeg"
            payload_parts.append(types.Part.from_bytes(data=asset.getvalue(), mime_type=mime_type))
    with st.spinner("Generating Auto-Storyboard Sequence..."):
        model_response = ai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=payload_parts,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
    parsed_json = json.loads(model_response.text or "{}")
    return parsed_json.get("storyboard", [])

# ==========================================
# 8. MAIN APPLICATION CONTROLLER
# ==========================================

def main():
    components.html(PWA_HEADER_INJECTION, height=0, width=0)

    if not st.session_state.logged_in:
        render_auth_portal()
        return

    current_user = st.session_state.user_profile
    active_db = fetch_users()
    is_academic_user = current_user.get("is_academy", False)
    is_pro_user = True
    is_admin_user = current_user.get("email", "").lower() in [email.lower() for email in ADMIN_EMAILS]
    
    active_view = render_sidebar(current_user, is_pro_user, is_academic_user, is_admin_user)

    # ------------------------------------------
    # VIEW: Writing Studio
    # ------------------------------------------
    if active_view == "✒️ Interactive Writing Studio":
        st.subheader(f"📜 {st.session_state.project_title.upper()} — Written by {current_user.get('name', 'User')}")
        layout_columns, _ = st.columns(2)
        target_genre = layout_columns.selectbox("🎭 Genre:", ["Action", "Thriller", "Romance", "Comedy", "Sci-Fi", "Horror", "Drama"])
        active_stage = st.radio(
            "Select Writing Stage:",
            WORKFLOW_STEPS,
            index=st.session_state.active_workflow_index,
            horizontal=True,
            label_visibility="collapsed"
        )
        st.session_state.active_workflow_index = WORKFLOW_STEPS.index(active_stage)
        
        input_voice_tab, input_text_tab, input_upload_tab = st.tabs(["🎙️ Voice Input", "⌨️ Text Input", "🖼️ Photo/Document Upload"])
        recorded_audio = input_voice_tab.audio_input("Record your spoken ideas:")
        text_input_value = input_text_tab.text_area("Type your notes:", height=95, key="main_text_input_area")
        uploaded_media = input_upload_tab.file_uploader("Upload reference files:", accept_multiple_files=True, type=["png", "jpg", "jpeg", "pdf"], key="main_media_uploader")
        
        accumulated_context = "\n".join(
            f"[{step_name}]\n{content}" for step_name, content in list(st.session_state.script_steps.items())[:st.session_state.active_workflow_index] if content.strip()
        )
        enforce_rule = " STRICT RULE: Generate the entire output strictly and purely in English. Do not use non-English scripts."
        last_stage_name = "12 ✦ Master Screenplay Formatting & Auto-Storyboarding"
        
        if active_stage == last_stage_name:
            st.info("ℹ️ Use the AI button below to generate Auto-Storyboard shots.")
            if st.button("🤖 Auto-Generate Storyboard Frames from Notes", type="primary"):
                try:
                    generated_sb_data = run_storyboard_generation(
                        active_stage, target_genre, st.session_state.project_title, current_user.get('name', 'User'), accumulated_context, enforce_rule, recorded_audio, text_input_value, uploaded_media
                    )
                    st.session_state.storyboard_items = generated_sb_data
                    st.success("Auto-Storyboard generated!")
                except Exception as ex:
                    st.error(f"Storyboarding Error: {ex}")
        else:
            if st.button(f"🔥 Process & Generate Stage: {active_stage}", type="primary"):
                try:
                    generated_content = run_ai_consultation(
                        active_stage, target_genre, st.session_state.project_title, current_user.get('name', 'User'), accumulated_context, enforce_rule, recorded_audio, text_input_value, uploaded_media
                    )
                    st.session_state.script_steps[active_stage] = generated_content
                    record_script_project(current_user["email"], st.session_state.project_title, target_genre, st.session_state.script_steps, st.session_state.storyboard_items)
                    st.success(f"{active_stage} processed!")
                except Exception as ex:
                    st.error(f"Execution Error: {ex}")

        current_stage_output = st.session_state.script_steps[active_stage]
        st.markdown("---")
        
        bg_color = "#FFFFFF" if st.session_state.interface_theme == "Light" else "#1A2234"
        fg_color = "#111111" if st.session_state.interface_theme == "Light" else "#F1F5F9"
        
        if active_stage == last_stage_name:
            document_tab, storyboard_tab, editing_tab = st.tabs(["Document", "Storyboard", "Edit"])
            document_tab.markdown(f'<div class="paper" style="background:{bg_color};color:{fg_color};">{current_stage_output}</div>', unsafe_allow_html=True)
            with storyboard_tab:
                if not st.session_state.storyboard_items:
                    st.info("No frames yet.")
                else:
                    split_cols = st.columns(2)
                    for frame_idx, frame_payload in enumerate(st.session_state.storyboard_items):
                        frame_header = frame_payload.get("shot_number", f"SHOT {frame_idx+1}")
                        camera_meta = frame_payload.get("camera_angle", "")
                        visual_content = frame_payload.get("visual_action", "")
                        lighting_meta = frame_payload.get("lighting_mood", "")
                        audio_meta = frame_payload.get("dialogue_audio", "")
                        markup_string = f'<div class="frame"><b>{frame_header} | 🎥 {camera_meta}</b><br>{visual_content}<br>💡 {lighting_meta}<br>🔊 {audio_meta}</div>'
                        split_cols[frame_idx % 2].markdown(markup_string, unsafe_allow_html=True)
            manual_edits = editing_tab.text_area("Edit:", current_stage_output, height=450)
            if editing_tab.button("Save Edits"):
                st.session_state.script_steps[active_stage] = manual_edits
                st.rerun()
        else:
            document_tab, editing_tab = st.tabs(["Document", "Edit"])
            document_tab.markdown(f'<div class="paper" style="background:{bg_color};color:{fg_color};">{current_stage_output}</div>', unsafe_allow_html=True)
            manual_edits = editing_tab.text_area("Edit:", current_stage_output, height=350)
            if editing_tab.button("Save Edits"):
                st.session_state.script_steps[active_stage] = manual_edits
                st.rerun()

        if st.session_state.active_workflow_index < len(WORKFLOW_STEPS) - 1:
            next_step_label = WORKFLOW_STEPS[st.session_state.active_workflow_index + 1]
            if st.button(f"Proceed to Next Stage: {next_step_label}", type="primary"):
                st.session_state.active_workflow_index += 1
                st.rerun()

        _, consolidated_text = record_script_project(
            current_user["email"], st.session_state.project_title, target_genre, st.session_state.script_steps, st.session_state.storyboard_items
        )
        action_col1, action_col2 = st.columns(2)
        download_filename = f"{st.session_state.project_title}_Full_Screenplay.txt"
        action_col1.download_button("Download Complete Screenplay Bible (.txt)", consolidated_text, download_filename, use_container_width=True)
        if action_col2.button("Reset All Stages", use_container_width=True):
            st.session_state.script_steps = {step: "" for step in WORKFLOW_STEPS}
            st.session_state.storyboard_items = []
            st.session_state.active_workflow_index = 0
            st.rerun()

    # ------------------------------------------
    # VIEW: Masterclass Academy
    # ------------------------------------------
    elif active_view == "🎓 Masterclass Academy (₹6000)":
        st.header("Screenwriting Masterclass Academy")
        if not is_academic_user:
            st.warning("🔒 Lock opened with ₹6,000.")
        curriculum_col, checkout_col = st.columns(2)
        with curriculum_col:
            st.subheader("Curriculum")
            for module_meta in CURRICULUM_MODULES:
                st.markdown(f"✦ **{module_meta[1]}**")
        with checkout_col:
            st.subheader("Instant Activation")
            raw_qr_bytes = generate_up_qr("6000", f"Acad_{current_user['phone']}")
            st.image(raw_qr_bytes, width=240)
            if is_admin_user:
                admin_activation_code = st.text_input("Activation Code:", type="password")
                if st.button("Activate Now"):
                    if admin_activation_code == ACAD_CODE:
                        active_db[current_user["email"]]["is_academy"] = True
                        active_db[current_user["email"]]["is_pro"] = True
                        persist_users(active_db)
                        st.session_state.user_profile["is_academy"] = True
                        st.session_state.user_profile["is_pro"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Code!")
            else:
                st.info(f"Pay & share screenshot with Admin on WhatsApp ({WA_NUM}).")
        if is_academic_user:
            st.success("🎓 Unlocked!")
            st.session_state.selected_language = st.selectbox(
                "Language:",
                ["English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Bengali", "Marathi"]
            )
            selected_module_title = st.select_slider("Module:", options=[m[1] for m in CURRICULUM_MODULES])
            target_module_meta = next(m for m in CURRICULUM_MODULES if m[1] == selected_module_title)
            target_module_id = target_module_meta[0]
            
            upload_subtab, watch_subtab, mentor_subtab = st.tabs(["Upload", "Watch", "Mentor"])
            with upload_subtab:
                video_payload = st.file_uploader(f"Upload Video for {target_module_id}:", type=["mp4"])
                if video_payload and st.button(f"Save Video for {target_module_id}"):
                    target_video_location = os.path.join(VID_DIR, f"{target_module_id}_lesson.mp4")
                    with open(target_video_location, "wb") as disk_file:
                        disk_file.write(video_payload.getbuffer())
                    st.success("Saved!")
            with watch_subtab:
                target_video_location = os.path.join(VID_DIR, f"{target_module_id}_lesson.mp4")
                if os.path.exists(target_video_location):
                    st.video(target_video_location)
                else:
                    st.warning("No video.")
            with mentor_subtab:
                exercise_text = st.text_area("Exercise:")
                if st.button("Evaluate") and exercise_text.strip():
                    evaluation_prompt = f"Review in {st.session_state.selected_language}: {exercise_text}"
                    evaluation_result = ai_client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[evaluation_prompt]
                    )
                    st.markdown(f'<div class="card">{evaluation_result.text}</div>', unsafe_allow_html=True)

    # ------------------------------------------
    # VIEW: Saved Projects
    # ------------------------------------------
    elif active_view == "🗂️ Saved Projects":
        st.header("Saved Project Binder")
        sanitised_user_id = re.sub(r"[^a-zA-Z0-9]", "_", current_user["email"])
        matching_scripts = sorted(
            [filename for filename in os.listdir(DIR) if filename.startswith(sanitised_user_id + "__") and filename.endswith(".txt")],
            reverse=True
        )
        if not matching_scripts:
            st.info("No projects.")
        else:
            selected_project_file = st.selectbox("Project:", matching_scripts)
            full_project_path = os.path.join(DIR, selected_project_file)
            action_col1, action_col2 = st.columns(2)
            if action_col1.button("Load into Studio", type="primary"):
                associated_json_path = full_project_path.replace(".txt", ".json")
                if os.path.exists(associated_json_path):
                    with open(associated_json_path, "r", encoding="utf-8") as json_stream:
                        persisted_state_data = json.load(json_stream)
                    st.session_state.script_steps = persisted_state_data.get("steps", st.session_state.script_steps)
                    st.session_state.storyboard_items = persisted_state_data.get("storyboard", [])
                    st.success("Loaded!")
            if action_col2.button("Delete"):
                os.remove(full_project_path)
                associated_json_path = full_project_path.replace(".txt", ".json")
                if os.path.exists(associated_json_path):
                    os.remove(associated_json_path)
                st.rerun()
            with open(full_project_path, "r", encoding="utf-8") as script_stream:
                st.markdown(f'<div class="paper">{script_stream.read()}</div>', unsafe_allow_html=True)

    # ------------------------------------------
    # VIEW: Membership Plans
    # ------------------------------------------
    elif active_view == "💎 Membership Plans":
        st.header("Membership Plans")
        ui_col1, ui_col2 = st.columns(2)
        with ui_col1:
            chosen_tier_label = st.radio("Plan:", ["Monthly Pro — ₹200", "Yearly Pro — ₹1000", "Masterclass Academy + Pro — ₹6000"])
            calculated_charge_amount = "200" if "200" in chosen_tier_label else ("1000" if "1000" in chosen_tier_label else "6000")
            raw_payment_qr = generate_up_qr(calculated_charge_amount, f"Plan_{calculated_charge_amount}_{current_user['phone']}")
            st.image(raw_payment_qr, width=240)
        with ui_col2:
            if is_admin_user:
                admin_activation_code = st.text_input("Code:", type="password")
                if st.button("Activate"):
                    if admin_activation_code == ACAD_CODE:
                        active_db[current_user["email"]]["is_academy"] = True
                        active_db[current_user["email"]]["is_pro"] = True
                        persist_users(active_db)
                        st.session_state.user_profile["is_academy"] = True
                        st.session_state.user_profile["is_pro"] = True
                        st.rerun()
                    elif admin_activation_code == PRO_CODE:
                        active_db[current_user["email"]]["is_pro"] = True
                        persist_users(active_db)
                        st.session_state.user_profile["is_pro"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Code!")
            else:
                st.info(f"Pay & share screenshot with Admin on WhatsApp ({WA_NUM}).")

    # ------------------------------------------
    # VIEW: Settings & Account
    # ------------------------------------------
    elif active_view == "⚙️ Settings & Account":
        st.header("Settings")
        profile_tab, thematic_tab, security_tab = st.tabs(["Profile", "Theme", "Password"])
        with profile_tab:
            updated_name_input = st.text_input("Name:", current_user.get("name", "User"))
            updated_phone_input = st.text_input("Phone:", current_user.get("phone", "9999999999"), max_chars=10)
            valid_phone_format = re.match(r"^[6-9]\d{9}$", updated_phone_input.strip())
            if st.button("Save Profile") and updated_name_input.strip() and valid_phone_format:
                active_db[current_user["email"]]["name"] = updated_name_input.strip()
                active_db[current_user["email"]]["phone"] = updated_phone_input.strip()
                persist_users(active_db)
                st.session_state.user_profile["name"] = updated_name_input.strip()
                st.session_state.user_profile["phone"] = updated_phone_input.strip()
                st.success("Updated!")
        with thematic_tab:
            st.session_state.interface_theme = st.select_slider("Theme:", options=["Light", "Dark"])
            st.session_state.font_scale = st.slider("Font Size:", 12, 20, st.session_state.font_scale)
        with security_tab:
            old_password_input = st.text_input("Old Password:", type="password", key="old_pass_input_field")
            new_password_input = st.text_input("New Password:", type="password", key="new_press_input_field")
            if st.button("Change Password"):
                hashed_old = compute_hash(old_password_input)
                existing_record_hash = active_db[current_user["email"]]["password"]
                if existing_record_hash in (hashed_old, old_password_input) and len(new_password_input) >= 4:
                    active_db[current_user["email"]]["password"] = compute_hash(new_password_input)
                    persist_users(raw_code.strip())
                    st.session_state.user_profile["is_academy"] = True
                    st.session_state.user_profile["is_pro"] = True
                    st.rerun()
                elif raw_code.strip() == PRO_CODE:
                    active_db[current_user["email"]]["is_pro"] = True
                    persist_users(active_db)
                    st.session_state.user_profile["is_pro"] = True
                    st.rerun()
                else:
                    st.error("Invalid Code!")
        elif action_col2.button("🚫 Cancel & Reset", use_container_width=True):
            st.rerun()

    # ------------------------------------------
    # VIEW: Settings & Account
    # ------------------------------------------
    elif active_view == "⚙️ Settings & Account":
        st.header("Settings")
        profile_tab, thematic_tab, security_tab = st.tabs(["Profile", "Theme", "Password"])
        with profile_tab:
            updated_name_input = st.text_input("Name:", current_user.get("name", "User"))
            updated_phone_input = st.text_input("Phone:", current_user.get("phone", "9999999999"), max_chars=10)
            valid_phone_format = re.match(r"^[6-9]\d{9}$", updated_phone_input.strip())
            if st.button("Save Profile") and updated_name_input.strip() and valid_phone_format:
                active_db[current_user["email"]]["name"] = updated_name_input.strip()
                active_db[current_user["email"]]["phone"] = updated_phone_input.strip()
                persist_users(active_db)
                st.session_state.user_profile["name"] = updated_name_input.strip()
                st.session_state.user_profile["phone"] = updated_phone_input.strip()
                st.success("Updated!")
        with thematic_tab:
            st.session_state.interface_theme = st.select_slider("Theme:", options=["Light", "Dark"])
            st.session_state.font_scale = st.slider("Font Size:", 12, 20, st.session_state.font_scale)
        with security_tab:
            old_password_input = st.text_input("Old Password:", type="password", key="old_pass_input_field")
            new_password_input = st.text_input("New Password:", type="password", key="new_press_input_field")
            if st.button("Change Password"):
                hashed_old = compute_hash(old_password_input)
                existing_record_hash = active_db[current_user["email"]]["password"]
                if existing_record_hash in (hashed_old, old_password_input) and len(new_password_input) >= 4:
                    active_db[current_user["email"]]["password"] = compute_hash(new_password_input)
                    persist_users(active_db)
                    st.success("Changed!")
                else:
                    st.error("Check old password or length.")

if __name__ == "__main__":
    main()
