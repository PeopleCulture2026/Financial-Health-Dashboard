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


# 🎨 10 Professional Color Palettes - Multi-color Themes
COLOR_PALETTES = {
    'Corporate Blue': {
        'name': 'Corporate Blue 🏢',
        'bg': '#f5f7fa',
        'primary': '#2c3e50',
        'secondary': '#3498db',
        'accent': '#e74c3c',
        'card_bg': 'linear-gradient(135deg, #3498db 0%, #2c3e50 100%)',
        'text': '#2c3e50',
        'success': '#27ae60',
        'warning': '#f39c12',
        'danger': '#e74c3c'
    },
    'Modern Purple': {
        'name': 'Modern Purple 💜',
        'bg': '#f8f9fa',
        'primary': '#667eea',
        'secondary': '#764ba2',
        'accent': '#f093fb',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'text': '#212529',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545'
    },
    'Executive Dark': {
        'name': 'Executive Dark 🌙',
        'bg': '#1a202c',
        'primary': '#4299e1',
        'secondary': '#2d3748',
        'accent': '#9f7aea',
        'card_bg': 'linear-gradient(135deg, #2d3748 0%, #1a202c 100%)',
        'text': '#e2e8f0',
        'success': '#48bb78',
        'warning': '#ed8936',
        'danger': '#f56565'
    },
    'Nature Green': {
        'name': 'Nature Green 🌿',
        'bg': '#f0fdf4',
        'primary': '#059669',
        'secondary': '#10b981',
        'accent': '#34d399',
        'card_bg': 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
        'text': '#064e3b',
        'success': '#22c55e',
        'warning': '#f59e0b',
        'danger': '#ef4444'
    },
    'High Contrast': {
        'name': 'High Contrast ⚡',
        'bg': '#ffffff',
        'primary': '#000000',
        'secondary': '#333333',
        'accent': '#666666',
        'card_bg': 'linear-gradient(135deg, #000000 0%, #333333 100%)',
        'text': '#000000',
        'success': '#006400',
        'warning': '#ff8c00',
        'danger': '#8b0000'
    },
    'Ocean Teal': {
        'name': 'Ocean Teal 🌊',
        'bg': '#e0f7fa',
        'primary': '#006064',
        'secondary': '#00838f',
        'accent': '#26c6da',
        'card_bg': 'linear-gradient(135deg, #00acc1 0%, #006064 100%)',
        'text': '#004d40',
        'success': '#00897b',
        'warning': '#ffa726',
        'danger': '#ef5350'
    },
    'Sunset Orange': {
        'name': 'Sunset Orange 🌅',
        'bg': '#fff3e0',
        'primary': '#e65100',
        'secondary': '#ff6f00',
        'accent': '#ffb74d',
        'card_bg': 'linear-gradient(135deg, #ff6f00 0%, #e65100 100%)',
        'text': '#bf360c',
        'success': '#66bb6a',
        'warning': '#ffa726',
        'danger': '#ef5350'
    },
    'Royal Purple': {
        'name': 'Royal Purple 👑',
        'bg': '#f3e5f5',
        'primary': '#4a148c',
        'secondary': '#6a1b9a',
        'accent': '#ab47bc',
        'card_bg': 'linear-gradient(135deg, #8e24aa 0%, #4a148c 100%)',
        'text': '#311b92',
        'success': '#66bb6a',
        'warning': '#ffb74d',
        'danger': '#ef5350'
    },
    'Crimson Red': {
        'name': 'Crimson Red 🔴',
        'bg': '#ffebee',
        'primary': '#b71c1c',
        'secondary': '#c62828',
        'accent': '#ef5350',
        'card_bg': 'linear-gradient(135deg, #e53935 0%, #b71c1c 100%)',
        'text': '#880e4f',
        'success': '#66bb6a',
        'warning': '#ffb74d',
        'danger': '#d32f2f'
    },
    'Cool Gray': {
        'name': 'Cool Gray 🌫️',
        'bg': '#f5f5f5',
        'primary': '#424242',
        'secondary': '#616161',
        'accent': '#9e9e9e',
        'card_bg': 'linear-gradient(135deg, #757575 0%, #424242 100%)',
        'text': '#212121',
        'success': '#66bb6a',
        'warning': '#ffb74d',
        'danger': '#ef5350'
    }
}

if 'color_theme' not in st.session_state:
    st.session_state.color_theme = 'Modern Purple'

