import streamlit as st
st.set_page_config(page_title="IDS Dashboard", layout="wide")  # ✅ MUST BE FIRST

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import matplotlib.pyplot as plt
import shap
import json
import os
import hashlib
import secrets
import re

# -------- USER STORAGE --------
FILE = "users.json"

def load_users():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                return json.load(f)
        except:
            return {}   # ✅ handles empty/corrupt file
    return {}

def save_users(users):
    with open(FILE, "w") as f:
        json.dump(users, f)


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return {"salt": salt, "hash": digest}


def verify_password(password, credential):
    if isinstance(credential, dict):
        salt = credential.get("salt", "")
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest() == credential.get("hash")
    return credential == password


def normalize_users(users):
    updated = False
    for username, credential in list(users.items()):
        if isinstance(credential, str):
            users[username] = hash_password(credential)
            updated = True
    if updated:
        save_users(users)
    return users


def is_valid_email(value):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value))


def password_strength(password):
    score = 0
    score += len(password) >= 8
    score += bool(re.search(r"[A-Z]", password))
    score += bool(re.search(r"[a-z]", password))
    score += bool(re.search(r"[0-9]", password))
    score += bool(re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", password))

    if score <= 2:
        return "Weak", score
    if score == 3:
        return "Fair", score
    if score == 4:
        return "Strong", score
    return "Very Strong", score

# -------- SESSION --------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "login_attempts" not in st.session_state:
    st.session_state.login_attempts = 0

# -------- LOGIN UI --------
def login_ui():
    st.title("🔐 IDS Secure Access")
    st.markdown("""
    <div class="login-card">
        <div class="security-banner">Professional Security Portal</div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Forgot Password"])

    with tab1:
        username = st.text_input("Username / Email", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        st.info("Login attempts are limited. Passwords are stored securely using hashed credentials.")

        if st.button("Login", key="login_button"):
            if st.session_state.login_attempts >= 5:
                st.error("Too many failed attempts. Please use password reset or wait before trying again.")
            else:
                users = load_users()
                if username and password and username in users and verify_password(password, users[username]):
                    st.session_state.logged_in = True
                    st.session_state.login_attempts = 0
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.session_state.login_attempts += 1
                    st.error("Invalid username or password")
                    st.warning(f"Failed attempts: {st.session_state.login_attempts}/5")
                    if st.session_state.login_attempts >= 5:
                        st.warning("Account locked temporarily. Use password reset to regain access.")

    with tab2:
        new_user = st.text_input("Create Username / Email", key="register_username")
        new_pass = st.text_input("Create Password", type="password", key="register_password")
        confirm_pass = st.text_input("Confirm Password", type="password", key="register_confirm_password")

        strength_label, strength_score = password_strength(new_pass)
        if new_pass:
            st.caption(f"Password strength: {strength_label}")

        if st.button("Register", key="register_button"):
            users = load_users()
            if not new_user or not new_pass or not confirm_pass:
                st.warning("Please fill in all registration fields.")
            elif not is_valid_email(new_user):
                st.warning("Enter a valid email address for username.")
            elif new_user in users:
                st.warning("User already exists")
            elif new_pass != confirm_pass:
                st.warning("Passwords do not match")
            elif strength_score < 4:
                st.warning("Use a stronger password with uppercase, lowercase, numbers, and symbols.")
            else:
                users[new_user] = hash_password(new_pass)
                save_users(users)
                st.success("Registered successfully! Now login.")

    with tab3:
        recovery_user = st.text_input("Username / Email", key="reset_username")
        new_password = st.text_input("New Password", type="password", key="reset_new_password")
        confirm_new_password = st.text_input("Confirm New Password", type="password", key="reset_confirm_password")

        reset_strength_label, reset_strength_score = password_strength(new_password)
        if new_password:
            st.caption(f"Password strength: {reset_strength_label}")

        if st.button("Reset Password", key="reset_password_button"):
            users = load_users()
            if not recovery_user or not new_password or not confirm_new_password:
                st.warning("Please complete all password reset fields.")
            elif recovery_user not in users:
                st.error("User not found")
            elif new_password != confirm_new_password:
                st.warning("Passwords do not match")
            elif reset_strength_score < 4:
                st.warning("Choose a stronger password before resetting.")
            else:
                users[recovery_user] = hash_password(new_password)
                save_users(users)
                st.success("Password reset successfully! Please login.")
                st.session_state.login_attempts = 0

# -------- LOGIN CHECK --------
if not st.session_state.logged_in:
    login_ui()
    st.stop()

# -------- MAIN APP --------
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background: #000000;
        color: white;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #ffffff 0%, #f0f0f0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
        animation: fadeInDown 0.8s ease-out;
    }
    
    /* Professional Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.3);
    }
    
    /* Alert Styles */
    .alert-high {
        background: linear-gradient(135deg, #ff4757 0%, #ff3838 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #ff1a1a;
        box-shadow: 0 4px 15px rgba(255, 71, 87, 0.3);
        animation: slideInLeft 0.5s ease-out;
    }
    
    .alert-medium {
        background: linear-gradient(135deg, #ffa502 0%, #ff8c00 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #ff6600;
        box-shadow: 0 4px 15px rgba(255, 165, 2, 0.3);
        animation: slideInLeft 0.5s ease-out;
    }
    
    .alert-low {
        background: linear-gradient(135deg, #2ed573 0%, #26d065 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #20bf55;
        box-shadow: 0 4px 15px rgba(46, 213, 115, 0.3);
        animation: slideInLeft 0.5s ease-out;
    }
    
    /* Sidebar Enhancement */
    .sidebar-section {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        transition: transform 0.3s ease;
    }
    
    .sidebar-section:hover {
        transform: translateX(-5px);
    }
    
    /* Button Enhancements */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
    }
    
    /* Input Field Enhancements */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: rgba(255, 255, 255, 0.9);
        border: 2px solid rgba(102, 126, 234, 0.2);
        border-radius: 12px;
        padding: 0.75rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Professional Metrics */
    .metric-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        transition: transform 0.3s ease;
    }
    
    .metric-container:hover {
        transform: translateY(-5px);
    }
    
    /* Login Form Enhancement */
    .login-container {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(20px);
        padding: 3rem;
        border-radius: 24px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        border: 1px solid rgba(255,255,255,0.15);
        max-width: 520px;
        margin: 0 auto;
    }

    .login-card {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.18);
        padding: 1.5rem 2rem;
        border-radius: 24px;
        max-width: 760px;
        margin: 0 auto 1.5rem auto;
        box-shadow: 0 25px 80px rgba(0, 0, 0, 0.45);
        backdrop-filter: blur(15px);
    }

    .security-banner {
        color: #d1e9ff;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    
    /* Tab Enhancement */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
    }
    
    /* Loading Animation */
    .loading-spinner {
        animation: pulse 2s infinite;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background: linear-gradient(135deg, #2ed573 0%, #26d065 100%);
        border-radius: 12px;
        padding: 1rem;
        border-left: 4px solid #20bf55;
    }
    
    .stError {
        background: linear-gradient(135deg, #ff4757 0%, #ff3838 100%);
        border-radius: 12px;
        padding: 1rem;
        border-left: 4px solid #ff1a1a;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #ffa502 0%, #ff8c00 100%);
        border-radius: 12px;
        padding: 1rem;
        border-left: 4px solid #ff6600;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #3742fa 0%, #2f3542 100%);
        border-radius: 12px;
        padding: 1rem;
        border-left: 4px solid #2f3542;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }
        
        .metric-card {
            padding: 1rem;
        }
        
        .sidebar-section {
            padding: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

st.title(" Smart Intrusion Detection System")
st.write("Analyze network traffic and detect attacks using AI")

# Logout
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()

# -------- INPUT --------
st.sidebar.header("📂 Input Data")

option = st.sidebar.radio(
    "Select Input Method",
    ["Use Sample Data", "Manual Input", "Upload CSV"]
)

# -------- DATA --------
# Sample datasets for the numeric features
duration_dataset = [10, 2, 5, 8, 1, 12, 6, 9]
src_bytes_dataset = [500, 2000, 300, 1500, 100, 2500, 400, 1800]
dst_bytes_dataset = [1000, 3000, 400, 2500, 200, 3500, 500, 2800]

if option == "Use Sample Data":
    data = pd.DataFrame({
        "duration": duration_dataset,
        "src_bytes": src_bytes_dataset,
        "dst_bytes": dst_bytes_dataset,
        "label": [0,1,0,1,0,1,0,1]
    })

elif option == "Manual Input":
    duration = st.sidebar.number_input("Duration", value=10)
    src_bytes = st.sidebar.number_input("Source Bytes", value=500)
    dst_bytes = st.sidebar.number_input("Destination Bytes", value=1000)

    data = pd.DataFrame({
        "duration": [duration],
        "src_bytes": [src_bytes],
        "dst_bytes": [dst_bytes]
    })

    st.sidebar.markdown("**Sample Data Values**")
    st.sidebar.write(f"Duration: {duration_dataset}")
    st.sidebar.write(f"Source Bytes: {src_bytes_dataset}")
    st.sidebar.write(f"Destination Bytes: {dst_bytes_dataset}")

elif option == "Upload CSV":
    file = st.sidebar.file_uploader("Upload CSV file")
    if file is not None:
        try:
            data = pd.read_csv(file)
            st.sidebar.success(f"✅ File uploaded successfully! Shape: {data.shape}")
        except Exception as e:
            st.sidebar.error(f"❌ Error reading file: {str(e)}")
            st.stop()
    else:
        st.warning("⚠️ Please upload a CSV file to continue")
        st.stop()

# -------- DISPLAY --------
st.subheader("📊 Dataset Preview")
st.dataframe(data.head())

data = data.select_dtypes(include=['int64', 'float64'])

# ===============================
# 🔴 MANUAL INPUT (NO SHAP)
# ===============================
if option == "Manual Input":

    sample_data = pd.DataFrame({
        "duration": [10,2,5,8,1,12,6,9],
        "src_bytes": [500,2000,300,1500,100,2500,400,1800],
        "dst_bytes": [1000,3000,400,2500,200,3500,500,2800],
        "label": [0,1,0,1,0,1,0,1]
    })

    X_train = sample_data.drop('label', axis=1)
    y_train = sample_data['label']

    model = RandomForestClassifier()
    model.fit(X_train, y_train)

    X = data
    pred = model.predict(X)

    duration = X["duration"].values[0]
    src = X["src_bytes"].values[0]
    dst = X["dst_bytes"].values[0]

    pred_override = 1 if duration > 100 else pred[0]
    result = "🚨 Attack Detected" if pred_override == 1 else "✅ Normal Traffic"

    if pred_override == 1:
        st.error(f"Prediction: {result}")
    else:
        st.success(f"Prediction: {result}")

    st.subheader("📝 Why this is an Attack")

    if pred_override == 1:
        st.error("🚨 Attack detected due to abnormal network activity")

        if src > 4000:
            st.write("👉 High source data → suspicious sending behavior")

        if dst > 8000:
            st.write("👉 High destination data → unusual receiving traffic")

        if duration > 100:
            st.write("👉 Long connection duration → abnormal session")

    else:
        st.success("✅ Traffic is normal")
        st.write("👉 All values are within safe range")

# ===============================
# 🟢 SAMPLE / CSV (WITH SHAP)
# ===============================
else:
    if 'label' in data.columns:

        X = data.drop('label', axis=1)
        y = data['label']

        model = RandomForestClassifier()
        model.fit(X, y)

        st.subheader("🧠 Explainable AI (SHAP)")

        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)

        plt.clf()  # ✅ FIX: clear old plots
        shap.summary_plot(shap_values, X, show=False)
        st.pyplot(plt.gcf())  # ✅ FIX: correct rendering

        # -------- TEXT EXPLANATION --------
        st.subheader("📝 Explanation")

        if isinstance(shap_values, list):
            vals = shap_values[1][0]
        else:
            vals = shap_values[0]

        vals = np.array(vals).flatten()   # ✅ FIX: convert to 1D values
        importance = list(zip(X.columns, vals))
        importance = sorted(importance, key=lambda x: abs(x[1]), reverse=True)

        top_feature, top_value = importance[0]

        if top_value > 0:
            st.write(f"👉 {top_feature} increased attack probability")
        else:
            st.write(f"👉 {top_feature} reduced attack probability")

        for f, v in importance[:3]:
            st.write(f"- {f}: {'⬆️' if v > 0 else '⬇️'} influence")

    else:
        st.error("❌ Dataset must contain 'label' column")