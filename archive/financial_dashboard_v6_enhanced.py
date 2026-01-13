import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import numpy as np
from io import BytesIO
import json
from sklearn.linear_model import LinearRegression

# Page configuration


# 🎨 Professional Color Palettes for Visibility
COLOR_PALETTES = {
    'Corporate Blue': {
        'name': 'Corporate Blue',
        'description': 'Professional blue theme for corporate environments',
        'bg': '#f5f7fa',
        'primary': '#2c3e50',
        'secondary': '#3498db',
        'success': '#27ae60',
        'warning': '#f39c12',
        'danger': '#e74c3c',
        'text': '#2c3e50',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'sidebar_bg': '#2c3e50'
    },
    'Modern Purple': {
        'name': 'Modern Purple',
        'description': 'Vibrant purple gradient for creative teams',
        'bg': '#f8f9fa',
        'primary': '#667eea',
        'secondary': '#764ba2',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'text': '#212529',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'sidebar_bg': '#5a67d8'
    },
    'Executive Dark': {
        'name': 'Executive Dark',
        'description': 'Elegant dark theme for executive dashboards',
        'bg': '#1a202c',
        'primary': '#4299e1',
        'secondary': '#9f7aea',
        'success': '#48bb78',
        'warning': '#ed8936',
        'danger': '#f56565',
        'text': '#e2e8f0',
        'card_bg': 'linear-gradient(135deg, #2d3748 0%, #1a202c 100%)',
        'sidebar_bg': '#2d3748'
    },
    'Nature Green': {
        'name': 'Nature Green',
        'description': 'Fresh green theme for sustainability focus',
        'bg': '#f0fdf4',
        'primary': '#059669',
        'secondary': '#10b981',
        'success': '#22c55e',
        'warning': '#f59e0b',
        'danger': '#ef4444',
        'text': '#064e3b',
        'card_bg': 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
        'sidebar_bg': '#047857'
    },
    'High Contrast': {
        'name': 'High Contrast',
        'description': 'Maximum contrast for accessibility',
        'bg': '#ffffff',
        'primary': '#000000',
        'secondary': '#1a1a1a',
        'success': '#006400',
        'warning': '#ff8c00',
        'danger': '#8b0000',
        'text': '#000000',
        'card_bg': 'linear-gradient(135deg, #000000 0%, #333333 100%)',
        'sidebar_bg': '#000000'
    }
}

# Initialize session state for theme
if 'color_theme' not in st.session_state:
    st.session_state.color_theme = 'Modern Purple'


