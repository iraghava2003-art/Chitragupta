import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import json
import os
import re
from datetime import datetime

# =========================================================

API_KEY = "AQ.Ab8RN6KikgLxJ7_BTKNKt6oUGmAEgDGB2nsoLazkkLZDX8xxjw"  # <-- 1. మీ Google Gemini API Key ఇక్కడ పేస్ట్ చేయండి
YOUR_UPI_ID = "9392584169-2@axl"  # <-- 2. మీ PhonePe UPI ID ఇవ్వండి (ఉదా: మీనంబర్@ybl)
YOUR_WHATSAPP_NUMBER = "+91 9392584169"  # <-- 3. కస్టమర్లు రసీదు పంపడానికి మీ WhatsApp నంబర్
SECRET_ACCESS_CODE = "Shasta"  # <-- 4. డబ్బులు కట్టిన వారికి మీరు ఇచ్చే పాస్‌వర్డ్

client = genai.Client(api_key=API_KEY)
USER_DB_FILE = "users_db.json"
SCRIPTS_FOLDER = "saved_scripts"


if not os.path.exists(SCRIPTS_FOLDER):
    os.makedirs(SCRIPTS_FOLDER)

# =========================================================

def load_users():
    if os.path.exists(USER_DB_FILE):
        with open(USER_DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USER_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

def generate_fixed_upi_qr(upi_id, amount, note):
    upi_url = f"upi://pay?pa={upi_id}&pn=AI_Movie_Script_Pro&am={amount}&cu=INR&tn={note}"
    qr = qrcode.make(upi_url)
    buf = BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()

def auto_save_script_to_folder(user_name, genre, script_text):
    clean_name = re.sub(r'[^a-zA-Z0-9]', '_', user_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{clean_name}_{genre}_{timestamp}.txt"
    filepath = os.path.join(SCRIPTS_FOLDER, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(script_text)
    return filename, filepath

# =========================================================

st.set_page_config(page_title="AI Movie Script Pro", page_icon="🎬", layout="centered")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = {}
if "generated_script" not in st.session_state:
    st.session_state.generated_script = ""
if "generated_filename" not in st.session_state:
    st.session_state.generated_filename = "movie_script.txt"

# =========================================================
# 3. లాగిన్ & కొత్త అకౌంట్ క్రియేషన్ పేజీ (Login / Sign Up)
# =========================================================
if not st.session_state.logged_in:
    st.title("🎬 AI మూవీ స్క్రిప్ట్ స్టూడియో")
    st.markdown("వెల్కమ్! యాప్ వాడుకోవడానికి దయచేసి లాగిన్ అవ్వండి లేదా కొత్త అకౌంట్ క్రియేట్ చేసుకోండి.")
    
    auth_tab1, auth_tab2 = st.tabs(["🔑 లాగిన్ (Login)", "📝 కొత్త అకౌంట్ (Create Account)"])
    users_db = load_users()
    
    with auth_tab1:
        login_email = st.text_input("మీ ఈమెయిల్ (Email):", key="login_email")
        login_password = st.text_input("పాస్‌వర్డ్ (Password):", type="password", key="login_pass")
        
        if st.button("లాగిన్ అవ్వండి 🚀", use_container_width=True):
            email_key = login_email.strip().lower()
            if email_key in users_db and users_db[email_key]["password"] == login_password:
                st.session_state.logged_in = True
                st.session_state.current_user = users_db[email_key]
                st.rerun()
            else:
                st.error("❌ ఈమెయిల్ లేదా పాస్‌వర్డ్ తప్పుగా ఉంది! కొత్తవారైతే పక్కన 'Create Account' లో రిజిస్టర్ అవ్వండి.")

    with auth_tab2:
        reg_name = st.text_input("మీ పూర్తి పేరు (Full Name):")
        reg_email = st.text_input("మీ ఈమెయిల్ (Email Address):")
        reg_phone = st.text_input("మీ ఫోన్ నంబర్ (10 అంకెల Mobile Number):", max_chars=10)
        reg_password = st.text_input("కొత్త పాస్‌వర్డ్ సెట్ చేసుకోండి (Password):", type="password")
        
        if st.button("అకౌంట్ క్రియేట్ చేయండి ✅", use_container_width=True):
            email_key = reg_email.strip().lower()
            if not reg_name.strip() or not email_key or not reg_password:
                st.warning("⚠️ దయచేసి అన్ని వివరాలు నింపండి!")
            elif "@" not in email_key or "." not in email_key:
                st.error("❌ దయచేసి సరైన ఈమెయిల్ అడ్రస్ ఇవ్వండి!")
            elif not re.match(r"^[6-9]\d{9}$", reg_phone.strip()):
                st.error("❌ దయచేసి సరైన 10 అంకెల భారతీయ ఫోన్ నంబర్ ఇవ్వండి!")
            elif email_key in users_db:
                st.error("⚠️ ఈ ఈమెయిల్‌తో ఇప్పటికే అకౌంట్ ఉంది! దయచేసి లాగిన్ అవ్వండి.")
            else:
                users_db[email_key] = {
                    "name": reg_name.strip(),
                    "email": email_key,
                    "phone": reg_phone.strip(),
                    "password": reg_password,
                    "is_pro": False
                }
                save_users(users_db)
                st.success("🎉 మీ అకౌంట్ విజయవంతంగా క్రియేట్ అయింది! ఇప్పుడు 'Login' ట్యాబ్‌లోకి వెళ్లి లాగిన్ అవ్వండి.")

# =========================================================

else:
    user = st.session_state.current_user
    users_db = load_users()
    
    
    with st.sidebar:
        st.markdown(f"### 👋 నమస్కారం, {user['name']}!")
        st.caption(f"📧 {user['email']}\n\n📱 +91 {user['phone']}")
        
        if st.button("🚪 లాగౌట్ (Logout)", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.current_user = {}
            st.session_state.generated_script = ""
            st.rerun()
            
        st.markdown("---")
        st.header("👑 ప్రీమియం మెంబర్‌షిప్")
        st.write("అన్ని 22 భారతీయ భాషలు & అన్‌లిమిటెడ్ స్క్రిప్ట్‌ల కోసం:")
        
        selected_plan = st.radio(
            "ప్లాన్ ఎంచుకోండి:",
            ["Monthly Plan - ₹200 (1 నెల)", "Yearly Plan - ₹1000 (1 సంవత్సరం)"]
        )
        
        if "₹200" in selected_plan:
            amount_to_pay = "200"
            plan_note = f"Monthly_200_{user['phone']}"
        else:
            amount_to_pay = "1000"
            plan_note = f"Yearly_1000_{user['phone']}"
            
        st.info(f"🔒 ఈ QR స్కాన్ చేస్తే ఖచ్చితంగా **₹{amount_to_pay}** మాత్రమే కట్ అవుతుంది (అమౌంట్ మార్చడానికి కుదరదు).")
        
        qr_image = generate_fixed_upi_qr(YOUR_UPI_ID, amount_to_pay, plan_note)
        st.image(qr_image, caption=f"Scan & Pay Exactly ₹{amount_to_pay} via PhonePe/GPay", use_container_width=True)
        
        st.markdown(f"**స్టెప్ 1:** స్కాన్ చేసి ₹{amount_to_pay} పంపండి.\n\n**స్టెప్ 2:** రసీదు స్క్రీన్‌షాట్‌ను WhatsApp (**{YOUR_WHATSAPP_NUMBER}**) కి పంపి **Access Code** పొందండి.")
        st.markdown("---")
        
        pro_code = st.text_input("ప్రీమియం యాక్సెస్ కోడ్ ఎంటర్ చేయండి:", type="password")
        if pro_code == SECRET_ACCESS_CODE:
            users_db[user["email"]]["is_pro"] = True
            save_users(users_db)
            st.session_state.current_user["is_pro"] = True
            
        is_pro = st.session_state.current_user.get("is_pro", False)

    
    st.title("🎬 ఆల్-ఇన్-వన్ AI మూవీ స్క్రిప్ట్ యాప్")
    
    if is_pro:
        st.success("👑 ప్రీమియం మెంబర్‌షిప్ యాక్టివ్! మీకు అన్ని భారతీయ భాషలు మరియు ఫీచర్లు అన్‌లాక్ అయ్యాయి.")
    else:
        st.warning("🆓 ఉచిత (Free) ప్లాన్: ప్రస్తుతం తెలుగు & ఇంగ్లీష్ మాత్రమే ఫ్రీ. అన్ని భాషల కోసం ఎడమవైపు ప్లాన్ ఎంచుకోండి.")

    col1, col2 = st.columns(2)
    with col1:
        genre = st.selectbox(
            "సినిమా జానర్ (Genre):", 
            ["Mass Action", "Comedy", "Suspense Thriller", "Love Story", "Sci-Fi", "Horror", "Family Drama", "Historical / Mythological"]
        )
    with col2:
        output_lang = st.selectbox(
            "ఏ భాషలో టైప్/స్క్రిప్ట్ కావాలి?:", 
            [
                "Auto-Detect: Same as Spoken/Typed Language (మీరు మాట్లాడిన/టైప్ చేసిన భాషలోనే)",
                "English (ఇంగ్లీష్ - Spoken/Typed or Translated)",
                "Telugu (తెలుగు - Spoken/Typed or Translated)",
                "Hindi (हिन्दी - Spoken/Typed or Translated)",
                "Tamil (தமிழ் - Spoken/Typed or Translated)",
                "Kannada (ಕನ್ನಡ - Spoken/Typed or Translated)",
                "Malayalam (മലയാളം - Spoken/Typed or Translated)",
                "Marathi (मराठी - Spoken/Typed or Translated)",
                "Bengali (বাংলা - Spoken/Typed or Translated)",
                "Gujarati (ગુજરાતી - Spoken/Typed or Translated)",
                "Punjabi (ਪੰਜਾਬੀ - Spoken/Typed or Translated)",
                "Odia (ଓଡ଼ିଆ - Spoken/Typed or Translated)",
                "Urdu (اردو - Spoken/Typed or Translated)",
                "Assamese (অসমীয়া - Spoken/Typed or Translated)",
                "Sanskrit (संस्कृतम् - Spoken/Typed or Translated)",
                "Konkani (कोंकणी - Spoken/Typed or Translated)",
                "Maithili (मैथिली - Spoken/Typed or Translated)",
                "Manipuri / Meitei (মৈতৈলোন্ - Spoken/Typed or Translated)",
                "Nepali (नेपाली - Spoken/Typed or Translated)",
                "Bodo (बर' - Spoken/Typed or Translated)",
                "Dogri (डोगरी - Spoken/Typed or Translated)",
                "Kashmiri (कॉशुर - Spoken/Typed or Translated)",
                "Santali (ᱥᱟᱱᱛᱟᱲᱤ - Spoken/Typed or Translated)",
                "Sindhi (سنڌي - Spoken/Typed or Translated)",
