import streamlit as st
from onboarding import run_onboarding
from assistant import run_assistant

st.set_page_config(
    page_title="Absatively Bank",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .main { background-color: #F7F9FC; }
    .stApp { background-color: #F7F9FC; }

    .top-bar {
        background: linear-gradient(135deg, #1A3C8F 0%, #2563EB 100%);
        padding: 16px 32px;
        border-radius: 0;
        margin-bottom: 0;
    }

    .brand-name {
        color: white;
        font-size: 24px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .brand-sub {
        color: rgba(255,255,255,0.75);
        font-size: 12px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .badge-low {
        background: #E8F5E9;
        color: #2E7D32;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .badge-medium {
        background: #FFF8E1;
        color: #F57F17;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .badge-high {
        background: #FFF0F0;
        color: #C62828;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .step-active {
        color: #2563EB;
        font-weight: 600;
        font-size: 13px;
    }

    .step-done {
        color: #4CAF50;
        font-size: 13px;
    }

    .step-pending {
        color: #BDBDBD;
        font-size: 13px;
    }

    .info-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 24px;
        margin-bottom: 16px;
    }

    .section-heading {
        color: #1A3C8F;
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 16px;
    }

    .chat-user {
        background: #2563EB;
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 8px 0;
        max-width: 75%;
        margin-left: auto;
        font-size: 14px;
    }

    .chat-assistant {
        background: white;
        color: #1E293B;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 8px 0;
        max-width: 75%;
        border: 1px solid #E2E8F0;
        font-size: 14px;
    }

    .stButton > button {
        background-color: #2563EB;
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: 600;
        padding: 10px 24px;
        font-size: 14px;
        transition: background 0.2s;
    }

    .stButton > button:hover {
        background-color: #1A3C8F;
        color: white;
    }

    .block-container { padding-top: 0rem; }
    header[data-testid="stHeader"] { display: none; }
    footer { display: none; }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <div class="top-bar">
        <div class="brand-name">ABSATIVELY BANK</div>
        <div class="brand-sub">Digital Banking Platform &nbsp;|&nbsp; Graduate Innovation Project</div>
    </div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2 = st.tabs([
    "🏦  Customer Onboarding",
    "💬  Absatively Assistant"
])

with tab1:
    run_onboarding()

with tab2:
    run_assistant()