USERS = {
    'admin': {'password': hashlib.sha256('admin123'.encode()).hexdigest(), 'role': 'admin'},
    'user1': {'password': hashlib.sha256('user123'.encode()).hexdigest(), 'role': 'viewer'},
    'user2': {'password': hashlib.sha256('user123'.encode()).hexdigest(), 'role': 'editor'},
}

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-red {
        background: linear-gradient(135deg, #ff6b6b 0%, #c92a2a 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-amber {
        background: linear-gradient(135deg, #ffd43b 0%, #f59f00 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-green {
        background: linear-gradient(135deg, #51cf66 0%, #2b8a3e 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; }
    .metric-value { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
    .metric-delta { font-size: 16px; }
    h1 { color: #667eea !important; }
    h2 { color: #764ba2 !important; }
    h3 { color: #667eea !important; }
    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #667eea 0%, #764ba2 100%); }
    div[data-testid="stSidebar"] * { color: white !important; }
    .user-guide-box {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Authentication functions
def login(username, password):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    if username in USERS and USERS[username]['password'] == password_hash:
        st.session_state.user = username
        st.session_state.role = USERS[username]['role']
        log_login(username)
        return True
    return False

def logout():
    st.session_state.user = None
    st.session_state.role = None

def log_login(username):
    st.session_state.login_history.append({
        'username': username,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'role': USERS[username]['role']
    })

def check_permission(required_role):
    if st.session_state.role == 'admin':
        return True
    if required_role == 'viewer' and st.session_state.role in ['viewer', 'editor', 'admin']:
        return True
    if required_role == 'editor' and st.session_state.role in ['editor', 'admin']:
        return True
    return False

# Helper functions
def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0 L"
    lakhs = abs(value)
    if lakhs >= 100:
        crores = lakhs / 100
        sign = "-" if value < 0 else ""
        return f"{sign}₹{crores:.2f} Cr"
    else:
        sign = "-" if value < 0 else ""
        return f"{sign}₹{lakhs:.2f} L"

def format_percentage(value):
    if pd.isna(value):
        return "0.0%"
    return f"{value:.1f}%"

def format_number(value):
    if pd.isna(value):
        return "0"
    return f"{value:,.0f}"

def get_rag_status(value, positive_is_good=True):
    if pd.isna(value):
        return "amber", "🟡"
    if positive_is_good:
        if value >= 5:
            return "green", "🟢"
        elif value >= -5:
            return "amber", "🟡"
        else:
            return "red", "🔴"
    else:
        if value <= -5:
            return "green", "🟢"
        elif value <= 5:
            return "amber", "🟡"
        else:
            return "red", "🔴"

def get_greeting():
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "🌅 Good Morning!"
    elif 12 <= hour < 17:
        return "☀️ Good Afternoon!"
    elif 17 <= hour < 21:
        return "🌙 Good Evening!"
    else:
        return "🌜 Good Night!"

def convert_datetime_columns(df):
    month_mapping = {
        datetime(2025, 4, 1): "Apr'25",
        datetime(2025, 5, 1): "May'25",
        datetime(2025, 6, 1): "Jun'25",
        datetime(2025, 7, 1): "Jul'25",
        datetime(2025, 8, 1): "Aug'25",
        datetime(2025, 9, 1): "Sep'25",
        datetime(2025, 10, 1): "Oct'25",
        datetime(2025, 11, 1): "Nov'25",
        datetime(2025, 12, 1): "Dec'25",
        datetime(2026, 1, 1): "Jan'26",
        datetime(2026, 2, 1): "Feb'26",
        datetime(2026, 3, 1): "Mar'26"
    }
    df_copy = df.copy()
    df_copy.columns = [month_mapping.get(col, col) if isinstance(col, datetime) else col for col in df_copy.columns]
    return df_copy

@st.cache_data(ttl=300)

mlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import numpy as np
from io import BytesIO
import json
from sklearn.linear_model import LinearRegression

# Page configuration
st.set_page_config(
    page_title="Taggd Financial Dashboard Pro",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with RAG indicators
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-red {
        background: linear-gradient(135deg, #ff6b6b 0%, #c92a2a 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-amber {
        background: linear-gradient(135deg, #ffd43b 0%, #f59f00 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-card-green {
        background: linear-gradient(135deg, #51cf66 0%, #2b8a3e 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
    }
    .metric-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; }
    .metric-value { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
    .metric-delta { font-size: 16px; }
    .rag-indicator {
        display: inline-block;
        width: 20px;
        height: 20px;
        border-radius: 50%;
        margin-left: 10px;
    }
    .rag-red { background-color: #c92a2a; }
    .rag-amber { background-color: #f59f00; }
    .rag-green { background-color: #2b8a3e; }
    h1 { color: #667eea !important; }
    h2 { color: #764ba2 !important; }
    h3 { color: #667eea !important; }
    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #667eea 0%, #764ba2 100%); }
    div[data-testid="stSidebar"] * { color: white !important; }
    .chatbot-container {
        background: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state for chat
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Format currency
def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0 L"
    lakhs = abs(value)
    if lakhs >= 100:
        crores = lakhs / 100
        sign = "-" if value < 0 else ""
        return f"{sign}₹{crores:.2f} Cr"
    else:
        sign = "-" if value < 0 else ""
        return f"{sign}₹{lakhs:.2f} L"

def format_percentage(value):
    if pd.isna(value):
        return "0.0%"
    return f"{value:.1f}%"

def format_number(value):
    if pd.isna(value):
        return "0"
    return f"{value:,.0f}"

# Get RAG status
def get_rag_status(value, positive_is_good=True):
    """Return RAG status based on value
    positive_is_good: True if positive values are good (revenue growth)
                      False if negative values are good (cost reduction)
    """
    if pd.isna(value):
        return "amber", "⚠️"
    
    if positive_is_good:
        if value >= 5:
            return "green", "🟢"
        elif value >= -5:
            return "amber", "🟡"
        else:
            return "red", "🔴"
    else:
        if value <= -5:
            return "green", "🟢"
        elif value <= 5:
            return "amber", "🟡"
        else:
            return "red", "🔴"

# Get greeting
def get_greeting():
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "🌅 Good Morning!"
    elif 12 <= hour < 17:
        return "☀️ Good Afternoon!"
    elif 17 <= hour < 21:
        return "🌙 Good Evening!"
    else:
        return "🌜 Good Night!"

# Convert datetime columns
def convert_datetime_columns(df):
    month_mapping = {
        datetime(2025, 4, 1): "Apr'25",
        datetime(2025, 5, 1): "May'25",
        datetime(2025, 6, 1): "Jun'25",
        datetime(2025, 7, 1): "Jul'25",
        datetime(2025, 8, 1): "Aug'25",
        datetime(2025, 9, 1): "Sep'25",
        datetime(2025, 10, 1): "Oct'25",
        datetime(2025, 11, 1): "Nov'25",
        datetime(2025, 12, 1): "Dec'25",
        datetime(2026, 1, 1): "Jan'26",
        datetime(2026, 2, 1): "Feb'26",
        datetime(2026, 3, 1): "Mar'26"
    }
    df_copy = df.copy()
    df_copy.columns = [month_mapping.get(col, col) if isinstance(col, datetime) else col for col in df_copy.columns]
    return df_copy

