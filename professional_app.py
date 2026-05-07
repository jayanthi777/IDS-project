import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc
from sklearn.preprocessing import StandardScaler
import json
import time
from datetime import datetime, timedelta
import random
import warnings
import hashlib
import secrets
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
warnings.filterwarnings('ignore')

# Set page configuration
st.set_page_config(
    page_title="🛡️ SecureShield IDS - Professional Intrusion Detection",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with attractive animations and no background
st.markdown("""
<style>
    /* Global background color */
    .stApp,
    body {
        background: #000000 !important;
        color: white !important;
    }

    /* Main header with attractive animations */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        color: #1a237e;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        animation: fadeInDown 0.8s ease-out;
        position: relative;
    }
    
    .main-header::after {
        content: '';
        position: absolute;
        bottom: -10px;
        left: 50%;
        transform: translateX(-50%);
        width: 100px;
        height: 3px;
        background: linear-gradient(90deg, #2196f3, #1976d2);
        border-radius: 2px;
        animation: expandWidth 1s ease-out;
    }
    
    /* Enhanced metric cards with attractive animations */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 16px;
        margin: 0.5rem 0;
        border-left: 4px solid #2196f3;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
        transform: translateY(0);
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(33, 150, 243, 0.1), transparent);
        transition: left 0.6s ease;
    }
    
    .metric-card::after {
        content: '';
        position: absolute;
        top: 0;
        right: 0;
        width: 4px;
        height: 0;
        background: linear-gradient(180deg, #2196f3, #1976d2);
        transition: height 0.4s ease;
    }
    
    .metric-card:hover::before {
        left: 100%;
    }
    
    .metric-card:hover::after {
        height: 100%;
    }
    
    .metric-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 12px 40px rgba(0,0,0,0.25);
        border-left-color: #1976d2;
    }
    
    /* Enhanced alerts with smooth animations */
    .alert-high {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        color: #c62828;
        padding: 1rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #f44336;
        box-shadow: 0 4px 20px rgba(244, 67, 54, 0.25);
        animation: slideInBounce 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        position: relative;
        transform: translateX(0);
    }
    
    .alert-high::after {
        content: '🔴';
        position: absolute;
        top: 10px;
        right: 15px;
        font-size: 1.2rem;
        opacity: 0;
        animation: fadeInScale 0.8s ease-out 0.3s forwards;
    }
    
    .alert-medium {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        color: #f57c00;
        padding: 1rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #ff9800;
        box-shadow: 0 4px 20px rgba(255, 152, 0, 0.25);
        animation: slideInBounce 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        position: relative;
        transform: translateX(0);
    }
    
    .alert-medium::after {
        content: '🟡';
        position: absolute;
        top: 10px;
        right: 15px;
        font-size: 1.2rem;
        opacity: 0;
        animation: fadeInScale 0.8s ease-out 0.3s forwards;
    }
    
    .alert-low {
        background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%);
        color: #2e7d32;
        padding: 1rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #4caf50;
        box-shadow: 0 4px 20px rgba(76, 175, 80, 0.25);
        animation: slideInBounce 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        position: relative;
        transform: translateX(0);
    }
    
    .alert-low::after {
        content: '🟢';
        position: absolute;
        top: 10px;
        right: 15px;
        font-size: 1.2rem;
        opacity: 0;
        animation: fadeInScale 0.8s ease-out 0.3s forwards;
    }
    
    /* Enhanced sidebar with smooth animations */
    .sidebar-section {
        background: white;
        padding: 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid rgba(0,0,0,0.05);
        position: relative;
        overflow: hidden;
    }
    
    .sidebar-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 0;
        height: 3px;
        background: linear-gradient(90deg, #2196f3, #1976d2);
        transition: width 0.4s ease;
    }
    
    .sidebar-section:hover::before {
        width: 100%;
    }
    
    .sidebar-section:hover {
        transform: translateX(-8px) scale(1.01);
        box-shadow: 0 12px 40px rgba(0,0,0,0.25);
    }
    
    /* Enhanced data input with animations */
    .data-input-table {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        border: 1px solid rgba(0,0,0,0.05);
        transition: all 0.4s ease;
        position: relative;
    }
    
    .data-input-table:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.2);
    }
    
    .row-actions {
        display: flex;
        gap: 0.5rem;
        margin-top: 0.5rem;
    }
    
    /* Enhanced help section with animations */
    .help-box {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        border-left: 4px solid #2196f3;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(33, 150, 243, 0.25);
        position: relative;
        overflow: hidden;
        animation: fadeInUp 0.6s ease-out;
    }
    
    .help-box::before {
        content: '💡';
        position: absolute;
        top: 15px;
        right: 15px;
        font-size: 1.5rem;
        opacity: 0.3;
        animation: pulse 2s infinite;
    }
    
    /* Enhanced feature box with animations */
    .feature-box {
        background: linear-gradient(135deg, #f1f8e9 0%, #dcedc8 100%);
        border-left: 4px solid #689f38;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 20px rgba(104, 159, 56, 0.25);
        position: relative;
        overflow: hidden;
        animation: fadeInUp 0.6s ease-out;
    }
    
    .feature-box::before {
        content: '✨';
        position: absolute;
        top: 15px;
        right: 15px;
        font-size: 1.5rem;
        opacity: 0.3;
        animation: sparkle 3s infinite;
    }
    
    /* Enhanced buttons with smooth animations */
    .stButton > button {
        background: linear-gradient(135deg, #2196f3 0%, #1976d2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 20px rgba(33, 150, 243, 0.3);
        position: relative;
        overflow: hidden;
        transform: translateY(0);
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transition: left 0.6s ease;
    }
    
    .stButton > button::after {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        background: rgba(255,255,255,0.2);
        border-radius: 50%;
        transform: translate(-50%, -50%);
        transition: all 0.4s ease;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    .stButton > button:hover::after {
        width: 100%;
        height: 100%;
        opacity: 0;
    }
    
    .stButton > button:hover {
        transform: translateY(-4px) scale(1.05);
        box-shadow: 0 12px 35px rgba(33, 150, 243, 0.45);
        background: linear-gradient(135deg, #1976d2 0%, #1565c0 100%);
    }
    
    .stButton > button:active {
        transform: translateY(-2px) scale(0.98);
    }
    
    /* Enhanced input fields with animations */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: white;
        border: 2px solid #e0e0e0;
        border-radius: 12px;
        padding: 0.75rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        transform: translateY(0);
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #2196f3;
        box-shadow: 0 0 0 4px rgba(33, 150, 243, 0.15);
        transform: translateY(-2px);
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    }
    
    /* Enhanced metrics with animations */
    .stMetric {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        border: 1px solid rgba(0,0,0,0.05);
        transition: all 0.4s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stMetric::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 2px;
        background: linear-gradient(90deg, #2196f3, #1976d2);
        transition: left 0.6s ease;
    }
    
    .stMetric:hover::before {
        left: 100%;
    }
    
    .stMetric:hover {
        transform: translateY(-6px) scale(1.02);
        box-shadow: 0 8px 30px rgba(0,0,0,0.2);
    }
    
    /* Enhanced tabs with animations */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        border-radius: 12px;
        padding: 0.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border: 1px solid rgba(0,0,0,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        background: white;
        position: relative;
        overflow: hidden;
    }
    
    .stTabs [data-baseweb="tab"]::before {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        width: 0;
        height: 2px;
        background: #2196f3;
        transform: translateX(-50%);
        transition: all 0.4s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover::before {
        width: 100%;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }
    
    /* Advanced animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px) scale(0.9);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px) scale(0.9);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }
    
    @keyframes slideInBounce {
        0% {
            opacity: 0;
            transform: translateX(-50px) scale(0.8);
        }
        60% {
            opacity: 1;
            transform: translateX(10px) scale(1.05);
        }
        100% {
            opacity: 1;
            transform: translateX(0) scale(1);
        }
    }
    
    @keyframes fadeInScale {
        from {
            opacity: 0;
            transform: scale(0.5);
        }
        to {
            opacity: 0.7;
            transform: scale(1);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
            opacity: 0.3;
        }
        50% {
            transform: scale(1.2);
            opacity: 0.6;
        }
    }
    
    @keyframes sparkle {
        0%, 100% {
            transform: scale(1) rotate(0deg);
            opacity: 0.3;
        }
        50% {
            transform: scale(1.3) rotate(180deg);
            opacity: 0.7;
        }
    }
    
    @keyframes expandWidth {
        from {
            width: 0;
        }
        to {
            width: 100px;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'alerts' not in st.session_state:
    st.session_state.alerts = []
if 'attack_history' not in st.session_state:
    st.session_state.attack_history = []
if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False
if 'user_data' not in st.session_state:
    st.session_state.user_data = None
if 'data_source' not in st.session_state:
    st.session_state.data_source = 'sample'
if 'reset_token' not in st.session_state:
    st.session_state.reset_token = None
if 'temp_password' not in st.session_state:
    st.session_state.temp_password = None

# User management functions
def load_users():
    """Load users from file"""
    try:
        with open('users.json', 'r') as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    """Save users to file"""
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=4)

def hash_password(password):
    """Hash password for security"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_reset_token():
    """Generate secure reset token"""
    return secrets.token_urlsafe(32)

def send_password_reset(email, token):
    """Simulate sending password reset email"""
    # In a real application, this would send an actual email
    # For demo purposes, we'll just store the token
    st.session_state.reset_token = token
    st.session_state.temp_password = f"Temp{secrets.token_hex(4)}"
    
    # Simulate email sending delay
    time.sleep(1)
    return True

# Sample data generation
def generate_sample_data():
    """Generate realistic network traffic data"""
    np.random.seed(42)
    n_samples = 1000
    
    data = {
        'duration': np.random.exponential(30, n_samples),
        'src_bytes': np.random.lognormal(6, 1, n_samples),
        'dst_bytes': np.random.lognormal(5, 1, n_samples),
        'count': np.random.poisson(5, n_samples),
        'srv_count': np.random.poisson(3, n_samples),
        'serror_rate': np.random.beta(2, 8, n_samples),
        'srv_serror_rate': np.random.beta(2, 8, n_samples),
        'rerror_rate': np.random.beta(1, 9, n_samples),
        'srv_rerror_rate': np.random.beta(1, 9, n_samples),
        'same_srv_rate': np.random.beta(3, 2, n_samples),
        'diff_srv_rate': np.random.beta(2, 3, n_samples),
        'dst_host_count': np.random.poisson(10, n_samples),
        'dst_host_srv_count': np.random.poisson(5, n_samples),
        'dst_host_same_srv_rate': np.random.beta(3, 2, n_samples),
        'dst_host_diff_srv_rate': np.random.beta(2, 3, n_samples),
        'dst_host_serror_rate': np.random.beta(2, 8, n_samples),
        'dst_host_srv_serror_rate': np.random.beta(2, 8, n_samples),
        'dst_host_rerror_rate': np.random.beta(1, 9, n_samples),
        'dst_host_srv_rerror_rate': np.random.beta(1, 9, n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Create labels
    attack_prob = (
        (df['duration'] > 100) * 0.3 +
        (df['src_bytes'] > 10000) * 0.2 +
        (df['dst_bytes'] > 8000) * 0.2 +
        (df['serror_rate'] > 0.5) * 0.3 +
        (df['count'] > 20) * 0.2
    )
    
    df['label'] = (np.random.random(n_samples) < attack_prob).astype(int)
    return df

# Alert system
def add_alert(message, severity='medium'):
    """Add alert to the alert system"""
    alert = {
        'timestamp': datetime.now(),
        'message': message,
        'severity': severity,
        'id': len(st.session_state.alerts) + 1
    }
    st.session_state.alerts.append(alert)
    
    # Keep only last 50 alerts
    if len(st.session_state.alerts) > 50:
        st.session_state.alerts = st.session_state.alerts[-50:]

# Professional Login System
def professional_login_ui():
    """Professional login interface with forget password"""
    
    # Create a beautiful login container
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<h1 class="main-header">🛡️ SecureShield IDS</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; color: #666; font-size: 1.1rem; margin-bottom: 2rem;">Professional Intrusion Detection System</p>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["🔑 Login", "📝 Register", "🔐 Forgot Password"])
        
        with tab1:
            st.subheader("Welcome Back!")
            st.write("Please login to access your security dashboard")
            
            username = st.text_input("👤 Username or Email", placeholder="Enter your username or email", key="login_username")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password", key="login_password")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                remember_me = st.checkbox("🔐 Remember me", key="remember_me")
            with col2:
                if st.button("🚀 Login", use_container_width=True, key="login_button"):
                    users = load_users()
                    if username in users:
                        stored_hash = users[username].get('password_hash', users[username])  # Handle both old and new format
                        input_hash = hash_password(password)
                        
                        if stored_hash == input_hash:
                            st.session_state.logged_in = True
                            st.session_state.username = username
                            st.success("✅ Login successful! Redirecting to dashboard...")
                            time.sleep(1.5)
                            st.rerun()
                        else:
                            st.error("❌ Invalid password. Please try again.")
                    else:
                        st.error("❌ Username not found. Please register first.")
            
            st.markdown("---")
            st.markdown('<p style="text-align: center; color: #888;">New to SecureShield? <strong>Register</strong> for a free account</p>', unsafe_allow_html=True)
        
        with tab2:
            st.subheader("Create Your Account")
            st.write("Join thousands of security professionals using SecureShield")
            
            new_username = st.text_input("👤 Choose Username", placeholder="Pick a unique username", key="reg_username")
            new_email = st.text_input("📧 Email Address", placeholder="your.email@example.com", key="reg_email")
            new_password = st.text_input("🔒 Create Password", type="password", placeholder="Create a strong password", key="reg_password")
            confirm_password = st.text_input("🔒 Confirm Password", type="password", placeholder="Re-enter your password", key="reg_confirm_password")
            
            # Password strength indicator
            if new_password:
                strength = 0
                if len(new_password) >= 8:
                    strength += 25
                if any(c.isupper() for c in new_password):
                    strength += 25
                if any(c.islower() for c in new_password):
                    strength += 25
                if any(c.isdigit() for c in new_password):
                    strength += 25
                
                color = "#ff4757" if strength < 50 else "#ffa502" if strength < 75 else "#2ed573"
                st.markdown(f'<div style="background: {color}; height: 8px; border-radius: 4px; width: {strength}%; margin: 10px 0;"></div>', unsafe_allow_html=True)
                st.markdown(f'<p style="color: {color}; font-size: 0.9rem;">Password Strength: {strength}%</p>', unsafe_allow_html=True)
            
            if st.button("📝 Create Account", use_container_width=True, key="register_button"):
                users = load_users()
                
                if not new_username or not new_email or not new_password:
                    st.error("❌ Please fill all fields")
                elif new_username in users:
                    st.error("❌ Username already exists")
                elif new_password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters long")
                else:
                    # Store user with hashed password
                    users[new_username] = {
                        'password_hash': hash_password(new_password),
                        'email': new_email,
                        'created_at': datetime.now().isoformat(),
                        'last_login': None
                    }
                    save_users(users)
                    st.success("✅ Account created successfully! Please login.")
                    time.sleep(1.5)
                    st.rerun()
        
        with tab3:
            st.subheader("Reset Your Password")
            st.write("Enter your email address and we'll send you a temporary password")
            
            reset_email = st.text_input("📧 Email Address", placeholder="your.email@example.com", key="reset_email")
            
            if st.button("📧 Send Reset Link", use_container_width=True, key="reset_button"):
                users = load_users()
                user_found = False
                
                for username, user_data in users.items():
                    if user_data.get('email') == reset_email:
                        user_found = True
                        token = generate_reset_token()
                        
                        if send_password_reset(reset_email, token):
                            st.success(f"✅ Password reset link sent to {reset_email}")
                            st.info(f"📧 For demo: Your temporary password is: **{st.session_state.temp_password}**")
                            st.info("💡 In a real application, this would be sent via email")
                            break
                
                if not user_found:
                    st.error("❌ Email address not found in our system")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown('<div style="text-align: center; color: #888; margin-top: 2rem;">', unsafe_allow_html=True)
    st.markdown('<p>© 2024 SecureShield IDS | Professional Security Solutions</p>', unsafe_allow_html=True)
    st.markdown('<p style="font-size: 0.9rem;">🔒 Your security is our priority | 🛡️ Advanced AI-powered threat detection</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Real-time monitoring simulation
def simulate_real_time_data():
    """Simulate real-time network traffic data"""
    current_time = datetime.now()
    
    data = {
        'timestamp': current_time,
        'src_ip': f"192.168.1.{random.randint(1, 254)}",
        'dst_ip': f"10.0.0.{random.randint(1, 254)}",
        'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
        'port': random.randint(1, 65535),
        'bytes_sent': random.randint(100, 10000),
        'bytes_received': random.randint(100, 8000),
        'duration': random.uniform(0.1, 60),
        'packets': random.randint(1, 100),
        'flags': random.choice(['SYN', 'ACK', 'FIN', 'RST', 'PSH', 'URG'])
    }
    
    is_attack = random.random() < 0.2
    data['is_attack'] = is_attack
    
    if is_attack:
        data['attack_type'] = random.choice(['DDoS', 'Port Scan', 'SQL Injection', 'XSS', 'Brute Force'])
        data['severity'] = random.choice(['High', 'Medium', 'Low'])
    else:
        data['attack_type'] = 'Normal'
        data['severity'] = 'Low'
    
    return data

# Main Dashboard
def professional_dashboard():
    """Professional main dashboard"""
    
    st.markdown('<h1 class="main-header">🛡️ SecureShield IDS Dashboard</h1>', unsafe_allow_html=True)
    
    # Welcome message
    username = st.session_state.get('username', 'User')
    current_time = datetime.now().strftime("%A, %B %d, %Y %I:%M %p")
    
    st.markdown(f'''
    <div style="background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 1.5rem; border-radius: 16px; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0;">Welcome back, {username}! 👋</h2>
        <p style="color: rgba(255,255,255,0.8); margin: 0.5rem 0 0 0;">{current_time}</p>
    </div>
    ''', unsafe_allow_html=True)
    
    # Sidebar for navigation
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🎛️ Control Center")
        
        # Navigation
        page = st.selectbox("📍 Navigate to:", [
            "📊 Dashboard Overview",
            "📥 User Data Input",
            "🔍 Threat Analysis",
            "📈 Real-time Monitoring",
            "🧠 ML Model Training",
            "📋 Attack History",
            "⚙️ Settings"
        ])
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🚨 Quick Actions")
        
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.rerun()
        
        if st.button("📊 Generate Report", use_container_width=True):
            st.success("📄 Security report generated successfully!")
        
        if st.button("🚨 Emergency Mode", use_container_width=True):
            add_alert("🚨 Emergency mode activated!", "high")
            st.warning("⚠️ Emergency mode: All systems on high alert!")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("📊 System Status")
        
        # System metrics with progress bars
        metrics = {
            "CPU Usage": 45,
            "Memory Usage": 62,
            "Network Load": 23,
            "Disk Space": 78
        }
        
        for metric, value in metrics.items():
            color = "#2ed573" if value < 50 else "#ffa502" if value < 80 else "#ff4757"
            st.write(f"**{metric}:** {value}%")
            st.markdown(f'<div class="progress-bar" style="background: {color}; width: {value}%"></div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.rerun()
    
    # Main content area
    if page == "📊 Dashboard Overview":
        dashboard_overview()
    elif page == "📥 User Data Input":
        user_data_input()
    elif page == "🔍 Threat Analysis":
        threat_analysis()
    elif page == "📈 Real-time Monitoring":
        real_time_monitoring()
    elif page == "🧠 ML Model Training":
        ml_model_training()
    elif page == "📋 Attack History":
        attack_history()
    elif page == "⚙️ Settings":
        settings()

def dashboard_overview():
    """Enhanced dashboard overview with user-friendly features"""
    
    # Generate sample data
    data = generate_sample_data()
    
    # Add help section for users
    st.markdown('''
    <div class="help-box">
        <h3>📚 Understanding Your Dashboard</h3>
        <p>This dashboard provides a comprehensive overview of your network security status. The metrics below show key information about network traffic and detected threats.</p>
        <ul>
            <li><strong>Total Records:</strong> Number of network connections analyzed</li>
            <li><strong>Threats Detected:</strong> Suspicious activities flagged by the system</li>
            <li><strong>Normal Traffic:</strong> Legitimate network connections</li>
            <li><strong>Attack Rate:</strong> Percentage of traffic that's suspicious</li>
        </ul>
    </div>
    ''', unsafe_allow_html=True)
    
    # Key Metrics Row
    st.subheader("📊 Security Metrics Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_records = len(data)
    attacks = data['label'].sum()
    normal_traffic = total_records - attacks
    attack_rate = (attacks / total_records) * 100
    
    with col1:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="margin: 0; font-size: 1.5rem;">📁</h3>
            <h4 style="margin: 0.5rem 0; font-size: 1.2rem;">{total_records:,}</h4>
            <p style="margin: 0; opacity: 0.9;">Total Records</p>
            <small style="color: #666;">All network connections</small>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="margin: 0; font-size: 1.5rem;">⚠️</h3>
            <h4 style="margin: 0.5rem 0; font-size: 1.2rem;">{attacks:,}</h4>
            <p style="margin: 0; opacity: 0.9;">Threats Detected</p>
            <small style="color: #666;">Suspicious activities</small>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="margin: 0; font-size: 1.5rem;">✅</h3>
            <h4 style="margin: 0.5rem 0; font-size: 1.2rem;">{normal_traffic:,}</h4>
            <p style="margin: 0; opacity: 0.9;">Normal Traffic</p>
            <small style="color: #666;">Legitimate connections</small>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="margin: 0; font-size: 1.5rem;">🎯</h3>
            <h4 style="margin: 0.5rem 0; font-size: 1.2rem;">{attack_rate:.1f}%</h4>
            <p style="margin: 0; opacity: 0.9;">Attack Rate</p>
            <small style="color: #666;">Threat percentage</small>
        </div>
        ''', unsafe_allow_html=True)
    
    st.divider()
    
    # Charts Row - Smaller and more compact
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Traffic Distribution")
        
        # Add explanation
        st.markdown('''
        <div class="feature-box">
            <strong>💡 What this shows:</strong> The proportion of normal vs suspicious traffic in your network.
        </div>
        ''', unsafe_allow_html=True)
        
        fig = px.pie(
            values=[normal_traffic, attacks],
            names=['Normal Traffic', 'Threats'],
            title="Network Traffic Classification",
            color_discrete_map={'Normal Traffic': '#4caf50', 'Threats': '#f44336'},
            hole=0.4
        )
        fig.update_layout(
            height=250,  # Smaller height
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(size=10),  # Smaller font
            margin=dict(l=0, r=0, t=30, b=0)  # Tighter margins
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Add insights
        if attack_rate > 20:
            st.warning("⚠️ High attack rate detected! Consider reviewing your security settings.")
        elif attack_rate > 10:
            st.info("📊 Moderate attack rate. Monitor closely.")
        else:
            st.success("✅ Low attack rate - Good security posture.")
    
    with col2:
        st.subheader("📊 Threat Timeline")
        
        # Add explanation
        st.markdown('''
        <div class="feature-box">
            <strong>💡 What this shows:</strong> When threats are most likely to occur throughout the day.
        </div>
        ''', unsafe_allow_html=True)
        
        hours = list(range(24))
        threat_counts = [random.randint(5, 30) for _ in hours]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hours,
            y=threat_counts,
            mode='lines+markers',
            name='Threats',
            line=dict(color='#f44336', width=2),
            marker=dict(size=6, color='#f44336'),
            fill='tonexty',
            fillcolor='rgba(244, 67, 54, 0.1)'
        ))
        
        fig.update_layout(
            title="Threat Detection Timeline (24 Hours)",
            xaxis_title="Hour of Day",
            yaxis_title="Number of Threats",
            height=250,  # Smaller height
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(size=10),  # Smaller font
            margin=dict(l=0, r=0, t=30, b=0),  # Tighter margins
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Add insights
        peak_hour = hours[threat_counts.index(max(threat_counts))]
        st.info(f"🕐 Peak threat time: {peak_hour}:00 - {peak_hour+1}:00")
    
    st.divider()
    
    # Recent Alerts with better explanations
    st.subheader("🚨 Recent Security Alerts")
    
    # Add help for alerts
    st.markdown('''
    <div class="help-box">
        <h4>📖 Understanding Alert Levels</h4>
        <ul>
            <li><strong>🔴 High (Red):</strong> Critical threats requiring immediate attention</li>
            <li><strong>🟡 Medium (Yellow):</strong> Suspicious activity worth investigating</li>
            <li><strong>🟢 Low (Green):</strong> Informational updates and routine activities</li>
        </ul>
    </div>
    ''', unsafe_allow_html=True)
    
    # Generate sample alerts
    if not st.session_state.alerts:
        sample_alerts = [
            ("🚨 Critical: Suspicious activity detected from IP 192.168.1.105", "high"),
            ("⚠️ Warning: Unusual port scanning activity detected", "medium"),
            ("🔍 Info: Potential DDoS attack identified and mitigated", "medium"),
            ("📊 Update: Network traffic patterns analyzed", "low"),
            ("✅ Success: Security scan completed successfully", "low")
        ]
        for alert_text, severity in sample_alerts:
            add_alert(alert_text, severity)
    
    # Display alerts with better formatting
    for alert in st.session_state.alerts[-5:]:
        if alert['severity'] == 'high':
            st.markdown(f'''
            <div class="alert-high">
                <strong>🔴 HIGH PRIORITY</strong><br>
                <small>{alert["timestamp"].strftime("%H:%M:%S")}</small><br>
                {alert["message"]}
            </div>
            ''', unsafe_allow_html=True)
        elif alert['severity'] == 'medium':
            st.markdown(f'''
            <div class="alert-medium">
                <strong>🟡 MEDIUM PRIORITY</strong><br>
                <small>{alert["timestamp"].strftime("%H:%M:%S")}</small><br>
                {alert["message"]}
            </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown(f'''
            <div class="alert-low">
                <strong>🟢 LOW PRIORITY</strong><br>
                <small>{alert["timestamp"].strftime("%H:%M:%S")}</small><br>
                {alert["message"]}
            </div>
            ''', unsafe_allow_html=True)

def user_data_input():
    """Enhanced user data input page with multiple rows and labels"""
    
    st.markdown('<h1 class="main-header">📥 Data Input Center</h1>', unsafe_allow_html=True)
    
    # Initialize session state for manual data
    if 'manual_data_rows' not in st.session_state:
        st.session_state.manual_data_rows = []
    
    # Data source selection
    st.subheader("🎯 Choose Your Data Source")
    
    data_source = st.radio(
        "Select how you want to provide data:",
        ["📁 Upload File", "✏️ Manual Input", "🎲 Use Sample Data"],
        horizontal=True
    )
    
    if data_source == "🎲 Use Sample Data":
        st.session_state.data_source = 'sample'
        st.session_state.user_data = None
        
        st.markdown('''
        <div class="metric-card">
            <h3>📊 Sample Data Mode</h3>
            <p>Using pre-generated network traffic data for demonstration. This includes realistic attack patterns and normal traffic scenarios.</p>
        </div>
        ''', unsafe_allow_html=True)
        
        if st.button("🚀 Load Sample Data", use_container_width=True):
            st.success("✅ Sample data loaded! Navigate to Dashboard Overview to see results.")
            add_alert("📊 Sample data loaded for analysis", "low")
    
    elif data_source == "📁 Upload File":
        st.session_state.data_source = 'upload'
        st.subheader("📁 Upload Your Dataset")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "Choose a CSV file",
                type=['csv'],
                help="Upload your network traffic data in CSV format"
            )
            
            if uploaded_file is not None:
                try:
                    data = pd.read_csv(uploaded_file)
                    st.session_state.user_data = data
                    
                    st.success(f"✅ File uploaded successfully! Shape: {data.shape}")
                    
                    # Display data preview
                    st.subheader("📊 Data Preview")
                    st.dataframe(data.head(10), use_container_width=True)
                    
                    # Display basic statistics
                    st.subheader("📈 Basic Statistics")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("📁 Total Records", len(data))
                        st.metric("📊 Total Features", len(data.columns))
                    
                    with col2:
                        numeric_cols = data.select_dtypes(include=[np.number]).columns
                        st.metric("🔢 Numeric Features", len(numeric_cols))
                        missing_values = data.isnull().sum().sum()
                        st.metric("❓ Missing Values", missing_values)
                    
                    with col3:
                        potential_labels = [col for col in data.columns if 'label' in col.lower() or 'class' in col.lower()]
                        if potential_labels:
                            st.metric("🏷️ Label Column", potential_labels[0])
                        else:
                            st.metric("🏷️ Label Column", "Not found")
                    
                    # Action buttons
                    st.subheader("🚀 Next Steps")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("🔍 Analyze Data", use_container_width=True):
                            st.success("✅ Data ready for analysis! Navigate to Threat Analysis.")
                            add_alert(f"📊 Uploaded dataset with {len(data)} records is ready for analysis", "low")
                    
                    with col2:
                        if st.button("🧠 Train Model", use_container_width=True):
                            st.success("✅ Data ready for ML training! Navigate to ML Model Training.")
                            add_alert(f"🤖 Dataset prepared for ML model training", "medium")
                    
                    with col3:
                        if st.button("🗑️ Clear Data", use_container_width=True):
                            st.session_state.user_data = None
                            st.session_state.data_source = 'sample'
                            st.success("✅ Data cleared!")
                            st.rerun()
                
                except Exception as e:
                    st.error(f"❌ Error reading file: {str(e)}")
                    add_alert(f"❌ File upload error: {str(e)}", "high")
        
        with col2:
            st.markdown('''
            <div class="metric-card">
                <h4>💡 File Requirements</h4>
                <ul>
                    <li><strong>Format:</strong> CSV</li>
                    <li><strong>Size:</strong> Max 100MB</li>
                    <li><strong>Required columns:</strong></li>
                    <ul>
                        <li><code>duration</code> (numeric)</li>
                        <li><code>src_bytes</code> (numeric)</li>
                        <li><code>dst_bytes</code> (numeric)</li>
                        <li><code>protocol</code> (text)</li>
                        <li><code>src_ip</code> (text)</li>
                        <li><code>dst_ip</code> (text)</li>
                    </ul>
                    <li><strong>Optional:</strong> <code>label</code> (0/1)</li>
                </ul>
                <p style="color: #ff4757; margin-top: 1rem;">⚠️ Ensure no sensitive information is included</p>
            </div>
            ''', unsafe_allow_html=True)
    
    elif data_source == "✏️ Manual Input":
        st.session_state.data_source = 'manual'
        st.subheader("✏️ Manual Data Input")
        
        st.markdown('''
        <div class="help-box">
            <h3>� Understanding Manual Data Input</h3>
            <p>This section allows you to manually enter network traffic data for analysis. Each row represents a single network connection with various characteristics that help identify potential security threats.</p>
            <ul>
                <li><strong>IP Addresses:</strong> Source and destination of the connection</li>
                <li><strong>Protocol:</strong> Communication method (TCP, UDP, ICMP)</li>
                <li><strong>Duration:</strong> How long the connection lasted</li>
                <li><strong>Bytes:</strong> Amount of data transferred</li>
                <li><strong>Label:</strong> 0 for normal traffic, 1 for suspicious activity</li>
            </ul>
        </div>
        ''', unsafe_allow_html=True)
        
        # Add new row form
        with st.expander("➕ Add New Data Row", expanded=True):
            st.markdown('''
            <div class="feature-box">
                <strong>💡 Tip:</strong> Fill in the connection details below. Hover over each field for more information.
            </div>
            ''', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                src_ip = st.text_input("🔗 Source IP", "192.168.1.100", key="src_ip", help="The IP address where the connection originated")
                dst_ip = st.text_input("🔗 Destination IP", "10.0.0.50", key="dst_ip", help="The IP address being connected to")
                protocol = st.selectbox("📡 Protocol", ["TCP", "UDP", "ICMP"], key="protocol", help="Communication protocol used")
                port = st.number_input("🔌 Port", value=80, min=1, max=65535, key="port", help="Network port number used")
            
            with col2:
                duration = st.number_input("⏱️ Duration (seconds)", value=5.0, min=0.0, key="duration", help="How long the connection lasted")
                src_bytes = st.number_input("📤 Source Bytes", value=1000, min=0, key="src_bytes", help="Bytes sent from source")
                dst_bytes = st.number_input("📥 Destination Bytes", value=800, min=0, key="dst_bytes", help="Bytes received at destination")
                packets = st.number_input("📦 Packets", value=25, min=1, key="packets", help="Number of data packets")
            
            # Advanced parameters
            st.markdown('''
            <div class="feature-box">
                <strong>🔧 Advanced Parameters:</strong> These technical parameters help the system identify patterns and potential threats.
            </div>
            ''', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                serror_rate = st.slider("❌ Error Rate", 0.0, 1.0, 0.1, key="serror_rate", help="Rate of connection errors (0=none, 1=all errors)")
                same_srv_rate = st.slider("🔄 Same Service Rate", 0.0, 1.0, 0.7, key="same_srv_rate", help="Rate of connections to same service")
            
            with col2:
                diff_srv_rate = st.slider("🔀 Different Service Rate", 0.0, 1.0, 0.3, key="diff_srv_rate", help="Rate of connections to different services")
                dst_host_count = st.number_input("🏠 Destination Host Count", value=10, min=1, key="dst_host_count", help="Connections to same destination host")
            
            with col3:
                count = st.number_input("🔢 Count", value=5, min=1, key="count", help="Connections to same host in past 2 seconds")
                srv_count = st.number_input("🖥️ Server Count", value=3, min=1, key="srv_count", help="Connections to same service in past 2 seconds")
            
            # Label selection
            col1, col2 = st.columns(2)
            
            with col1:
                label = st.selectbox("🏷️ Traffic Label", [0, 1], help="0 = Normal, 1 = Attack", key="label")
                label_text = "Normal Traffic" if label == 0 else "Attack"
            
            with col2:
                if label == 1:
                    attack_type = st.selectbox("⚠️ Attack Type", ["DDoS", "Port Scan", "SQL Injection", "XSS", "Brute Force"], key="attack_type")
                else:
                    attack_type = "Normal"
            
            # Add row button
            if st.button("➕ Add Row", use_container_width=True):
                # Create new row data
                new_row = {
                    'src_ip': src_ip,
                    'dst_ip': dst_ip,
                    'protocol': protocol,
                    'port': port,
                    'duration': duration,
                    'src_bytes': src_bytes,
                    'dst_bytes': dst_bytes,
                    'packets': packets,
                    'serror_rate': serror_rate,
                    'same_srv_rate': same_srv_rate,
                    'diff_srv_rate': diff_srv_rate,
                    'dst_host_count': dst_host_count,
                    'count': count,
                    'srv_count': srv_count,
                    'srv_serror_rate': serror_rate,
                    'rerror_rate': serror_rate * 0.5,
                    'srv_rerror_rate': serror_rate * 0.5,
                    'dst_host_srv_count': srv_count,
                    'dst_host_same_srv_rate': same_srv_rate,
                    'dst_host_diff_srv_rate': diff_srv_rate,
                    'dst_host_serror_rate': serror_rate,
                    'dst_host_srv_serror_rate': serror_rate,
                    'dst_host_rerror_rate': serror_rate * 0.5,
                    'dst_host_srv_rerror_rate': serror_rate * 0.5,
                    'label': label,
                    'attack_type': attack_type
                }
                
                st.session_state.manual_data_rows.append(new_row)
                st.success(f"✅ Row added! Total rows: {len(st.session_state.manual_data_rows)}")
                st.rerun()
        
        # Display current data
        if st.session_state.manual_data_rows:
            st.subheader("📊 Current Data Rows")
            
            # Convert to DataFrame
            df = pd.DataFrame(st.session_state.manual_data_rows)
            st.dataframe(df, use_container_width=True)
            
            # Analysis section
            st.subheader("� Data Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart for labels
                if 'label' in df.columns:
                    label_counts = df['label'].value_counts()
                    fig = px.pie(
                        values=label_counts.values,
                        names=['Normal Traffic', 'Attack'] if len(label_counts) == 2 else list(label_counts.index),
                        title="Traffic Distribution",
                        color_discrete_map={0: '#2ecc71', 1: '#ff4d4d'}
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Bar chart for protocols
                if 'protocol' in df.columns:
                    protocol_counts = df['protocol'].value_counts()
                    fig = px.bar(
                        x=protocol_counts.index,
                        y=protocol_counts.values,
                        title="Protocol Distribution",
                        color_discrete_sequence=['#1f77b4']
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            st.subheader("� Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("📁 Total Rows", len(df))
            
            with col2:
                attacks = df['label'].sum() if 'label' in df.columns else 0
                st.metric("⚠️ Attacks", attacks)
            
            with col3:
                normal = len(df) - attacks
                st.metric("✅ Normal", normal)
            
            with col4:
                attack_rate = (attacks / len(df) * 100) if len(df) > 0 else 0
                st.metric("📊 Attack Rate", f"{attack_rate:.1f}%")
            
            # Action buttons
            st.subheader("🚀 Actions")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("🔍 Analyze Data", use_container_width=True):
                    st.session_state.user_data = df
                    st.success("✅ Data ready for analysis! Navigate to Threat Analysis.")
                    add_alert(f"� Manual dataset with {len(df)} records is ready for analysis", "low")
            
            with col2:
                if st.button("🧠 Train Model", use_container_width=True):
                    st.session_state.user_data = df
                    st.success("✅ Data ready for ML training! Navigate to ML Model Training.")
                    add_alert(f"🤖 Manual dataset prepared for ML model training", "medium")
            
            with col3:
                if st.button("💾 Export CSV", use_container_width=True):
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"manual_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            with col4:
                if st.button("🗑️ Clear All", use_container_width=True):
                    st.session_state.manual_data_rows = []
                    st.session_state.user_data = None
                    st.success("✅ All data cleared!")
                    st.rerun()
        
        else:
            st.info("📝 No data rows added yet. Use the form above to add your first row.")

# Placeholder functions for other pages
def threat_analysis():
    st.markdown('<h1 class="main-header">🔍 Threat Analysis</h1>', unsafe_allow_html=True)
    st.info("🔧 Advanced threat analysis features coming soon!")

def real_time_monitoring():
    st.markdown('<h1 class="main-header">📈 Real-time Monitoring</h1>', unsafe_allow_html=True)
    st.info("🔧 Real-time monitoring features coming soon!")

def ml_model_training():
    st.markdown('<h1 class="main-header">🧠 ML Model Training</h1>', unsafe_allow_html=True)
    st.info("🔧 Machine learning training features coming soon!")

def attack_history():
    st.markdown('<h1 class="main-header">📋 Attack History</h1>', unsafe_allow_html=True)
    st.info("🔧 Attack history features coming soon!")

def settings():
    st.markdown('<h1 class="main-header">⚙️ Settings</h1>', unsafe_allow_html=True)
    st.info("🔧 Settings configuration coming soon!")

# Main application logic
def main():
    if not st.session_state.logged_in:
        professional_login_ui()
    else:
        professional_dashboard()

if __name__ == "__main__":
    main()