# Page configuration
st.set_page_config(
    page_title="Taggd Financial Dashboard Pro",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# 🎨 Theme Selector in Sidebar
st.sidebar.markdown("## 🎨 Color Theme")
selected_theme = st.sidebar.selectbox(
    "Choose Your Palette",
    list(COLOR_PALETTES.keys()),
    format_func=lambda x: COLOR_PALETTES[x]['name'],
    key="theme_select"
)

if selected_theme != st.session_state.color_theme:
    st.session_state.color_theme = selected_theme
    st.rerun()

theme = COLOR_PALETTES[st.session_state.color_theme]

# Apply Theme CSS with Enhanced Mobile/Tablet Support
st.markdown(f"""
<style>
    /* Base Theme Colors */
    .main {{ 
        background-color: {theme['bg']}; 
    }}
    .stApp {{ 
        color: {theme['text']}; 
    }}
    
    /* Metric Value Colors */
    div[data-testid="stMetricValue"] {{
        color: {theme['primary']};
        font-weight: 600;
    }}
    
    /* KPI Cards */
    .metric-card {{
        background: {theme['card_bg']};
        padding: 20px;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
        transition: transform 0.2s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }}
    
    /* Headers */
    h1, h2, h3 {{
        color: {theme['text']};
    }}
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {{
        background-color: {theme['bg']};
    }}
    
    /* Button Styling */
    .stButton>button {{
        background-color: {theme['primary']};
        color: white;
        border: none;
        border-radius: 5px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
    }}
    
    .stButton>button:hover {{
        background-color: {theme['secondary']};
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }}
    
    /* Chart Containers */
    .js-plotly-plot {{
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    
    /* ========================================
       MOBILE RESPONSIVE (Phones < 768px)
       ======================================== */
    @media (max-width: 768px) {{
        /* Reduce padding */
        .main {{
            padding: 10px !important;
        }}
        
        .metric-card {{
            padding: 12px;
            margin-bottom: 10px;
        }}
        
        /* Smaller headings */
        h1 {{
            font-size: 1.5rem !important;
            line-height: 1.2;
        }}
        
        h2 {{
            font-size: 1.3rem !important;
            line-height: 1.3;
        }}
        
        h3 {{
            font-size: 1.1rem !important;
            line-height: 1.3;
        }}
        
        /* Metric values */
        div[data-testid="stMetricValue"] {{
            font-size: 1.2rem !important;
        }}
        
        div[data-testid="stMetricLabel"] {{
            font-size: 0.9rem !important;
        }}
        
        /* Buttons */
        .stButton>button {{
            width: 100%;
            padding: 12px 15px;
            font-size: 1rem;
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            width: 280px !important;
        }}
        
        /* Columns - Stack on mobile */
        .row-widget.stHorizontal {{
            flex-direction: column !important;
        }}
        
        /* Charts - Full width on mobile */
        .js-plotly-plot {{
            width: 100% !important;
            height: auto !important;
        }}
        
        /* Tables */
        .dataframe {{
            font-size: 0.85rem;
            overflow-x: auto;
        }}
        
        /* Hide sidebar by default on mobile */
        [data-testid="stSidebar"][aria-expanded="false"] {{
            margin-left: -280px;
        }}
    }}
    
    /* ========================================
       TABLET RESPONSIVE (768px - 1024px)
       ======================================== */
    @media (min-width: 769px) and (max-width: 1024px) {{
        /* Adjust padding for tablets */
        .main {{
            padding: 15px !important;
        }}
        
        .metric-card {{
            padding: 15px;
        }}
        
        /* Medium headings */
        h1 {{
            font-size: 1.8rem !important;
        }}
        
        h2 {{
            font-size: 1.5rem !important;
        }}
        
        h3 {{
            font-size: 1.2rem !important;
        }}
        
        /* Metric values */
        div[data-testid="stMetricValue"] {{
            font-size: 1.5rem !important;
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            width: 300px !important;
        }}
        
        /* 2-column layout on tablets */
        .row-widget.stHorizontal > div {{
            flex: 0 0 48%;
            margin: 1%;
        }}
    }}
    
    /* ========================================
       LANDSCAPE MODE (Mobile landscape)
       ======================================== */
    @media (max-width: 900px) and (orientation: landscape) {{
        .metric-card {{
            padding: 10px;
        }}
        
        h1 {{
            font-size: 1.3rem !important;
        }}
        
        h2 {{
            font-size: 1.1rem !important;
        }}
        
        /* Compact sidebar in landscape */
        [data-testid="stSidebar"] {{
            width: 250px !important;
        }}
    }}
    
    /* ========================================
       TOUCH DEVICE OPTIMIZATIONS
       ======================================== */
    @media (hover: none) and (pointer: coarse) {{
        /* Larger touch targets */
        .stButton>button {{
            min-height: 44px;
            min-width: 44px;
            padding: 12px 20px;
        }}
        
        /* Larger form inputs */
        .stSelectbox, .stMultiSelect, .stTextInput, .stNumberInput {{
            min-height: 44px;
        }}
        
        /* Better spacing for touch */
        .element-container {{
            margin-bottom: 15px;
        }}
        
        /* Remove hover effects on touch devices */
        .metric-card:hover {{
            transform: none;
        }}
        
        .stButton>button:hover {{
            transform: none;
        }}
    }}
    
    /* ========================================
       PRINT STYLES
       ======================================== */
    @media print {{
        [data-testid="stSidebar"] {{
            display: none !important;
        }}
        
        .metric-card {{
            page-break-inside: avoid;
        }}
        
        .js-plotly-plot {{
            page-break-inside: avoid;
        }}
    }}
    
    /* ========================================
       ACCESSIBILITY ENHANCEMENTS
       ======================================== */
    
    /* Focus visible for keyboard navigation */
    button:focus-visible,
    a:focus-visible,
    input:focus-visible,
    select:focus-visible {{
        outline: 3px solid {theme['accent']};
        outline-offset: 2px;
    }}
    
    /* Skip to main content link */
    .skip-link {{
        position: absolute;
        top: -40px;
        left: 0;
        background: {theme['primary']};
        color: white;
        padding: 8px;
        z-index: 100;
    }}
    
    .skip-link:focus {{
        top: 0;
    }}
    
    /* ========================================
       LOADING STATES
       ======================================== */
    .stSpinner > div {{
        border-color: {theme['primary']};
    }}
    
    /* ========================================
       SMOOTH TRANSITIONS
       ======================================== */
    * {{
        transition: background-color 0.3s ease, color 0.3s ease;
    }}
</style>
""", unsafe_allow_html=True)
    }}
    h1, h2, h3 {{
        color: {theme['text']};
    }}
    
    /* Mobile Responsive */
    @media (max-width: 768px) {{
        .metric-card {{ padding: 15px; }}
        h1 {{ font-size: 1.5rem !important; }}
    }}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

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

