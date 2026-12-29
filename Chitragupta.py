import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import json, os, re
from datetime import datetime

API_KEY = "AIzaSy..."
YOUR_UPI_ID = "9876543210@ybl"
YOUR_WHATSAPP_NUMBER = "+91 9876543210"
SECRET_ACCESS_CODE = "PRO2026"

client = genai.Client(api_key=API_KEY)
USER_DB_FILE = "users_db.json"
SCRIPTS_FOLDER = "saved_scripts"
os.makedirs(SCRIPTS_FOLDER, exist_ok=True)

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

st.set_page_config(page_title="Chitragupta AI", page_icon="🎬", layout="centered")
for k, v in [("logged_in", False), ("current_user", {}), ("script", ""), ("fname", "script.txt")]:
    if k not in st.session_state:
        st.session_state[k] = v

if not st.session_state.logged_in:
    st.title("🎬 చిత్రగుప్త (Chitragupta) AI స్టూడియో")
    t1, t2 = st.tabs(["🔑 లాగిన్ (Login)", "📝 కొత్త అకౌంట్ (Create Account)"])
    db = load_users()
    with t1:
        le = st.text_input("ఈమెయిల్ (Email):", key="le")
        lp = st.text_input("పాస్‌వర్డ్ (Password):", type="password", key="lp")
        if st.button("లాగిన్ 🚀", use_container_width=True):
            ek = le.strip().lower()
            if ek in db and db[ek]["password"] == lp:
                st.session_state.logged_in = True
                st.session_state.current_user = db[ek]
                st.rerun()
            else:
                st.error("❌ ఈమెయిల్ లేదా పాస్‌వర్డ్ తప్పు!")
    with t2:
        rn = st.text_input("పూర్తి పేరు:")
        re_mail = st.text_input("ఈమెయిల్:")
        rph = st.text_input("10 అంకెల ఫోన్ నంబర్:", max_chars=10)
        rp = st.text_input("పాస్‌వర్డ్:", type="password")
        if st.button("అకౌంట్ క్రియేట్ చేయండి ✅", use_container_width=True):
            ek = re_mail.strip().lower()
            if not rn.strip() or "@" not in ek or not re.match(r"^[6-9]\d{9}$", rph.strip()) or not rp:
                st.error("❌ అన్ని వివరాలు సరిగ్గా నింపండి!")
            elif ek in db:
                st.error("⚠️ ఈ ఈమెయిల్‌తో ఇప్పటికే అకౌంట్ ఉంది!")
            else:
                db[ek] = {"name": rn.strip(), "email": ek, "phone": rph.strip(), "password": rp, "is_pro": False}
                save_users(db)
                st.success("🎉 అకౌంట్ క్రియేట్ అయింది! ఇప్పుడు 'Login' లో లాగిన్ అవ్వండి.")
else:
    user = st.session_state.current_user
    db = load_users()
    with st.sidebar:
        st.markdown(f"### 👋 {user['name']}")
        st.caption(f"📧 {user['email']} | 📱 {user['phone']}")
        if st.button("🚪 లాగౌట్", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.script = ""
            st.rerun()
        st.markdown("---")
        st.header("👑 మెంబర్‌షిప్ ప్లాన్స్")
        plan = st.radio("ప్లాన్ ఎంచుకోండి:", ["Monthly - ₹200", "Yearly - ₹1000"])
        amt = "200" if "200" in plan else "1000"
        st.image(generate_qr(YOUR_UPI_ID, amt, f"Plan_{amt}_{user['phone']}"), caption=f"Scan & Pay Exactly ₹{amt}")
        st.caption(f"పేమెంట్ స్క్రీన్‌షాట్ WhatsApp ({YOUR_WHATSAPP_NUMBER}) కి పంపి కోడ్ పొందండి.")
        code = st.text_input("యాక్సెస్ కోడ్:", type="password")
        if code == SECRET_ACCESS_CODE:
            db[user["email"]]["is_pro"] = True
            save_users(db)
            st.session_state.current_user["is_pro"] = True
        is_pro = st.session_state.current_user.get("is_pro", False)

    st.title("🎬 చిత్రగుప్త (Chitragupta) AI మూవీ స్క్రిప్ట్ యాప్")
    st.success("👑 ప్రీమియం అకౌంట్ యాక్టివ్!") if is_pro else st.warning("🆓 ఉచిత ప్లాన్ (తెలుగు & ఇంగ్లీష్ మాత్రమే ఫ్రీ).")

    langs = ["Auto-Detect (మాట్లాడిన భాషలోనే)", "English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Marathi", "Bengali", "Gujarati", "Punjabi", "Odia", "Urdu", "Assamese", "Sanskrit", "Konkani", "Maithili", "Manipuri", "Nepali", "Bodo", "Dogri", "Kashmiri", "Santali", "Sindhi", "Tanglish", "Hinglish"]
    c1, c2 = st.columns(2)
    genre = c1.selectbox("జానర్ (Genre):", ["Mass Action", "Comedy", "Thriller", "Love Story", "Sci-Fi", "Horror", "Drama"])
    out_lang = c2.selectbox("భాష (Language):", langs)

    t_voice, t_text = st.tabs(["🎙️ వాయిస్ (Voice)", "⌨️ టైపింగ్ (Text)"])
    audio_val = t_voice.audio_input("మైక్ నొక్కి మాట్లాడండి")
    txt_val = t_text.text_area("కథ ఐడియా టైప్ చేయండి:", height=120)

    if st.button("🚀 స్క్రిప్ట్ తయారు చేయండి", use_container_width=True):
        if not is_pro and out_lang not in ["Auto-Detect (మాట్లాడిన భాషలోనే)", "English", "Telugu"]:
            st.error("🔒 మిగిలిన భాషలు ప్రీమియం మెంబర్లకు మాత్రమే!")
        else:
            l_rule = "Detect the spoken/typed language and write in that SAME language." if "Auto-Detect" in out_lang else f"Translate and write strictly in {out_lang}."
            prompt = f"Expert movie scriptwriter. Genre: {genre}. Rule: {l_rule}. First write '### 🗣️ అనువాదం:' then '### 🎬 సినిమా స్క్రిప్ట్:' with Scene Heading, Action, and Dialogues."
            try:
                if audio_val:
                    with st.spinner("AI వాయిస్ విని స్క్రిప్ట్ రాస్తోంది..."):
                        res = client.models.generate_content(model="gemini-2.5-flash", contents=[types.Part.from_bytes(data=audio_val.read(), mime_type="audio/wav"), prompt])
                elif txt_val.strip():
                    with st.spinner("AI స్క్రిప్ట్ రాస్తోంది..."):
                        res = client.models.generate_content(model="gemini-2.5-flash", contents=f"{prompt}\n\nIdea: {txt_val}")
                else:
                    st.warning("⚠️ దయచేసి మాట్లాడండి లేదా టైప్ చేయండి!")
                    st.stop()
                st.session_state.script = res.text
                st.session_state.fname = save_script(user["name"], genre.replace(" ", "_"), res.text)
                st.success("✅ స్క్రిప్ట్ సిద్ధమైంది!")
            except Exception as e:
                st.error(f"ఎర్రర్: {e}")

    if st.session_state.script:
        st.markdown("---")
        st.write(st.session_state.script)
        st.download_button("📥 Files లోకి డౌన్‌లోడ్ చేయండి (.txt)", st.session_state.script, st.session_state.fname, use_container_width=True)