# Load data
@st.cache_data(ttl=300)
def load_data(uploaded_file=None):
    try:
        if uploaded_file is not None:
            file_path = uploaded_file
        else:
            file_path = '/home/user/uploaded_files/New Dashboard Data - V1.xlsx'
        
        sheets = {}
        xl = pd.ExcelFile(file_path)
        
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            df = convert_datetime_columns(df)
            sheets[sheet_name] = df
        
        return sheets
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

# Transform to long format
def transform_to_long(df, value_name='Value'):
    month_cols = [col for col in df.columns if "'" in str(col) and 'Total' not in str(col)]
    id_cols = ['Project', 'Region', 'FH', 'PH']
    existing_id_cols = [col for col in id_cols if col in df.columns]
    
    df_long = df.melt(
        id_vars=existing_id_cols,
        value_vars=month_cols,
        var_name='Month',
        value_name=value_name
    )
    return df_long

# Get quarter
def get_quarter(month):
    month_mapping = {
        "Apr'25": "Q1", "May'25": "Q1", "Jun'25": "Q1",
        "Jul'25": "Q2", "Aug'25": "Q2", "Sep'25": "Q2",
        "Oct'25": "Q3", "Nov'25": "Q3", "Dec'25": "Q3",
        "Jan'26": "Q4", "Feb'26": "Q4", "Mar'26": "Q4"
    }
    return month_mapping.get(month, "Q1")

# Calculate CM%
def calculate_cm_percentage(revenue, cm):
    if pd.isna(revenue) or pd.isna(cm) or revenue == 0:
        return 0
    return (cm / revenue) * 100

# Calculate forecast accuracy
def calculate_forecast_accuracy(forecast, actual):
    if pd.isna(forecast) or pd.isna(actual) or forecast == 0:
        return 0
    accuracy = 100 - abs((forecast - actual) / forecast * 100)
    return max(0, accuracy)  # Ensure non-negative

# Forecast revenue using linear regression
def forecast_future_values(historical_values, periods_ahead=3):
    """Forecast future values using linear regression"""
    if len(historical_values) < 3:
        return [historical_values[-1]] * periods_ahead if len(historical_values) > 0 else [0] * periods_ahead
    
    X = np.array(range(len(historical_values))).reshape(-1, 1)
    y = np.array(historical_values)
    
    model = LinearRegression()
    model.fit(X, y)
    
    future_X = np.array(range(len(historical_values), len(historical_values) + periods_ahead)).reshape(-1, 1)
    forecasted = model.predict(future_X)
    
    return forecasted.tolist()

# Simple chatbot
def answer_question(question, df):
    """Simple rule-based chatbot for answering data questions"""
    question_lower = question.lower()
    
    try:
        if 'total revenue' in question_lower or 'revenue total' in question_lower:
            total_rev = df['Taggd Rev Budget'].sum()
            return f"Total Revenue (Budget): {format_currency(total_rev)}"
        
        elif 'cm%' in question_lower or 'margin' in question_lower:
            rev = df['Taggd Rev Budget'].sum()
            cm = df['Taggd CM Budget'].sum()
            cm_pct = calculate_cm_percentage(rev, cm)
            return f"Overall CM%: {format_percentage(cm_pct)}"
        
        elif 'project' in question_lower and 'top' in question_lower:
            top_projects = df.groupby('Project')['Taggd Rev Budget'].sum().nlargest(5)
            result = "Top 5 Projects by Revenue:\\n"
            for project, revenue in top_projects.items():
                result += f"- {project}: {format_currency(revenue)}\\n"
            return result
        
        elif 'headcount' in question_lower:
            actual_hc = df['Actual Headcount'].mean()
            return f"Average Headcount: {format_number(actual_hc)}"
        
        elif 'unbilled' in question_lower:
            unbilled = df['Taggd Unbilled'].sum()
            return f"Total Unbilled: {format_currency(unbilled)}"
        
        elif 'pending' in question_lower:
            pending = df['Taggd Pending Payment'].sum()
            return f"Total Pending Payment: {format_currency(pending)}"
        
        elif 'dso' in question_lower or 'collection' in question_lower:
            dso = df['Taggd DSO Collection'].mean()
            return f"Average DSO: {format_number(dso)} days"
        
        else:
            return "I can help you with questions about: total revenue, CM%, top projects, headcount, unbilled amounts, pending payments, and DSO. Please ask a specific question!"
    
    except Exception as e:
        return f"Sorry, I couldn't process that question. Error: {str(e)}"

# Main app
def main():
    # Header
    st.markdown(f"# 💼 Taggd Financial Dashboard Pro")
    st.markdown(f"### {get_greeting()} Advanced Financial Analytics & Insights")
    
    # Mobile/Tablet Friendly Banner
    st.markdown(f"""
    <div style="background: {theme['card_bg']}; padding: 15px; border-radius: 10px; margin-bottom: 20px; color: white;">
        <p style="margin: 0; font-size: 0.9rem;">
            <strong>📱 Mobile & Tablet Optimized</strong> | 
            🎨 <strong>{st.session_state.color_theme}</strong> Theme Active | 
            📊 <strong>10 Color Palettes Available</strong>
        </p>
        <p style="margin: 5px 0 0 0; font-size: 0.85rem; opacity: 0.9;">
            💡 Tip: Swipe left to access filters • Pinch to zoom charts • Rotate for landscape view
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Sidebar
    st.sidebar.markdown("## 📤 Data Upload")
    uploaded_file = st.sidebar.file_uploader(
        "Upload Excel File",
        type=['xlsx', 'xls'],
        help="Upload a new Excel file with the same structure"
    )
    
    if uploaded_file is not None:
        temp_path = f"/tmp/{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        sheets = load_data(temp_path)
        st.sidebar.success("✅ File uploaded successfully!")
    else:
        sheets = load_data()
    
    if sheets is None:
        st.error("Failed to load data. Please upload a valid Excel file.")
        return
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🎯 Filters")
    
    first_sheet = list(sheets.values())[0]
    
    # Period filter
    period = st.sidebar.selectbox(
        "📅 Period View",
        ['Monthly', 'Quarterly', 'YTD', 'Annual'],
        index=0
    )
    
    month_cols = [col for col in first_sheet.columns if "'" in str(col) and 'Total' not in str(col)]
    month_order = ["Apr'25", "May'25", "Jun'25", "Jul'25", "Aug'25", "Sep'25", 
                   "Oct'25", "Nov'25", "Dec'25", "Jan'26", "Feb'26", "Mar'26"]
    
    selected_month = None
    selected_quarter = None
    selected_months = []
    
    if period == 'Monthly':
        selected_month = st.sidebar.selectbox("📆 Select Month", month_order, index=len(month_order)-1)
        selected_months = [selected_month]
    elif period == 'Quarterly':
        quarter_options = ['Q1', 'Q2', 'Q3', 'Q4']
        selected_quarter = st.sidebar.selectbox("📊 Select Quarter", quarter_options, index=3)
        quarter_months = {
            'Q1': ["Apr'25", "May'25", "Jun'25"],
            'Q2': ["Jul'25", "Aug'25", "Sep'25"],
            'Q3': ["Oct'25", "Nov'25", "Dec'25"],
            'Q4': ["Jan'26", "Feb'26", "Mar'26"]
        }
        selected_months = quarter_months[selected_quarter]
    elif period == 'YTD':
        ytd_month = st.sidebar.selectbox("📆 YTD till Month", month_order, index=len(month_order)-1)
        ytd_idx = month_order.index(ytd_month)
        selected_months = month_order[:ytd_idx+1]
    else:
        selected_months = month_order
    
    # Dimension filters
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔍 Dimension Filters")
    
    regions = ['All'] + sorted([str(x) for x in first_sheet['Region'].unique() if pd.notna(x)])
    selected_region = st.sidebar.selectbox("🌍 Region", regions)
    
    ph_list = ['All'] + sorted([str(x) for x in first_sheet['PH'].unique() if pd.notna(x)])
    selected_ph = st.sidebar.selectbox("👤 Practice Head", ph_list)
    
    fh_list = ['All'] + sorted([str(x) for x in first_sheet['FH'].unique() if pd.notna(x)])
    selected_fh = st.sidebar.selectbox("💼 Function Head", fh_list)
    
    projects = ['All'] + sorted([str(x) for x in first_sheet['Project'].unique() if pd.notna(x)])
    selected_project = st.sidebar.selectbox("🏗️ Project", projects)
    
    # Top N Projects filter
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Top N Projects")
    top_n = st.sidebar.slider("Number of Top Projects", min_value=3, max_value=20, value=5, step=1)
    
    # Process data
    try:
        data_dict = {}
        
        for sheet_name, df in sheets.items():
            df_long = transform_to_long(df, value_name=sheet_name)
            data_dict[sheet_name] = df_long
        
        # Merge all data
        df = data_dict['Taggd Rev Budget']
        for sheet_name, df_long in data_dict.items():
            if sheet_name != 'Taggd Rev Budget':
                df = df.merge(df_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
        
        df = df.fillna(0)
        df['Quarter'] = df['Month'].apply(get_quarter)
        
        # Convert numeric columns
        numeric_cols = [col for col in df.columns if col not in ['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter']]
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Apply filters
        df_filtered = df.copy()
        
        if selected_region != 'All':
            df_filtered = df_filtered[df_filtered['Region'].astype(str) == selected_region]
        if selected_ph != 'All':
            df_filtered = df_filtered[df_filtered['PH'].astype(str) == selected_ph]
        if selected_fh != 'All':
            df_filtered = df_filtered[df_filtered['FH'].astype(str) == selected_fh]
        if selected_project != 'All':
            df_filtered = df_filtered[df_filtered['Project'].astype(str) == selected_project]
        
        df_filtered = df_filtered[df_filtered['Month'].isin(selected_months)]
        
        if len(df_filtered) == 0:
            st.warning("⚠️ No data available for selected filters.")
            return
        
        # Calculate metrics (CORRECTED based on user input)
        rev_budget = df_filtered['Taggd Rev Budget'].sum()
        rev_forecast = df_filtered['Taggd Rev Forecast'].sum() if 'Taggd Rev Forecast' in df_filtered.columns else 0
        rev_actual = df_filtered[' Taggd Rev Actual'].sum() if ' Taggd Rev Actual' in df_filtered.columns else 0
        
        cm_budget = df_filtered['Taggd CM Budget'].sum()
        cm_forecast = df_filtered['Taggd Forecast CM'].sum() if 'Taggd Forecast CM' in df_filtered.columns else 0
        cm_actual = df_filtered['Taggd CM Actual'].sum() if 'Taggd CM Actual' in df_filtered.columns else 0
        
        # CM% calculations
        cm_pct_budget = calculate_cm_percentage(rev_budget, cm_budget)
        cm_pct_forecast = calculate_cm_percentage(rev_forecast, cm_forecast)
        cm_pct_actual = calculate_cm_percentage(rev_actual, cm_actual)
        
        # CORRECTED: Revenue Productivity Actual (from sheet)
        rev_prod_actual = df_filtered['Revenue Productivity Actual'].mean() if 'Revenue Productivity Actual' in df_filtered.columns else 0
        rev_prod_target = df_filtered['Rev Target Productivity'].mean() if 'Rev Target Productivity' in df_filtered.columns else 0
        
        # CORRECTED: Taggd Productivity = Taggd Productivity Joiner (NOT Taggd Source)
        taggd_productivity = df_filtered['Taggd Productivity Joiner'].mean() if 'Taggd Productivity Joiner' in df_filtered.columns else 0
        
        # CORRECTED: Taggd Source (separate from productivity)
        taggd_source = df_filtered['Taggd Source'].mean() if 'Taggd Source' in df_filtered.columns else 0
        taggd_source_pct = taggd_source * 100  # Convert to percentage
        taggd_source_variance = taggd_source_pct - 100
        
        # Financial metrics
        unbilled = df_filtered['Taggd Unbilled'].sum() if 'Taggd Unbilled' in df_filtered.columns else 0
        pending_payment = df_filtered['Taggd Pending Payment'].sum() if 'Taggd Pending Payment' in df_filtered.columns else 0
        
        # CORRECTED: DSO Collection means Taggd Collection Rev
        rev_collection = df_filtered['Taggd DSO Collection'].sum() if 'Taggd DSO Collection' in df_filtered.columns else 0
        
        # NEW: Average Monthly Metrics
        num_months = len(selected_months)
        avg_monthly_pending = pending_payment / num_months if num_months > 0 else 0
        avg_monthly_unbilled = unbilled / num_months if num_months > 0 else 0
        avg_monthly_collection = rev_collection / num_months if num_months > 0 else 0
        
        # NEW: Unbilled %
        unbilled_pct = (unbilled / rev_actual * 100) if rev_actual != 0 else 0
        
        # NEW: Forecast Accuracy
        forecast_accuracy_rev = calculate_forecast_accuracy(rev_forecast, rev_actual)
        forecast_accuracy_cm = calculate_forecast_accuracy(cm_forecast, cm_actual)
        
        # CORRECTED: Headcount from actual sheets
        actual_hc = df_filtered['Actual Headcount'].mean() if 'Actual Headcount' in df_filtered.columns else 0
        approved_hc = df_filtered['Approved Headcount'].mean() if 'Approved Headcount' in df_filtered.columns else 0
        hc_variance = actual_hc - approved_hc
        hc_variance_pct = (hc_variance / approved_hc * 100) if approved_hc != 0 else 0
        
        # Display KPIs with RAG indicators
        st.markdown("## 📊 Key Performance Indicators")
        
        # Row 1: Revenue & CM metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            rev_var = rev_actual - rev_budget
            rev_var_pct = (rev_var / rev_budget * 100) if rev_budget != 0 else 0
            rag_status, rag_symbol = get_rag_status(rev_var_pct, positive_is_good=True)
            card_class = f"metric-card-{rag_status}" if rev_var_pct < 0 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">💰 Revenue (Actual) {rag_symbol}</div>
                <div class="metric-value">{format_currency(rev_actual)}</div>
                <div class="metric-delta">Budget: {format_currency(rev_budget)} ({rev_var_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            cm_var = cm_pct_actual - cm_pct_budget
            rag_status, rag_symbol = get_rag_status(cm_var, positive_is_good=True)
            card_class = f"metric-card-{rag_status}" if cm_var < 0 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">📊 CM% (Actual) {rag_symbol}</div>
                <div class="metric-value">{format_percentage(cm_pct_actual)}</div>
                <div class="metric-delta">Budget: {format_percentage(cm_pct_budget)} ({cm_var:+.1f}pp)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">🎯 Forecast Accuracy (Rev)</div>
                <div class="metric-value">{format_percentage(forecast_accuracy_rev)}</div>
                <div class="metric-delta">Forecast: {format_currency(rev_forecast)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📈 Forecast Accuracy (CM)</div>
                <div class="metric-value">{format_percentage(forecast_accuracy_cm)}</div>
                <div class="metric-delta">Forecast CM%: {format_percentage(cm_pct_forecast)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Row 2: Productivity metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            prod_var = rev_prod_actual - rev_prod_target
            prod_var_pct = (prod_var / rev_prod_target * 100) if rev_prod_target != 0 else 0
            rag_status, rag_symbol = get_rag_status(prod_var_pct, positive_is_good=True)
            card_class = f"metric-card-{rag_status}" if prod_var_pct < 0 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">⚡ Revenue Productivity {rag_symbol}</div>
                <div class="metric-value">₹{format_number(rev_prod_actual)}</div>
                <div class="metric-delta">Target: ₹{format_number(rev_prod_target)} ({prod_var_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">👥 Taggd Productivity</div>
                <div class="metric-value">{taggd_productivity:.2f}</div>
                <div class="metric-delta">Per Resource</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            rag_status, rag_symbol = get_rag_status(taggd_source_variance, positive_is_good=True)
            card_class = f"metric-card-{rag_status}" if taggd_source_variance < 0 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">📌 Taggd Source {rag_symbol}</div>
                <div class="metric-value">{format_percentage(taggd_source_pct)}</div>
                <div class="metric-delta">Target: 100% ({taggd_source_variance:+.1f}pp)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            rag_status, rag_symbol = get_rag_status(hc_variance_pct, positive_is_good=False)
            card_class = f"metric-card-{rag_status}" if abs(hc_variance_pct) > 5 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">👷 Headcount {rag_symbol}</div>
                <div class="metric-value">{format_number(actual_hc)}</div>
                <div class="metric-delta">Approved: {format_number(approved_hc)} ({hc_variance_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Row 3: Financial Health & Averages
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            rag_status, rag_symbol = get_rag_status(unbilled_pct, positive_is_good=False)
            card_class = f"metric-card-{rag_status}" if unbilled_pct > 10 else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-title">📋 Unbilled {rag_symbol}</div>
                <div class="metric-value">{format_currency(unbilled)}</div>
                <div class="metric-delta">Unbilled %: {format_percentage(unbilled_pct)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">💵 Pending Payment</div>
                <div class="metric-value">{format_currency(pending_payment)}</div>
                <div class="metric-delta">Avg/Month: {format_currency(avg_monthly_pending)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">💰 Revenue Collection</div>
                <div class="metric-value">{format_currency(rev_collection)}</div>
                <div class="metric-delta">Avg/Month: {format_currency(avg_monthly_collection)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📊 Avg Monthly Unbilled</div>
                <div class="metric-value">{format_currency(avg_monthly_unbilled)}</div>
                <div class="metric-delta">Per Month</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Prepare monthly data
        monthly_data = df_filtered.groupby('Month').agg({
            'Taggd Rev Budget': 'sum',
            'Taggd Rev Forecast': 'sum',
            ' Taggd Rev Actual': 'sum',
            'Taggd CM Budget': 'sum',
            'Taggd Forecast CM': 'sum',
            'Taggd CM Actual': 'sum',
            'Revenue Productivity Actual': 'mean',
            'Rev Target Productivity': 'mean',
            'Taggd Unbilled': 'sum',
            'Taggd Pending Payment': 'sum',
            'Taggd DSO Collection': 'sum',
            'Actual Headcount': 'mean',
            'Approved Headcount': 'mean',
            'Taggd Productivity Joiner': 'mean',
            'Taggd Source': 'mean'
        }).reset_index()
        
        monthly_data['Month_Order'] = monthly_data['Month'].apply(lambda x: month_order.index(x) if x in month_order else 999)
        monthly_data = monthly_data.sort_values('Month_Order')
        
        monthly_data['CM%_Budget'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Budget'], row['Taggd CM Budget']), axis=1)
        monthly_data['CM%_Forecast'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Forecast'], row['Taggd Forecast CM']), axis=1)
        monthly_data['CM%_Actual'] = monthly_data.apply(lambda row: calculate_cm_percentage(row[' Taggd Rev Actual'], row['Taggd CM Actual']), axis=1)
        monthly_data['Taggd Source %'] = monthly_data['Taggd Source'] * 100
        
        # NEW: Forecasting Section
        st.markdown("## 🔮 AI-Powered Forecasting & Predictions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Revenue Forecast (Next 3 Months)")
            historical_rev_actual = monthly_data[' Taggd Rev Actual'].tolist()
            forecasted_rev = forecast_future_values(historical_rev_actual, periods_ahead=3)
            
            # Calculate productivity speed for achieving target
            current_productivity = rev_prod_actual
            target_productivity = rev_prod_target
            productivity_gap = target_productivity - current_productivity
            productivity_speed = (current_productivity / target_productivity * 100) if target_productivity != 0 else 0
            
            fig_forecast_rev = go.Figure()
            fig_forecast_rev.add_trace(go.Scatter(
                x=monthly_data['Month'], 
                y=historical_rev_actual,
                mode='lines+markers',
                name='Historical Actual',
                line=dict(color='#667eea', width=3)
            ))
            future_months = ["Apr'26", "May'26", "Jun'26"]
            fig_forecast_rev.add_trace(go.Scatter(
                x=future_months,
                y=forecasted_rev,
                mode='lines+markers',
                name='Forecasted',
                line=dict(color='#f093fb', width=3, dash='dash')
            ))
            fig_forecast_rev.update_layout(height=350, hovermode='x unified')
            st.plotly_chart(fig_forecast_rev, use_container_width=True)
            
            st.info(f"🎯 **Productivity Speed**: {productivity_speed:.1f}% of target achieved. Gap: ₹{format_number(abs(productivity_gap))} per person.")
        
        with col2:
            st.markdown("### 📊 CM Forecast (Next 3 Months)")
            historical_cm_actual = monthly_data['Taggd CM Actual'].tolist()
            forecasted_cm = forecast_future_values(historical_cm_actual, periods_ahead=3)
            
            # Calculate months to achieve target
            if productivity_gap > 0 and current_productivity > 0:
                monthly_improvement_rate = productivity_gap / 12  # Assume linear improvement over year
                months_to_target = productivity_gap / monthly_improvement_rate if monthly_improvement_rate > 0 else float('inf')
                months_to_target = min(months_to_target, 24)  # Cap at 24 months
            else:
                months_to_target = 0
            
            fig_forecast_cm = go.Figure()
            fig_forecast_cm.add_trace(go.Scatter(
                x=monthly_data['Month'],
                y=historical_cm_actual,
                mode='lines+markers',
                name='Historical Actual',
                line=dict(color='#764ba2', width=3)
            ))
            fig_forecast_cm.add_trace(go.Scatter(
                x=future_months,
                y=forecasted_cm,
                mode='lines+markers',
                name='Forecasted',
                line=dict(color='#f5576c', width=3, dash='dash')
            ))
            fig_forecast_cm.update_layout(height=350, hovermode='x unified')
            st.plotly_chart(fig_forecast_cm, use_container_width=True)
            
            if months_to_target > 0 and months_to_target < 24:
                st.info(f"⏱️ **Time to Target**: Estimated {months_to_target:.1f} months to achieve productivity target at current pace.")
            elif months_to_target == 0:
                st.success("🎉 **Target Achieved**: Current productivity meets or exceeds target!")
            else:
                st.warning("⚠️ **Target Gap**: Significant gap exists. Consider strategy review.")
        
        st.markdown("---")
        
        # Charts Section
        st.markdown("## 📈 Analytics & Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 💰 Revenue: Budget vs Forecast vs Actual")
            fig1 = go.Figure()
            fig1.add_trace(go.Bar(name='Budget', x=monthly_data['Month'], y=monthly_data['Taggd Rev Budget'], marker_color='#667eea'))
            fig1.add_trace(go.Bar(name='Forecast', x=monthly_data['Month'], y=monthly_data['Taggd Rev Forecast'], marker_color='#764ba2'))
            fig1.add_trace(go.Bar(name='Actual', x=monthly_data['Month'], y=monthly_data[' Taggd Rev Actual'], marker_color='#f093fb'))
            fig1.update_layout(barmode='group', height=400, hovermode='x unified', showlegend=True)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            st.markdown("### 📊 CM%: Budget vs Forecast vs Actual")
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(name='Budget', x=monthly_data['Month'], y=monthly_data['CM%_Budget'], mode='lines+markers', line=dict(color='#667eea', width=3)))
            fig2.add_trace(go.Scatter(name='Forecast', x=monthly_data['Month'], y=monthly_data['CM%_Forecast'], mode='lines+markers', line=dict(color='#764ba2', width=3)))
            fig2.add_trace(go.Scatter(name='Actual', x=monthly_data['Month'], y=monthly_data['CM%_Actual'], mode='lines+markers', line=dict(color='#f093fb', width=3)))
            fig2.update_layout(height=400, hovermode='x unified', yaxis_title='CM%', showlegend=True)
            st.plotly_chart(fig2, use_container_width=True)
        
        # NEW: Top N Projects Section
        st.markdown(f"## 🏆 Top {top_n} Projects by Revenue")
        
        top_projects_df = df_filtered.groupby('Project').agg({
            'Taggd Rev Budget': 'sum',
            'Taggd Rev Forecast': 'sum',
            ' Taggd Rev Actual': 'sum',
            'Taggd CM Actual': 'sum'
        }).reset_index()
        
        top_projects_df['CM%'] = top_projects_df.apply(
            lambda row: calculate_cm_percentage(row[' Taggd Rev Actual'], row['Taggd CM Actual']), 
            axis=1
        )
        
        top_projects_df = top_projects_df.nlargest(top_n, ' Taggd Rev Actual')
        
        fig_top_projects = go.Figure()
        fig_top_projects.add_trace(go.Bar(
            x=top_projects_df['Project'],
            y=top_projects_df[' Taggd Rev Actual'],
            name='Actual Revenue',
            marker_color='#667eea',
            text=top_projects_df[' Taggd Rev Actual'].apply(lambda x: format_currency(x)),
            textposition='outside'
        ))
        fig_top_projects.update_layout(
            height=400,
            xaxis_title="Project",
            yaxis_title="Revenue (₹L)",
            hovermode='x unified'
        )
        st.plotly_chart(fig_top_projects, use_container_width=True)
        
        # Display top projects table
        st.dataframe(
            top_projects_df[['Project', ' Taggd Rev Actual', 'Taggd CM Actual', 'CM%']].rename(columns={
                ' Taggd Rev Actual': 'Revenue Actual',
                'Taggd CM Actual': 'CM Actual'
            }),
            use_container_width=True
        )
        
        st.markdown("---")
        
        # NEW: KPI Calculator
        st.markdown("## 🧮 KPI Calculator")
        st.markdown("Calculate custom KPIs based on your inputs")
        
        calc_col1, calc_col2, calc_col3 = st.columns(3)
        
        with calc_col1:
            calc_revenue = st.number_input("Revenue (₹L)", min_value=0.0, value=1000.0, step=100.0)
            calc_cm = st.number_input("Contribution Margin (₹L)", min_value=0.0, value=500.0, step=50.0)
            calc_headcount = st.number_input("Headcount", min_value=1, value=50, step=1)
        
        with calc_col2:
            calc_unbilled = st.number_input("Unbilled (₹L)", min_value=0.0, value=100.0, step=10.0)
            calc_pending = st.number_input("Pending Payment (₹L)", min_value=0.0, value=50.0, step=10.0)
            calc_days = st.number_input("Days in Period", min_value=1, value=30, step=1)
        
        with calc_col3:
            # Calculate metrics
            calc_cm_pct = calculate_cm_percentage(calc_revenue, calc_cm)
            calc_productivity = (calc_revenue / calc_headcount) if calc_headcount > 0 else 0
            calc_unbilled_pct = (calc_unbilled / calc_revenue * 100) if calc_revenue > 0 else 0
            calc_dso = (calc_pending / calc_revenue * calc_days) if calc_revenue > 0 else 0
            
            st.metric("CM%", f"{calc_cm_pct:.1f}%")
            st.metric("Revenue Productivity", f"₹{calc_productivity:,.0f}")
            st.metric("Unbilled %", f"{calc_unbilled_pct:.1f}%")
            st.metric("DSO (days)", f"{calc_dso:.0f}")
        
        st.markdown("---")
        
        # NEW: Chatbot Section
        st.markdown("## 💬 AI Assistant - Ask Questions About Your Data")
        
        chat_col1, chat_col2 = st.columns([2, 1])
        
        with chat_col1:
            st.markdown("### 💭 Text Chat")
            user_question = st.text_input("Ask a question about your financial data:", 
                                         placeholder="e.g., What is the total revenue? or Show me top projects")
            
            if st.button("🚀 Ask"):
                if user_question:
                    answer = answer_question(user_question, df_filtered)
                    st.session_state.chat_history.append({"question": user_question, "answer": answer})
            
            # Display chat history
            if st.session_state.chat_history:
                st.markdown("#### Chat History")
                for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):  # Show last 5
                    with st.expander(f"Q: {chat['question']}", expanded=(i==0)):
                        st.write(f"**A:** {chat['answer']}")
        
        with chat_col2:
            st.markdown("### 🎤 Voice Assistant")
            st.info("🎙️ **Voice Q&A Feature**\n\nTo use voice-based Q&A:\n1. Click 'Start Recording'\n2. Speak your question\n3. Get instant answers\n\n*Note: Voice recognition requires browser microphone permissions*")
            
            if st.button("🎤 Start Voice Recording"):
                st.warning("Voice recording feature requires Streamlit component integration. In production, use Web Speech API or third-party services like Google Cloud Speech-to-Text.")
        
        st.markdown("---")
        
        # Data Table
        st.markdown("## 📋 Detailed Data Table")
        
        display_df = monthly_data[['Month', 'Taggd Rev Budget', 'Taggd Rev Forecast', ' Taggd Rev Actual', 
                                   'CM%_Budget', 'CM%_Forecast', 'CM%_Actual', 
                                   'Revenue Productivity Actual', 'Rev Target Productivity',
                                   'Actual Headcount', 'Approved Headcount',
                                   'Taggd Unbilled', 'Taggd Pending Payment', 'Taggd DSO Collection',
                                   'Taggd Productivity Joiner', 'Taggd Source %']].copy()
        
        display_df.columns = ['Month', 'Rev Budget', 'Rev Forecast', 'Rev Actual', 
                             'CM% Budget', 'CM% Forecast', 'CM% Actual',
                             'Prod Actual', 'Prod Target',
                             'HC Actual', 'HC Approved',
                             'Unbilled', 'Pending', 'Collection',
                             'Taggd Prod', 'Taggd Source %']
        
        st.dataframe(display_df, use_container_width=True, height=400)
        
        csv = display_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export to CSV",
            data=csv,
            file_name=f"taggd_financial_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
        
    except Exception as e:
        st.error(f"Error processing data: {str(e)}")
        import traceback
        st.code(traceback.format_exc())

if __name__ == "__main__":
    main()
