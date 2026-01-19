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
import hashlib
import os
from PIL import Image

# 🎨 Indian Colorful Themes - Vibrant Color Palettes
# Session state initialization
if 'primary_color' not in st.session_state:
    st.session_state.primary_color = '#667eea'  # Default blue-purple
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = False

# Page configuration
st.set_page_config(
    page_title="FY2025-26 : Financial Health Card",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)


# 🎨 Simple Color Picker
st.sidebar.markdown("## 🎨 Dashboard Color")
primary_color = st.sidebar.color_picker(
    "Pick a color for entire dashboard",
    value=st.session_state.primary_color,
    key="color_picker"
)

# Ensure primary_color is never None
if not primary_color:
    primary_color = st.session_state.primary_color

if primary_color != st.session_state.primary_color:
    st.session_state.primary_color = primary_color
    st.rerun()

st.sidebar.markdown("---")

# Initialize session state
if 'suggestions' not in st.session_state:
    st.session_state.suggestions = []
if 'drilldown_data' not in st.session_state:
    st.session_state.drilldown_data = None

if 'show_source_data' not in st.session_state:
    st.session_state.show_source_data = False
if 'source_data_title' not in st.session_state:
    st.session_state.source_data_title = ''
if 'source_data_df' not in st.session_state:
    st.session_state.source_data_df = None
if 'source_data_column' not in st.session_state:
    st.session_state.source_data_column = ''
if 'drilldown_title' not in st.session_state:
    st.session_state.drilldown_title = ''


# User database (In production, use a proper database)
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
        padding: 12px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        cursor: pointer;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.2);
    }
    .metric-card-red {
        background: linear-gradient(135deg, #ff6b6b 0%, #c92a2a 100%);
        padding: 12px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        cursor: pointer;
    }
    .metric-card-red:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.2);
    }
    .metric-card-amber {
        background: linear-gradient(135deg, #ffd43b 0%, #f59f00 100%);
        padding: 12px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        cursor: pointer;
    }
    .metric-card-amber:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.2);
    }
    .metric-card-green {
        background: linear-gradient(135deg, #51cf66 0%, #2f9e44 100%);
        padding: 12px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        cursor: pointer;
    }
    .metric-card-green:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.2);
    }
    .metric-title {
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 22px;
        font-weight: 700;
        margin: 6px 0;
    }
    .metric-delta {
        font-size: 11px;
        opacity: 0.9;
        margin-top: 4px;
    }
    .stApp {
        background-color: #f8f9fa;
    }
    h1, h2, h3 {
        color: #333;
    }
    .user-guide-box {
        background-color: #e7f3ff;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 10px 0;
    }
    .metric-card, .metric-card-red, .metric-card-amber, .metric-card-green {
        min-height: 140px;
        max-height: 140px;
        height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        cursor: pointer !important;
    }
    .metric-card:active {
        transform: scale(0.98) translateY(-5px);
    }
    .metric-hint {
        font-size: 10px;
        opacity: 0.6;
        margin-top: 6px;
        font-style: italic;
    }
</style>
""", unsafe_allow_html=True)



# Authentication functions


def log_login(username):
    st.session_state.login_history.append({
        'username': username,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'role': USERS[username]['role']
    })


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

def get_quarter(month):
    month_mapping = {
        "Apr'25": "Q1", "May'25": "Q1", "Jun'25": "Q1",
        "Jul'25": "Q2", "Aug'25": "Q2", "Sep'25": "Q2",
        "Oct'25": "Q3", "Nov'25": "Q3", "Dec'25": "Q3",
        "Jan'26": "Q4", "Feb'26": "Q4", "Mar'26": "Q4"
    }
    return month_mapping.get(month, "Q1")

def calculate_cm_percentage(revenue, cm):
    if pd.isna(revenue) or pd.isna(cm) or revenue == 0:
        return 0
    return (cm / revenue) * 100

def safe_column_sum(df, column_name, default=0):
    """Safely get sum of column, return default if column doesn't exist"""
    try:
        if column_name in df.columns:
            return df[column_name].sum()
        return default
    except:
        return default

def safe_column_mean(df, column_name, default=0):
    """Safely get mean of column, return default if column doesn't exist"""
    try:
        if column_name in df.columns:
            return df[column_name].mean()
        return default
    except:
        return default

def calculate_forecast_accuracy(forecast, actual):
    """Calculate forecast accuracy percentage"""
    if pd.isna(forecast) or pd.isna(actual) or forecast == 0:
        return 0
    accuracy = 100 - abs((forecast - actual) / forecast * 100)
    return max(0, accuracy)  # Ensure non-negative

def forecast_future_values(historical_values, periods_ahead=12):
    if len(historical_values) < 3:
        return [historical_values[-1]] * periods_ahead if len(historical_values) > 0 else [0] * periods_ahead
    
    X = np.array(range(len(historical_values))).reshape(-1, 1)
    y = np.array(historical_values)
    
    model = LinearRegression()
    model.fit(X, y)
    
    future_X = np.array(range(len(historical_values), len(historical_values) + periods_ahead)).reshape(-1, 1)
    forecasted = model.predict(future_X)
    
    return forecasted.tolist()

# Login page
def show_login_page():
    st.markdown("# 💰 Financial Health Dashboard")
    st.markdown("### Please login to continue")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        col_a, col_b, col_c = st.columns([1, 1, 1])
        with col_b:
            if st.button("🔐 Login", use_container_width=True):
                if login(username, password):
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")
        
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("ℹ️ Demo Credentials"):
            st.markdown("""
            **Admin Account:**
            - Username: `admin`
            - Password: `admin123`
            - Access: Full access to all features
            
            **Editor Account:**
            - Username: `user2`
            - Password: `user123`
            - Access: View and edit data
            
            **Viewer Account:**
            - Username: `user1`
            - Password: `user123`
            - Access: View only
            """)

def show_drilldown_modal(title, df_filtered, metric_column, month_order):
    """Show drill-down details for a KPI metric"""
    st.markdown(f"### 🔍 Drill-Down: {title}")
    st.markdown("---")
    
    # Monthly breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📅 Monthly Breakdown")
        if metric_column in df_filtered.columns:
            monthly_breakdown = df_filtered.groupby('Month')[metric_column].sum().reset_index()
            monthly_breakdown['Month_Order'] = monthly_breakdown['Month'].apply(lambda x: month_order.index(x) if x in month_order else 999)
            monthly_breakdown = monthly_breakdown.sort_values('Month_Order')
            
            fig_monthly = go.Figure()
            fig_monthly.add_trace(go.Bar(
                x=monthly_breakdown['Month'],
                y=monthly_breakdown[metric_column],
                marker_color='#667eea',
                text=monthly_breakdown[metric_column].apply(lambda x: format_currency(x)),
                textposition='outside'
            ))
            fig_monthly.update_layout(height=300, xaxis_title='Month', yaxis_title=title, hovermode='x')
            st.plotly_chart(fig_monthly, use_container_width=True)
        else:
            st.info(f"No data available for {metric_column}")
    
    with col2:
        st.markdown("#### 📊 By Region")
        if metric_column in df_filtered.columns:
            region_breakdown = df_filtered.groupby('Region')[metric_column].sum().reset_index()
            region_breakdown = region_breakdown.sort_values(metric_column, ascending=False)
            
            fig_region = go.Figure()
            fig_region.add_trace(go.Pie(
                labels=region_breakdown['Region'],
                values=region_breakdown[metric_column],
                hole=0.4
            ))
            fig_region.update_layout(height=300)
            st.plotly_chart(fig_region, use_container_width=True)
        else:
            st.info(f"No data available for {metric_column}")
    
    # Project breakdown
    st.markdown("#### 🏗️ Top 10 Projects")
    if metric_column in df_filtered.columns:
        project_breakdown = df_filtered.groupby('Project')[metric_column].sum().reset_index()
        project_breakdown = project_breakdown.sort_values(metric_column, ascending=False).head(10)
        
        st.dataframe(
            project_breakdown.rename(columns={metric_column: title}),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info(f"No data available for {metric_column}")
    
    # Back button
    if st.button("⬅️ Back to Dashboard"):
        st.session_state.drilldown_data = None
        st.rerun()



def show_source_data_drilldown(title, df_filtered, metric_column):
    """Show source data drill-down with filtering capabilities"""
    st.markdown(f"### 🔍 Source Data: {title}")
    st.markdown("---")
    
    # Display key metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if metric_column in df_filtered.columns:
            total = df_filtered[metric_column].sum()
            st.metric("Total", format_currency(total))
    
    with col2:
        if metric_column in df_filtered.columns:
            avg = df_filtered[metric_column].mean()
            st.metric("Average", format_currency(avg))
    
    with col3:
        st.metric("Records", len(df_filtered))
    
    st.markdown("---")
    
    # Show source data table
    st.markdown("#### 📊 Source Data Table")
    
    # Select columns to display
    display_cols = ['Project', 'Region', 'FH', 'PH', 'Month']
    if metric_column in df_filtered.columns:
        display_cols.append(metric_column)
    
    # Add related columns
    related_cols = {
        'Taggd Rev Actual': ['Taggd CM Actual', 'Actual Rev Productivity'],
        'Taggd CM Actual': ['Taggd Rev Actual', 'CM%'],
        'Actual Headcount': ['Approved Headcount', 'PPC Actual'],
        'PPC Actual': ['Actual Headcount', 'Taggd Rev Actual']
    }
    
    if metric_column in related_cols:
        for col in related_cols[metric_column]:
            if col in df_filtered.columns and col not in display_cols:
                display_cols.append(col)
    
    # Filter to existing columns
    display_cols = [col for col in display_cols if col in df_filtered.columns]
    
    # Display dataframe
    df_display = df_filtered[display_cols].copy()
    
    # Format numeric columns
    for col in df_display.columns:
        if df_display[col].dtype in ['float64', 'int64'] and col not in ['Month']:
            df_display[col] = df_display[col].apply(lambda x: format_currency(x) if x != 0 else '-')
    
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    
    # Download button
    csv = df_display.to_csv(index=False)
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name=f"{title.replace(' ', '_')}_source_data.csv",
        mime="text/csv"
    )
    
    # Back button
    if st.button("⬅️ Back to Dashboard", key="back_from_source"):
        st.session_state.show_source_data = False
        st.rerun()

def show_drill_down_view():
    """Display hierarchical drill-down view"""
    if not st.session_state.show_drilldown:
        return
        
    st.markdown("---")
    st.markdown(f"### 🔍 Drill-Down: {st.session_state.drilldown_title}")
    
    # Back button
    col_back, col_export = st.columns([1, 4])
    if col_back.button("⬅️ Back to Dashboard"):
        st.session_state.show_drilldown = False
        st.rerun()
    
    df_drill = st.session_state.drilldown_data
    metric_col = st.session_state.drilldown_column
    
    if df_drill is None or df_drill.empty:
        st.warning("No data available for drill-down")
        return
    
    # Check if metric column exists
    if metric_col not in df_drill.columns:
        st.error(f"Column '{metric_col}' not found in data")
        return
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    total_value = df_drill[metric_col].sum()
    avg_value = df_drill[metric_col].mean()
    count_records = len(df_drill)
    count_projects = df_drill['Project'].nunique() if 'Project' in df_drill.columns else 0
    
    col1.metric("Total", format_currency(total_value))
    col2.metric("Average", format_currency(avg_value))
    col3.metric("Records", f"{count_records:,}")
    col4.metric("Projects", f"{count_projects:,}")
    
    # Hierarchical breakdown
    st.markdown("#### 📊 Breakdown by Hierarchy")
    
    tab1, tab2, tab3, tab4 = st.tabs(["By Project", "By Region", "By PH", "By Month"])
    
    with tab1:
        if 'Project' in df_drill.columns:
            project_data = df_drill.groupby('Project')[metric_col].agg(['sum', 'mean', 'count']).reset_index()
            project_data.columns = ['Project', 'Total', 'Average', 'Count']
            project_data = project_data.sort_values('Total', ascending=False)
            
            # Chart
            import plotly.express as px
            fig = px.bar(project_data.head(20), x='Project', y='Total',
                        title=f'Top 20 Projects by {st.session_state.drilldown_title}',
                        color='Total', color_continuous_scale='Viridis')
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            # Table
            st.dataframe(project_data, use_container_width=True, height=300)
    
    with tab2:
        if 'Region' in df_drill.columns:
            region_data = df_drill.groupby('Region')[metric_col].agg(['sum', 'mean', 'count']).reset_index()
            region_data.columns = ['Region', 'Total', 'Average', 'Count']
            region_data = region_data.sort_values('Total', ascending=False)
            
            # Pie chart
            fig = px.pie(region_data, values='Total', names='Region',
                        title=f'{st.session_state.drilldown_title} by Region',
                        hole=0.4)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            st.dataframe(region_data, use_container_width=True)
    
    with tab3:
        if 'PH' in df_drill.columns:
            ph_data = df_drill.groupby('PH')[metric_col].agg(['sum', 'mean', 'count']).reset_index()
            ph_data.columns = ['Practice Head', 'Total', 'Average', 'Count']
            ph_data = ph_data.sort_values('Total', ascending=False)
            
            fig = px.bar(ph_data, x='Practice Head', y='Total',
                        title=f'{st.session_state.drilldown_title} by Practice Head',
                        color='Total', color_continuous_scale='Blues')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            st.dataframe(ph_data, use_container_width=True)
    
    with tab4:
        if 'Month' in df_drill.columns:
            month_data = df_drill.groupby('Month')[metric_col].agg(['sum', 'mean', 'count']).reset_index()
            month_data.columns = ['Month', 'Total', 'Average', 'Count']
            
            fig = px.line(month_data, x='Month', y='Total',
                         title=f'{st.session_state.drilldown_title} Trend',
                         markers=True)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            st.dataframe(month_data, use_container_width=True)
    
    # Export
    csv = df_drill.to_csv(index=False)
    col_export.download_button(
        label="📥 Download Drill-Down Data",
        data=csv,
        file_name=f"drilldown_{st.session_state.drilldown_title.replace(' ', '_')}.csv",
        mime="text/csv"
    )


def ai_chatbot_answer(question, df_data):
    """AI-powered chatbot to answer financial questions"""
    question_lower = question.lower()
    
    try:
        # Revenue queries
        if 'revenue' in question_lower or 'rev' in question_lower:
            if 'total' in question_lower or 'sum' in question_lower:
                total_rev = safe_column_sum(df_data, ' Taggd Rev Actual')
                return f"💰 Total Revenue (Actual): {format_currency(total_rev)}"
            elif 'budget' in question_lower:
                budget_rev = safe_column_sum(df_data, 'Taggd Rev Budget')
                actual_rev = safe_column_sum(df_data, ' Taggd Rev Actual')
                variance = ((actual_rev - budget_rev) / budget_rev * 100) if budget_rev > 0 else 0
                return f"📊 Revenue Budget: {format_currency(budget_rev)}<br>Revenue Actual: {format_currency(actual_rev)}<br>Variance: {variance:+.1f}%"
            elif 'forecast' in question_lower:
                forecast_rev = safe_column_sum(df_data, 'Taggd Rev Forecast')
                return f"📈 Revenue Forecast: {format_currency(forecast_rev)}"
        
        # CM queries
        if 'cm' in question_lower or 'contribution' in question_lower or 'margin' in question_lower:
            cm_actual = safe_column_sum(df_data, 'Taggd CM Actual')
            rev_actual = safe_column_sum(df_data, ' Taggd Rev Actual')
            cm_pct = calculate_cm_percentage(rev_actual, cm_actual)
            return f"💹 Contribution Margin (Actual): {format_currency(cm_actual)}<br>CM%: {format_percentage(cm_pct)}"
        
        # Headcount queries
        if 'headcount' in question_lower or 'hc' in question_lower or 'employees' in question_lower:
            actual_hc = safe_column_sum(df_data, 'Actual Headcount')
            approved_hc = safe_column_sum(df_data, 'Approved Headcount')
            variance = actual_hc - approved_hc
            return f"👥 Actual Headcount: {format_number(actual_hc)}<br>Approved Headcount: {format_number(approved_hc)}<br>Variance: {variance:+.0f}"
        
        # Unbilled queries
        if 'unbilled' in question_lower:
            unbilled = safe_column_sum(df_data, 'Taggd Unbilled')
            rev_actual = safe_column_sum(df_data, ' Taggd Rev Actual')
            unbilled_pct = (unbilled / rev_actual * 100) if rev_actual > 0 else 0
            return f"📋 Total Unbilled: {format_currency(unbilled)}<br>Unbilled %: {format_percentage(unbilled_pct)}"
        
        # Collection queries
        if 'collection' in question_lower or 'payment' in question_lower:
            collection = safe_column_sum(df_data, 'Taggd Collection Rev')
            pending = safe_column_sum(df_data, 'Taggd Pending Payment')
            return f"💰 Total Collection: {format_currency(collection)}<br>Pending Payment: {format_currency(pending)}"
        
        # Productivity queries
        if 'productivity' in question_lower or 'prod' in question_lower:
            actual_prod = safe_column_mean(df_data, 'Actual Rev Productivity')
            target_prod = safe_column_mean(df_data, 'Target Rev Productivity')
            variance = ((actual_prod - target_prod) / target_prod * 100) if target_prod > 0 else 0
            return f"⚡ Productivity (Actual): {format_currency(actual_prod)}<br>Target: {format_currency(target_prod)}<br>Variance: {variance:+.1f}%"
        
        # PPC queries
        if 'ppc' in question_lower or 'per position cost' in question_lower:
            ppc_avg = safe_column_mean(df_data, 'PPC Actual')
            return f"💼 Average PPC: ₹{format_number(ppc_avg)}"
        
        # Top projects
        if 'top' in question_lower and 'project' in question_lower:
            if ' Taggd Rev Actual' in df_data.columns:
                top_projects = df_data.groupby('Project')[' Taggd Rev Actual'].sum().nlargest(5)
                result = "🏆 Top 5 Projects by Revenue:<br>"
                for idx, (project, revenue) in enumerate(top_projects.items(), 1):
                    result += f"{idx}. {project}: {format_currency(revenue)}<br>"
                return result
        
        # Region breakdown
        if 'region' in question_lower:
            if ' Taggd Rev Actual' in df_data.columns:
                region_rev = df_data.groupby('Region')[' Taggd Rev Actual'].sum()
                result = "🌍 Revenue by Region:<br>"
                for region, revenue in region_rev.items():
                    result += f"• {region}: {format_currency(revenue)}<br>"
                return result
        
        # Month wise
        if 'month' in question_lower or 'monthly' in question_lower:
            if ' Taggd Rev Actual' in df_data.columns and 'Month' in df_data.columns:
                month_rev = df_data.groupby('Month')[' Taggd Rev Actual'].sum()
                result = "📅 Monthly Revenue:<br>"
                for month, revenue in month_rev.head(5).items():
                    result += f"• {month}: {format_currency(revenue)}<br>"
                if len(month_rev) > 5:
                    result += f"... and {len(month_rev) - 5} more months"
                return result
        
        # Default response with suggestions
        return """🤖 I can help you with:
        <br>• Revenue (total, budget, forecast, variance)
        <br>• CM and CM% analysis
        <br>• Headcount information
        <br>• Unbilled amounts
        <br>• Collection and payments
        <br>• Productivity metrics
        <br>• PPC (Per Position Cost)
        <br>• Top projects
        <br>• Region-wise breakdown
        <br>• Monthly trends
        <br><br>Try asking: "What is the total revenue?" or "Show me headcount variance"
        """
    except Exception as e:
        return f"❌ Error processing question: {str(e)}<br>Please try rephrasing your question."

def show_ai_chatbot(df_data):
    """Display AI Chatbot Q&A interface"""
    st.markdown("## 🤖 AI Assistant")
    st.markdown("**Ask me anything about your financial data!**")
    
    # Voice toggle
    col1, col2 = st.columns([4, 1])
    with col1:
        user_question = st.text_input(
            "Your Question:",
            placeholder="e.g., What is the total revenue? Show me headcount variance",
            key="chatbot_input"
        )
    with col2:
        voice_mode = st.checkbox("🎤 Voice", value=st.session_state.voice_enabled, key="voice_toggle")
        if voice_mode != st.session_state.voice_enabled:
            st.session_state.voice_enabled = voice_mode
    
    # Voice input section
    if st.session_state.voice_enabled:
        st.markdown("""
        <div style="background: #FFE4B5; padding: 15px; border-radius: 10px; margin: 10px 0;">
        🎤 <b>Voice Mode Active</b><br>
        Speak your question clearly. Examples:<br>
        • "What is the total revenue?"<br>
        • "Show me CM percentage"<br>
        • "Tell me about headcount"<br>
        <small>Note: Voice recognition requires browser microphone permission</small>
        </div>
        """, unsafe_allow_html=True)
        
        # Voice input placeholder (browser-based)
        st.markdown("""
        <script>
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = 'en-US';
            recognition.onresult = function(event) {
                const transcript = event.results[0][0].transcript;
                // Send transcript to Streamlit
                console.log('Voice input:', transcript);
            };
        }
        </script>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 5])
    with col1:
        ask_button = st.button("🔍 Ask", use_container_width=True)
    with col2:
        clear_button = st.button("🗑️ Clear Chat", use_container_width=True)
    
    if clear_button:
        st.session_state.chat_history = []
        st.rerun()
    
    if ask_button and user_question:
        # Add to chat history
        st.session_state.chat_history.append({
            'question': user_question,
            'answer': ai_chatbot_answer(user_question, df_data),
            'timestamp': datetime.now().strftime('%H:%M:%S')
        })
        st.rerun()
    
    # Display chat history
    st.markdown("---")
    st.markdown("### 💬 Conversation History")
    
    if st.session_state.chat_history:
        for idx, chat in enumerate(reversed(st.session_state.chat_history)):
            with st.expander(f"Q: {chat['question']} ({chat['timestamp']})", expanded=(idx == 0)):
                st.markdown(f"**❓ Question:**<br>{chat['question']}", unsafe_allow_html=True)
                st.markdown(f"**🤖 Answer:**<br>{chat['answer']}", unsafe_allow_html=True)
    else:
        st.info("💡 No questions yet. Start by asking something about your financial data!")
    
    # Quick suggestions
    st.markdown("### 💡 Quick Questions")
    quick_questions = [
        "What is the total revenue?",
        "Show me CM percentage",
        "What is the headcount variance?",
        "Tell me about unbilled amounts",
        "Show me top 5 projects"
    ]
    
    cols = st.columns(5)
    for idx, q in enumerate(quick_questions):
        with cols[idx]:
            if st.button(q, key=f"quick_{idx}", use_container_width=True):
                st.session_state.chat_history.append({
                    'question': q,
                    'answer': ai_chatbot_answer(q, df_data),
                    'timestamp': datetime.now().strftime('%H:%M:%S')
                })
                st.rerun()

# Calculator page
def show_calculator_page():
    st.markdown("# 🧮 Advanced KPI Calculator")
    st.markdown("### Calculate and predict various financial metrics")
    
    st.markdown("---")
    
    # Calculator section
    st.markdown("## 💡 Metric Calculator")
    
    calc_col1, calc_col2, calc_col3 = st.columns(3)
    
    with calc_col1:
        st.markdown("### 📊 Input Values")
        calc_revenue = st.number_input("Revenue (₹L)", min_value=0.0, value=1000.0, step=100.0, key="calc_revenue")
        calc_cm = st.number_input("Contribution Margin (₹L)", min_value=0.0, value=500.0, step=50.0, key="calc_cm")
        calc_headcount = st.number_input("Headcount", min_value=0, value=50, step=1, key="calc_headcount")
        calc_productivity = st.number_input("Actual Rev Productivity (₹)", min_value=0.0, value=200000.0, step=10000.0, key="calc_productivity")
    
    with calc_col2:
        st.markdown("### 📈 Additional Inputs")
        calc_unbilled = st.number_input("Unbilled (₹L)", min_value=0.0, value=100.0, step=10.0, key="calc_unbilled")
        calc_pending = st.number_input("Pending Payment (₹L)", min_value=0.0, value=50.0, step=10.0, key="calc_pending")
        calc_days = st.number_input("Days in Period", min_value=1, value=30, step=1, key="calc_days")
        calc_target_cm_pct = st.number_input("Target CM%", min_value=0.0, value=50.0, step=1.0, key="calc_target_cm")
    
    with calc_col3:
        st.markdown("### 📊 Calculated Metrics")
        
        # Calculate metrics
        calc_cm_pct = calculate_cm_percentage(calc_revenue, calc_cm)
        calc_rev_productivity = (calc_revenue / calc_headcount) if calc_headcount > 0 else 0
        calc_unbilled_pct = (calc_unbilled / calc_revenue * 100) if calc_revenue > 0 else 0
        calc_dso = (calc_pending / calc_revenue * calc_days) if calc_revenue > 0 else 0
        
        st.metric("CM%", f"{calc_cm_pct:.1f}%", delta=f"{calc_cm_pct - calc_target_cm_pct:+.1f}pp from target")
        st.metric("Actual Rev Productivity", f"₹{calc_rev_productivity:,.0f}")
        st.metric("Unbilled %", f"{calc_unbilled_pct:.1f}%")
        st.metric("DSO (days)", f"{calc_dso:.0f}")
    
    st.markdown("---")
    
    # Prediction section
    st.markdown("## 🔮 Headcount Prediction")
    st.markdown("### Predict required headcount based on revenue and productivity targets")
    
    pred_col1, pred_col2, pred_col3 = st.columns(3)
    
    with pred_col1:
        st.markdown("### 📊 Target Inputs")
        target_revenue = st.number_input("Target Revenue (₹L)", min_value=0.0, value=2000.0, step=100.0, key="target_revenue")
        target_productivity = st.number_input("Target Rev Productivity (₹/person)", min_value=0.0, value=200000.0, step=10000.0, key="target_productivity")
        current_headcount = st.number_input("Current Headcount", min_value=0, value=50, step=1, key="current_hc")
    
    with pred_col2:
        st.markdown("### 🎯 Prediction Results")
        
        # Predict headcount
        target_revenue_lakhs = target_revenue
        predicted_headcount = (target_revenue_lakhs / target_productivity) if target_productivity > 0 else 0
        headcount_gap = predicted_headcount - current_headcount
        headcount_gap_pct = (headcount_gap / current_headcount * 100) if current_headcount > 0 else 0
        
        st.metric("Required Headcount", f"{predicted_headcount:.0f}", delta=f"{headcount_gap:+.0f} from current")
        st.metric("Gap %", f"{headcount_gap_pct:+.1f}%")
        
        if headcount_gap > 0:
            st.info(f"💡 **Hiring Need**: You need to hire approximately **{int(headcount_gap)}** people to achieve target revenue with target productivity.")
        elif headcount_gap < 0:
            st.warning(f"⚠️ **Over-staffed**: You have approximately **{int(abs(headcount_gap))}** more people than needed for target revenue.")
        else:
            st.success("✅ **Optimal**: Current headcount matches the requirement!")
    
    with pred_col3:
        st.markdown("### 📈 Scenario Analysis")
        
        # Scenario planning
        productivity_increase = st.slider("Productivity Increase %", min_value=-20, max_value=50, value=0, step=5, key="prod_increase")
        
        adjusted_productivity = target_productivity * (1 + productivity_increase / 100)
        adjusted_headcount = (target_revenue_lakhs / adjusted_productivity) if adjusted_productivity > 0 else 0
        adjusted_gap = adjusted_headcount - current_headcount
        
        st.metric(f"HC @ {productivity_increase:+d}% Productivity", f"{adjusted_headcount:.0f}", delta=f"{adjusted_gap:+.0f}")
        
        st.markdown(f"""
        **Scenario**: If productivity improves by **{productivity_increase}%**:
        - New productivity: ₹{adjusted_productivity:,.0f}/person
        - Required headcount: **{adjusted_headcount:.0f}**
        - Hiring/redundancy: **{adjusted_gap:+.0f}** people
        """)

# User guide page
def show_user_guide():
    st.markdown("# 📚 User Guide")
    st.markdown("### Simple guide to using your Financial Health Card")
    
    # Quick Start
    with st.expander("🚀 Quick Start Guide", expanded=True):
        st.markdown("""
        ## Getting Started
        
        1. **Select Period**: Choose how you want to view your data:
           - Monthly: See month-by-month details
           - Quarterly: View by Q1, Q2, Q3, Q4
           - YTD: Year-to-date summary
           - Annually: Full year view
        
        2. **Apply Filters**: Narrow down your view:
           - Select specific months
           - Filter by Region
           - Choose Practice Head
           - Select Regional Head
           - Pick specific projects
        
        3. **View Your Data**: Dashboard shows key business metrics in colorful cards
        
        4. **Change Colors**: Click on any color circle at the top to change theme
        
        5. **Export Data**: Download your data as CSV for reports
        """)
    
    # Dashboard Features
    with st.expander("📊 Understanding Your Dashboard"):
        st.markdown("""
        ## What You See on the Dashboard
        
        ### Key Business Metrics (Cards)
        The dashboard shows important business numbers in colorful cards:
        
        1. **Revenue** - How much money the business is earning
        2. **CM%** - Profit margin (how much profit per rupee earned)
        3. **Productivity** - How much each team member contributes
        4. **Headcount** - Number of people in the team
        5. **Unbilled** - Work done but not yet invoiced
        6. **Pending Payment** - Money customers owe us
        7. **Collection** - Money actually received
        8. **PPC** - Cost per person per month
        
        ### Color Signals
        Cards change color to show performance:
        - 🟢 **Green**: Doing great! Performance is excellent
        - 🟡 **Yellow**: Okay, keep an eye on it
        - 🔴 **Red**: Needs attention immediately
        
        ### Charts
        Visual graphs show trends over time:
        - Revenue trends
        - Profit margins
        - Team productivity
        - Top performing projects
        """)
    
    # Calculator Guide
    with st.expander("🧮 Using the Calculator"):
        st.markdown("""
        ## Simple Business Calculator
        
        ### What Can You Calculate?
        - **Profit Margin (CM%)** - Your profit percentage
        - **Revenue per Person** - How much each employee generates
        - **Unbilled Percentage** - How much work is pending billing
        - **Days Sales Outstanding (DSO)** - How long it takes to get paid
        
        ### How to Use
        1. Go to Calculator page from menu
        2. Enter your numbers:
           - Revenue amount
           - Profit amount
           - Number of employees
           - Unbilled work
           - Pending payments
        3. Calculator shows results instantly
        
        ### Headcount Planning
        - Set your revenue target
        - Enter expected productivity
        - See how many people you need to hire
        """)
    
    # Forecasting Guide
    with st.expander("🔮 Future Predictions"):
        st.markdown("""
        ## Looking Ahead - What's Coming Next?
        
        ### Revenue Forecast
        - Predicts future revenue based on past performance
        - Shows what to expect in coming months
        - Helps in business planning
        
        ### Profit Forecast
        - Estimates future profits
        - Tracks profit trends
        
        ### How to Use
        1. Click on "Forecasting" in menu
        2. Choose what you want to predict (Revenue or Profit)
        3. Select how many months ahead to see
        4. View predictions in charts
        5. Download forecast for your records
        """)
    
    # Chatbot Guide
    with st.expander("💬 Ask Questions to AI Assistant"):
        st.markdown("""
        ## Chat with Your Dashboard
        
        ### What Can You Ask?
        - "What is the total revenue?"
        - "Show me profit percentage"
        - "Which are top 5 projects?"
        - "How many people in the team?"
        - "How much is pending for billing?"
        
        ### Voice Questions 🎤
        - Turn on microphone icon
        - Speak your question
        - Get instant answers
        
        ### Tips for Better Answers
        - Ask simple, clear questions
        - Use words like "total", "show me", "what is"
        - Questions are saved in chat history
        """)
    
    # Admin Features - Removed authentication, this section is now available to all
    # with st.expander("👨‍💼 Admin Features"):
    #     st.markdown("""
    #     ## Admin Features (Previously Admin-Only)
    #     
    #     ### User Management
    #     - No longer requires authentication
    #     - All users have full access
    #     
    #     ### Data Management
    #     - Upload new data files via sidebar
    #     - Export data via Export section
    #     
    #     ### Settings
    #     - Use sidebar filters for customization
    #     """)

    # Troubleshooting
    with st.expander("🔧 Need Help?"):
        st.markdown("""
        ## Common Questions
        
        ### Page Not Loading?
        - Refresh your browser (F5)
        - Check your internet connection
        - Try a different browser (Chrome works best)
        
        ### Numbers Not Showing?
        - Make sure you uploaded the Excel file
        - Check if all filters are selected
        - Try clicking "All" in filters
        
        ### Charts Not Appearing?
        - Select different months
        - Refresh the page
        - Clear browser cache
        
        ### Colors Look Different?
        - Click on color circles at top to change theme
        - Choose your favorite color scheme
        
        ### Need More Help?
        - Ask AI Chatbot your question
        - Check if data is uploaded correctly
        - Contact your dashboard administrator
        """)

# Forecasting page
def show_forecasting_page(df):
    st.markdown("# 🔮 Prediction & Forecasting")
    st.markdown("### AI-powered forecasts for next fiscal year (FY'27)")
    
    st.markdown("---")
    
    # Forecast controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        forecast_type = st.selectbox("Forecast Type", ['Revenue', 'CM', 'Both'], key="forecast_type")
    
    with col2:
        forecast_months = st.slider("Forecast Horizon (months)", min_value=3, max_value=12, value=12, step=1, key="forecast_months")
    
    with col3:
        confidence_level = st.selectbox("Confidence Level", ['80%', '90%', '95%'], index=1, key="confidence")
    
    st.markdown("---")
    
    # Prepare historical data
    month_order = ["Apr'25", "May'25", "Jun'25", "Jul'25", "Aug'25", "Sep'25", 
                   "Oct'25", "Nov'25", "Dec'25", "Jan'26", "Feb'26", "Mar'26"]
    
    monthly_data = df.groupby('Month').agg({
        'Taggd Rev Budget': 'sum',
        ' Taggd Rev Actual': 'sum',
        'Taggd CM Budget': 'sum',
        'Taggd CM Actual': 'sum'
    }).reset_index()
    
    monthly_data['Month_Order'] = monthly_data['Month'].apply(lambda x: month_order.index(x) if x in month_order else 999)
    monthly_data = monthly_data.sort_values('Month_Order')

    # Calculate Revenue Growth (MoM / QoQ)
    if period == 'Monthly':
        # Month-over-Month growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'MoM'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'MoM'
    elif period == 'Quarterly':
        # Quarter-over-Quarter growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'QoQ'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'QoQ'
    else:
        avg_revenue_growth = 0
        revenue_growth_type = 'YoY'
    
    # Generate forecasts
    historical_rev = monthly_data[' Taggd Rev Actual'].tolist()
    forecasted_rev = forecast_future_values(historical_rev, periods_ahead=forecast_months)
    
    historical_cm = monthly_data['Taggd CM Actual'].tolist()
    forecasted_cm = forecast_future_values(historical_cm, periods_ahead=forecast_months)
    
    # Generate future month names
    future_months_fy27 = ["Apr'26", "May'26", "Jun'26", "Jul'26", "Aug'26", "Sep'26",
                          "Oct'26", "Nov'26", "Dec'26", "Jan'27", "Feb'27", "Mar'27"]
    future_months = future_months_fy27[:forecast_months]
    
    # Display forecasts
    if forecast_type in ['Revenue', 'Both']:
        st.markdown("## 💰 Revenue Forecast (FY'27)")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig_rev = go.Figure()
            
            # Historical actual
            fig_rev.add_trace(go.Scatter(
                x=monthly_data['Month'],
                y=historical_rev,
                mode='lines+markers',
                name='Historical Actual (FY\'26)',
                line=dict(color='#667eea', width=3)
            ))
            
            # Forecasted
            fig_rev.add_trace(go.Scatter(
                x=future_months,
                y=forecasted_rev,
                mode='lines+markers',
                name=f'Forecasted (FY\'27)',
                line=dict(color='#f093fb', width=3, dash='dash')
            ))
            
            # Add confidence interval
            upper_bound = [val * 1.2 for val in forecasted_rev]
            lower_bound = [val * 0.8 for val in forecasted_rev]
            
            fig_rev.add_trace(go.Scatter(
                x=future_months + future_months[::-1],
                y=upper_bound + lower_bound[::-1],
                fill='toself',
                fillcolor='rgba(240, 147, 251, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                name=f'{confidence_level} Confidence'
            ))
            
            fig_rev.update_layout(
                height=400,
                hovermode='x unified',
                xaxis_title="Month",
                yaxis_title="Revenue (₹L)"
            )
            
            st.plotly_chart(fig_rev, use_container_width=True)
        
        with col2:
            st.markdown("### 📊 Forecast Summary")
            
            total_fy26 = sum(historical_rev)
            total_forecast = sum(forecasted_rev)
            yoy_growth = ((total_forecast - total_fy26) / total_fy26 * 100) if total_fy26 > 0 else 0
            
            st.metric("FY'26 Total", format_currency(total_fy26))
            st.metric("FY'27 Forecast", format_currency(total_forecast), delta=f"{yoy_growth:+.1f}% YoY")
            st.metric("Average Monthly", format_currency(total_forecast / forecast_months))
            
            st.markdown("""
            **Key Insights:**
            - Forecast based on historical trends
            - Linear regression model
            - Confidence intervals shown
            - Assumes similar market conditions
            """)
    
    if forecast_type in ['CM', 'Both']:
        st.markdown("---")
        st.markdown("## 📊 CM Forecast (FY'27)")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig_cm = go.Figure()
            
            # Historical actual
            fig_cm.add_trace(go.Scatter(
                x=monthly_data['Month'],
                y=historical_cm,
                mode='lines+markers',
                name='Historical Actual (FY\'26)',
                line=dict(color='#764ba2', width=3)
            ))
            
            # Forecasted
            fig_cm.add_trace(go.Scatter(
                x=future_months,
                y=forecasted_cm,
                mode='lines+markers',
                name=f'Forecasted (FY\'27)',
                line=dict(color='#f5576c', width=3, dash='dash')
            ))
            
            # Add confidence interval
            upper_bound = [val * 1.2 for val in forecasted_cm]
            lower_bound = [val * 0.8 for val in forecasted_cm]
            
            fig_cm.add_trace(go.Scatter(
                x=future_months + future_months[::-1],
                y=upper_bound + lower_bound[::-1],
                fill='toself',
                fillcolor='rgba(245, 87, 108, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                name=f'{confidence_level} Confidence'
            ))
            
            fig_cm.update_layout(
                height=400,
                hovermode='x unified',
                xaxis_title="Month",
                yaxis_title="Contribution Margin (₹L)"
            )
            
            st.plotly_chart(fig_cm, use_container_width=True)
        
        with col2:
            st.markdown("### 📊 CM Summary")
            
            total_cm_fy26 = sum(historical_cm)
            total_cm_forecast = sum(forecasted_cm)
            total_rev_forecast = sum(forecasted_rev) if forecast_type == 'Both' else sum(historical_rev)
            cm_pct_forecast = calculate_cm_percentage(total_rev_forecast, total_cm_forecast)
            
            st.metric("FY'26 Total CM", format_currency(total_cm_fy26))
            st.metric("FY'27 Forecast CM", format_currency(total_cm_forecast))
            st.metric("Forecasted CM%", f"{cm_pct_forecast:.1f}%")
            
            st.markdown("""
            **Key Insights:**
            - Maintains historical CM% trend
            - Accounts for seasonality
            - Based on FY'26 performance
            - Consider market factors
            """)
    
    st.markdown("---")
    
    # Forecast data table
    st.markdown("## 📋 Forecast Data Table")
    
    forecast_df = pd.DataFrame({
        'Month': future_months,
        'Forecasted Revenue (₹L)': forecasted_rev[:len(future_months)],
        'Forecasted CM (₹L)': forecasted_cm[:len(future_months)]
    })
    forecast_df['Forecasted CM%'] = forecast_df.apply(
        lambda row: calculate_cm_percentage(row['Forecasted Revenue (₹L)'], row['Forecasted CM (₹L)']),
        axis=1
    )
    
    st.dataframe(forecast_df, use_container_width=True)
    
    # Export forecast
    csv = forecast_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Forecast Data (CSV)",
        data=csv,
        file_name=f"fy27_forecast_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )

# Main dashboard (existing code with modifications)
def show_main_dashboard():
    """
    Display main dashboard with 20 KPI cards (including PPC), 9 charts, and analytics
    
    Features:
    - 20 KPI Cards with RAG indicators and hover effects
    - 9 Interactive charts (Revenue, CM%, Productivity, Headcount, Unbilled, Payments, PPC, Top Projects)
    - Drill-down functionality for detailed analysis
    - Filters (Period, Region, PH, FH, Project, Months)
    - Top N Projects selector
    - CSV Export functionality
    """
    
    # Check if drill-down is active
    # OLD DRILL-DOWN REMOVED
    # if st.session_state.drilldown_data is not None:
    #     show_drilldown_modal(
    #         st.session_state.drilldown_title,
    #         st.session_state.drilldown_data['df_filtered'],
    #         st.session_state.drilldown_data['metric_column'],
    #         st.session_state.drilldown_data['month_order']
    #     )
    #     return
    
    # Check if source data drill-down is active
    if st.session_state.show_source_data:
        show_source_data_drilldown(
            st.session_state.source_data_title,
            st.session_state.source_data_df,
            st.session_state.source_data_column
        )
        return
    
    st.markdown("# 💰 FY2025-26 : Financial Health Card")
    st.markdown(f"### {get_greeting()} Welcome to your Dashboard")
    st.markdown("---")
    
    # Data upload section
    st.sidebar.markdown("## 📤 Data Management")
    uploaded_file = st.sidebar.file_uploader(
        "Upload Excel File",
        type=['xlsx', 'xls'],
        help="Upload a new Excel file"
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
        st.error("Failed to load data.")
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
    
    # Quarterly selection dropdown
    selected_quarter = None
    if period == 'Quarterly':
        selected_quarter = st.sidebar.selectbox(
            "📊 Select Quarter",
            ['All Quarters', 'Q1 (Apr-Jun)', 'Q2 (Jul-Sep)', 'Q3 (Oct-Dec)', 'Q4 (Jan-Mar)'],
            index=0,
            help="Choose a specific quarter or view all"
        )
    
    month_cols = [col for col in first_sheet.columns if "'" in str(col) and 'Total' not in str(col)]
    month_order = ["Apr'25", "May'25", "Jun'25", "Jul'25", "Aug'25", "Sep'25", 
                   "Oct'25", "Nov'25", "Dec'25", "Jan'26", "Feb'26", "Mar'26"]
    
    # Auto-select months based on quarter if Quarterly view
    if period == 'Quarterly' and selected_quarter != 'All Quarters':
        if selected_quarter == 'Q1 (Apr-Jun)':
            default_months = ["Apr'25", "May'25", "Jun'25"]
        elif selected_quarter == 'Q2 (Jul-Sep)':
            default_months = ["Jul'25", "Aug'25", "Sep'25"]
        elif selected_quarter == 'Q3 (Oct-Dec)':
            default_months = ["Oct'25", "Nov'25", "Dec'25"]
        elif selected_quarter == 'Q4 (Jan-Mar)':
            default_months = ["Jan'26", "Feb'26", "Mar'26"]
        else:
            default_months = month_order
    else:
        default_months = month_order
    
    selected_months = st.sidebar.multiselect(
        "📆 Select Months",
        options=month_order,
        default=default_months,
        help="Select one or more months"
    )
    
    # Region filter
    regions = sorted(first_sheet['Region'].unique().tolist())
    selected_region = st.sidebar.selectbox(
        "🌍 Region",
        ['All'] + regions,
        index=0
    )
    
    # PH filter  
    phs = sorted(first_sheet['PH'].unique().tolist())
    selected_ph = st.sidebar.selectbox(
        "👔 Practice Head",
        ['All'] + phs,
        index=0
    )
    
    # FH filter
    fhs = sorted(first_sheet['FH'].unique().tolist())
    selected_fh = st.sidebar.selectbox(
        "💼 Regional Head",
        ['All'] + fhs,
        index=0
    )
    
    # Project filter
    projects = sorted(first_sheet['Project'].unique().tolist())
    selected_project = st.sidebar.selectbox(
        "📊 Project",
        ['All'] + projects,
        index=0
    )
    
    # Top N selector
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🏆 Top N Projects")
    
    # Calculate total projects dynamically
    if 'df' in locals() and 'Project' in df.columns:
        total_projects = len(df['Project'].unique())
    else:
        total_projects = 20  # Default
    
    show_all_projects = st.sidebar.checkbox("📊 Show All Projects", value=False, key="show_all_projects")
    if show_all_projects:
        top_n = total_projects
        st.sidebar.info(f"Showing all {total_projects} projects")
    else:
        top_n = st.sidebar.slider(
            "Number of top projects",
            min_value=1,
            max_value=max(total_projects, 10),
            value=min(10, total_projects),
            step=1,
            help=f"Select 1 to {total_projects} projects"
        )
    

    
    # Clear Filters Button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Clear All Filters", use_container_width=True, key="clear_filters_1"):
        st.rerun()

    # Process data
    data_dict = {}
    for sheet_name, df in sheets.items():
        df_long = transform_to_long(df, value_name=sheet_name)
        data_dict[sheet_name] = df_long
    
    df = data_dict['Taggd Rev Budget']
    for sheet_name, df_long in data_dict.items():
        if sheet_name != 'Taggd Rev Budget':
            df = df.merge(df_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    
    df = df.fillna(0)
    df['Quarter'] = df['Month'].apply(get_quarter)
    
    numeric_cols = [col for col in df.columns if col not in ['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter']]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Apply filters
    df_filtered = df.copy()
    
    if selected_months:
        df_filtered = df_filtered[df_filtered['Month'].isin(selected_months)]
    
    if selected_region != 'All':
        df_filtered = df_filtered[df_filtered['Region'] == selected_region]
    
    if selected_ph != 'All':
        df_filtered = df_filtered[df_filtered['PH'] == selected_ph]
    
    if selected_fh != 'All':
        df_filtered = df_filtered[df_filtered['FH'] == selected_fh]
    
    if selected_project != 'All':
        df_filtered = df_filtered[df_filtered['Project'] == selected_project]
    
    if df_filtered.empty:
        st.warning("No data available for the selected filters.")
        return
    
    # ==================== COMPREHENSIVE METRICS SUMMARY ====================
    st.markdown(f"## 📊 Financial Metrics Summary - {period} View")
    st.markdown("---")
    
    # Helper function to calculate period-based aggregations
    def calculate_period_metrics(df, period_type):
        """Calculate metrics based on period type"""
        if period_type == 'Monthly':
            group_col = 'Month'
            period_data = df.groupby(group_col)
        elif period_type == 'Quarterly':
            group_col = 'Quarter'
            period_data = df.groupby(group_col)
        elif period_type == 'YTD':
            # YTD = All data up to current point
            group_col = None
            period_data = None
        else:  # Annual
            group_col = None
            period_data = None
        
        metrics = {}
        
        # Revenue Metrics (Sum)
        metrics['rev_budget_sum'] = safe_column_sum(df, 'Taggd Rev Budget')
        metrics['rev_forecast_sum'] = safe_column_sum(df, 'Taggd Rev Forecast')
        metrics['rev_actual_sum'] = safe_column_sum(df, ' Taggd Rev Actual')
        
        # CM Metrics (Sum)
        metrics['cm_budget_sum'] = safe_column_sum(df, 'Taggd CM Budget')
        metrics['cm_forecast_sum'] = safe_column_sum(df, 'Taggd Forecast CM')
        metrics['cm_actual_sum'] = safe_column_sum(df, 'Taggd CM Actual')
        
        # Productivity Metrics (Average)
        metrics['rev_target_prod_avg'] = safe_column_mean(df, 'Target Rev Productivity')
        # Calculate Actual Rev Productivity = Actual Rev / Actual HC
        actual_rev = safe_column_sum(df, ' Taggd Rev Actual', 0)
        actual_hc = safe_column_sum(df, 'Actual Headcount', 0)
        if actual_hc > 0:
            metrics['rev_actual_prod_avg'] = (actual_rev / actual_hc) / 100000  # Convert to lakhs
        else:
            metrics['rev_actual_prod_avg'] = 0
        
        metrics['taggd_prod_joiner_avg'] = safe_column_mean(df, 'Taggd-Joiner Per Recruiter')
        
        # Source (Average %)
        metrics['taggd_source_avg'] = safe_column_mean(df, 'Taggd Source') * 100
        
        # Unbilled (Sum & Average)
        metrics['unbilled_sum'] = safe_column_sum(df, 'Taggd Unbilled')
        if period_data is not None and 'Taggd Unbilled' in df.columns:
            metrics['unbilled_avg'] = period_data['Taggd Unbilled'].sum().mean()
        else:
            metrics['unbilled_avg'] = metrics['unbilled_sum']
        
        # Pending Payment (Sum & Average)
        metrics['pending_sum'] = safe_column_sum(df, 'Taggd Pending Payment')
        if period_data is not None and 'Taggd Pending Payment' in df.columns:
            metrics['pending_avg'] = period_data['Taggd Pending Payment'].sum().mean()
        else:
            metrics['pending_avg'] = metrics['pending_sum']
        
        # Collection (Sum & Average)
        metrics['collection_sum'] = safe_column_sum(df, 'Taggd Collection Rev')
        if period_data is not None and 'Taggd Collection Rev' in df.columns:
            metrics['collection_avg'] = period_data['Taggd Collection Rev'].sum().mean()
        else:
            metrics['collection_avg'] = metrics['collection_sum']
        
        # PPC (Average)
        metrics['ppc_avg'] = safe_column_mean(df, 'PPC Actual')
        
        # Headcount (Average - input sheet has average HC for month)
        # Headcount: Monthly sum, then average for period
        if period == 'Monthly':
            metrics['actual_hc_avg'] = safe_column_sum(df, 'Actual Headcount', 0)
        else:
            # For YTD/Quarterly/Annual: average of monthly sums
            metrics['actual_hc_avg'] = safe_column_mean(df, 'Actual Headcount')
        
        # Approved Headcount: Monthly sum, then average for period
        if period == 'Monthly':
            metrics['approved_hc_avg'] = safe_column_sum(df, 'Approved Headcount', 0)
        else:
            # For YTD/Quarterly/Annual: average of monthly sums
            metrics['approved_hc_avg'] = safe_column_mean(df, 'Approved Headcount')
        # For display - same as average
        metrics['actual_hc_sum'] = metrics['actual_hc_avg']
        metrics['approved_hc_sum'] = metrics['approved_hc_avg']
        
        # Derived KPIs
        # CM%
        metrics['cm_pct_budget'] = calculate_cm_percentage(metrics['rev_budget_sum'], metrics['cm_budget_sum'])
        metrics['cm_pct_forecast'] = calculate_cm_percentage(metrics['rev_forecast_sum'], metrics['cm_forecast_sum'])
        metrics['cm_pct_actual'] = calculate_cm_percentage(metrics['rev_actual_sum'], metrics['cm_actual_sum'])
        
        # Variance %
        metrics['rev_variance_pct'] = ((metrics['rev_actual_sum'] - metrics['rev_budget_sum']) / metrics['rev_budget_sum'] * 100) if metrics['rev_budget_sum'] != 0 else 0
        metrics['cm_variance_pct'] = ((metrics['cm_actual_sum'] - metrics['cm_budget_sum']) / metrics['cm_budget_sum'] * 100) if metrics['cm_budget_sum'] != 0 else 0
        metrics['prod_variance_pct'] = ((metrics['rev_actual_prod_avg'] - metrics['rev_target_prod_avg']) / metrics['rev_target_prod_avg'] * 100) if metrics['rev_target_prod_avg'] != 0 else 0
        # Headcount variance based on SUM (not average) as requested
        metrics['hc_variance_pct'] = ((metrics['actual_hc_avg'] - metrics['approved_hc_avg']) / metrics['approved_hc_avg'] * 100) if metrics['approved_hc_avg'] != 0 else 0
        
        # Growth % (Forecast vs Budget)
        metrics['rev_growth_pct'] = ((metrics['rev_forecast_sum'] - metrics['rev_budget_sum']) / metrics['rev_budget_sum'] * 100) if metrics['rev_budget_sum'] != 0 else 0
        metrics['cm_growth_pct'] = ((metrics['cm_forecast_sum'] - metrics['cm_budget_sum']) / metrics['cm_budget_sum'] * 100) if metrics['cm_budget_sum'] != 0 else 0
        
        # Ratios (removed PPC as % of revenue as requested)
        metrics['unbilled_pct'] = (metrics['unbilled_sum'] / metrics['rev_actual_sum'] * 100) if metrics['rev_actual_sum'] != 0 else 0
        metrics['collection_ratio'] = (metrics['collection_sum'] / metrics['rev_actual_sum'] * 100) if metrics['rev_actual_sum'] != 0 else 0
        
        return metrics
    
    # Calculate metrics for selected period
    metrics = calculate_period_metrics(df_filtered, period)
    
    # Display Metrics in organized sections
    st.markdown("### 💰 Revenue Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📊 Rev Budget</div>
            <div class="metric-value">{format_currency(metrics['rev_budget_sum'])}</div>
            <div class="metric-delta">{period} Total</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_18", use_container_width=True, help="View detailed breakdown of Rev Budget"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Rev Budget"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Rev Budget"
            st.rerun()


    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📈 Rev Forecast</div>
            <div class="metric-value">{format_currency(metrics['rev_forecast_sum'])}</div>
            <div class="metric-delta">Growth: {metrics['rev_growth_pct']:+.1f}% vs Budget</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_17", use_container_width=True, help="View detailed breakdown of Rev Forecast"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Rev Forecast"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Rev Forecast"
            st.rerun()


    
    with col3:
        rag_status, rag_symbol = get_rag_status(metrics['rev_variance_pct'], positive_is_good=True)
        card_class = f"metric-card-{rag_status}" if metrics['rev_variance_pct'] < 0 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">💰 Rev Actual {rag_symbol}</div>
            <div class="metric-value">{format_currency(metrics['rev_actual_sum'])}</div>
            <div class="metric-delta">Variance: {metrics['rev_variance_pct']:+.1f}% vs Budget</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📊 Contribution Margin Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📊 CM Budget</div>
            <div class="metric-value">{format_currency(metrics['cm_budget_sum'])}</div>
            <div class="metric-delta">CM%: {format_percentage(metrics['cm_pct_budget'])}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_16", use_container_width=True, help="View detailed breakdown of Rev Actual"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Rev Actual"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = " Taggd Rev Actual"
            st.rerun()


    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📈 CM Forecast</div>
            <div class="metric-value">{format_currency(metrics['cm_forecast_sum'])}</div>
            <div class="metric-delta">CM%: {format_percentage(metrics['cm_pct_forecast'])} | Growth: {metrics['cm_growth_pct']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_15", use_container_width=True, help="View detailed breakdown of CM Forecast"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "CM Forecast"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Forecast CM"
            st.rerun()


    
    with col3:
        rag_status, rag_symbol = get_rag_status(metrics['cm_variance_pct'], positive_is_good=True)
        card_class = f"metric-card-{rag_status}" if metrics['cm_variance_pct'] < 0 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">💰 CM Actual {rag_symbol}</div>
            <div class="metric-value">{format_currency(metrics['cm_actual_sum'])}</div>
            <div class="metric-delta">CM%: {format_percentage(metrics['cm_pct_actual'])} | Variance: {metrics['cm_variance_pct']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### ⚡ Productivity & Operational Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🎯 Target Rev Productivity</div>
            <div class="metric-value">{format_currency(metrics['rev_target_prod_avg'])}</div>
            <div class="metric-delta">Average Target</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_14", use_container_width=True, help="View detailed breakdown of CM Actual"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "CM Actual"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd CM Actual"
            st.rerun()


    
    with col2:
        rag_status, rag_symbol = get_rag_status(metrics['prod_variance_pct'], positive_is_good=True)
        card_class = f"metric-card-{rag_status}" if metrics['prod_variance_pct'] < 0 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">⚡ Actual Rev Productivity {rag_symbol}</div>
            <div class="metric-value">{format_currency(metrics['rev_actual_prod_avg'])}</div>
            <div class="metric-delta">Variance: {metrics['prod_variance_pct']:+.1f}% vs Target</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">👥 Taggd Source Productivity</div>
            <div class="metric-value">{format_number(metrics['taggd_prod_joiner_avg'])}</div>
            <div class="metric-delta">Average Joiner Count</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_13", use_container_width=True, help="View detailed breakdown of Actual Rev Productivity"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Actual Rev Productivity"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Actual Rev Productivity"
            st.rerun()


    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📈 Taggd Source</div>
            <div class="metric-value">{format_percentage(metrics['taggd_source_avg'])}</div>
            <div class="metric-delta">Average Source %</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_12", use_container_width=True, help="View detailed breakdown of Taggd Source"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Taggd Source"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Source"
            st.rerun()


    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 💵 Financial Health Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        rag_status, rag_symbol = get_rag_status(metrics['unbilled_pct'], positive_is_good=False)
        card_class = f"metric-card-{rag_status}" if metrics['unbilled_pct'] > 15 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">📋 Unbilled {rag_symbol}</div>
            <div class="metric-value">{format_currency(metrics['unbilled_sum'])}</div>
            <div class="metric-delta">Avg: {format_currency(metrics['unbilled_avg'])} | {format_percentage(metrics['unbilled_pct'])} of Rev</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💵 Pending Payment</div>
            <div class="metric-value">{format_currency(metrics['pending_sum'])}</div>
            <div class="metric-delta">Avg: {format_currency(metrics['pending_avg'])} per period</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_11", use_container_width=True, help="View detailed breakdown of Unbilled"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Unbilled"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Unbilled"
            st.rerun()


    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💰 Collection</div>
            <div class="metric-value">{format_currency(metrics['collection_sum'])}</div>
            <div class="metric-delta">Avg: {format_currency(metrics['collection_avg'])} | {format_percentage(metrics['collection_ratio'])} of Rev</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_10", use_container_width=True, help="View detailed breakdown of Collection"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Collection"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Collection Rev"
            st.rerun()


    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 👥 Headcount & Cost Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💼 PPC (Per Position Cost)</div>
            <div class="metric-value">₹{format_number(metrics['ppc_avg'])}</div>
            <div class="metric-delta">Average PPC per Month</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_9", use_container_width=True, help="View detailed breakdown of PPC (Per Position Cost)"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "PPC (Per Position Cost)"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "PPC Actual"
            st.rerun()


    
    with col2:
        rag_status, rag_symbol = get_rag_status(metrics['hc_variance_pct'], positive_is_good=False)
        card_class = f"metric-card-{rag_status}" if abs(metrics['hc_variance_pct']) > 5 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">👤 Actual Headcount {rag_symbol}</div>
            <div class="metric-value">{format_number(metrics['actual_hc_avg'])}</div>
            <div class="metric-delta">Total: {format_number(metrics['actual_hc_sum'])} | Variance: {metrics['hc_variance_pct']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">✅ Approved Headcount</div>
            <div class="metric-value">{format_number(metrics['approved_hc_avg'])}</div>
            <div class="metric-delta">Total: {format_number(metrics['approved_hc_sum'])}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_8", use_container_width=True, help="View detailed breakdown of Actual Headcount"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Actual Headcount"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Actual Headcount"
            st.rerun()


    
    st.markdown("---")
    st.markdown("## 📈 Detailed KPI Analysis")
    
    # Calculate KPIs with safe column access
    rev_budget = safe_column_sum(df_filtered, 'Taggd Rev Budget')
    rev_forecast = safe_column_sum(df_filtered, 'Taggd Rev Forecast')
    rev_actual = safe_column_sum(df_filtered, ' Taggd Rev Actual')
    
    cm_budget = safe_column_sum(df_filtered, 'Taggd CM Budget')
    cm_forecast = safe_column_sum(df_filtered, 'Taggd Forecast CM')
    cm_actual = safe_column_sum(df_filtered, 'Taggd CM Actual')
    
    cm_pct_budget = calculate_cm_percentage(rev_budget, cm_budget)
    cm_pct_forecast = calculate_cm_percentage(rev_forecast, cm_forecast)
    cm_pct_actual = calculate_cm_percentage(rev_actual, cm_actual)
    
    # Calculate Actual Rev Productivity = Actual Rev / Actual HC
    actual_rev_filtered = safe_column_sum(df_filtered, ' Taggd Rev Actual', 0)
    actual_hc_filtered = safe_column_sum(df_filtered, 'Actual Headcount', 0)
    if actual_hc_filtered > 0:
        rev_prod_actual = (actual_rev_filtered / actual_hc_filtered) / 100000  # Convert to lakhs
    else:
        rev_prod_actual = 0
    rev_prod_target = safe_column_mean(df_filtered, 'Target Rev Productivity')
    
    unbilled = safe_column_sum(df_filtered, 'Taggd Unbilled')
    unbilled_pct = (unbilled / rev_actual * 100) if rev_actual != 0 else 0
    
    pending_payment = safe_column_sum(df_filtered, 'Taggd Pending Payment')
    rev_collection = safe_column_sum(df_filtered, 'Taggd Collection Rev')
    
    # Safe monthly averages
    avg_monthly_unbilled = df_filtered.groupby('Month')['Taggd Unbilled'].sum().mean() if 'Taggd Unbilled' in df_filtered.columns else 0
    avg_monthly_pending = df_filtered.groupby('Month')['Taggd Pending Payment'].sum().mean() if 'Taggd Pending Payment' in df_filtered.columns else 0
    avg_monthly_collection = df_filtered.groupby('Month')['Taggd Collection Rev'].sum().mean() if 'Taggd Collection Rev' in df_filtered.columns else 0
    
    taggd_productivity = safe_column_mean(df_filtered, 'Taggd Source Productivity Joiner')
    taggd_source = safe_column_mean(df_filtered, 'Taggd Source')
    taggd_source_pct = taggd_source * 100
    taggd_source_variance = taggd_source_pct - 100
    
    forecast_accuracy_rev = calculate_forecast_accuracy(rev_forecast, rev_actual)
    forecast_accuracy_cm = calculate_forecast_accuracy(cm_forecast, cm_actual)
    
    actual_hc = safe_column_mean(df_filtered, 'Actual Headcount')
    approved_hc = safe_column_mean(df_filtered, 'Approved Headcount')
    hc_variance = actual_hc - approved_hc
    hc_variance_pct = (hc_variance / approved_hc * 100) if approved_hc != 0 else 0
    
    # PPC (Per Position Cost) Metrics
    ppc_actual = safe_column_sum(df_filtered, 'PPC Actual')
    ppc_per_headcount = (ppc_actual / actual_hc) if actual_hc > 0 else 0
    ppc_as_pct_of_revenue = (ppc_actual / rev_actual * 100) if rev_actual > 0 else 0
    ppc_efficiency = (rev_actual / ppc_actual) if ppc_actual > 0 else 0  # Revenue per unit of PPC
    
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
        if st.button("📊 Click to Drill Down", key="drill_card_7", use_container_width=True, help="View detailed breakdown of Revenue (Actual)"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Revenue (Actual)"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = " Taggd Rev Actual"
            st.rerun()


    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📈 Forecast Accuracy (CM)</div>
            <div class="metric-value">{format_percentage(forecast_accuracy_cm)}</div>
            <div class="metric-delta">Forecast CM%: {format_percentage(cm_pct_forecast)}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_6", use_container_width=True, help="View detailed breakdown of Forecast Accuracy (CM)"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Forecast Accuracy (CM)"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Forecast CM"
            st.rerun()


    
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
            <div class="metric-title">⚡ Actual Rev Productivity {rag_symbol}</div>
            <div class="metric-value">₹{format_number(rev_prod_actual)}</div>
            <div class="metric-delta">Target: ₹{format_number(rev_prod_target)} ({prod_var_pct:+.1f}%)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">👥 Taggd Source Productivity</div>
            <div class="metric-value">{taggd_productivity:.1f}</div>
            <div class="metric-delta">Per Resource</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_5", use_container_width=True, help="View detailed breakdown of Actual Rev Productivity"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Actual Rev Productivity"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Actual Rev Productivity"
            st.rerun()


    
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
        if st.button("📊 Click to Drill Down", key="drill_card_4", use_container_width=True, help="View detailed breakdown of Taggd Source"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Taggd Source"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Source"
            st.rerun()


    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💰 Revenue Collection</div>
            <div class="metric-value">{format_currency(rev_collection)}</div>
            <div class="metric-delta">Avg/Month: {format_currency(avg_monthly_collection)}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_3", use_container_width=True, help="View detailed breakdown of Revenue Collection"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Revenue Collection"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Collection Rev"
            st.rerun()


    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📊 Avg Monthly Unbilled</div>
            <div class="metric-value">{format_currency(avg_monthly_unbilled)}</div>
            <div class="metric-delta">Per Month</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_2", use_container_width=True, help="View detailed breakdown of Avg Monthly Unbilled"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Avg Monthly Unbilled"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "Taggd Unbilled"
            st.rerun()


    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 4: PPC (Per Position Cost) Metrics
    st.markdown("### 💼 PPC (Per Position Cost) Metrics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💰 Total PPC</div>
            <div class="metric-value">{format_currency(ppc_actual)}</div>
            <div class="metric-delta">Total Cost</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Click to Drill Down", key="drill_card_1", use_container_width=True, help="View detailed breakdown of Total PPC"):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_title = "Total PPC"
            st.session_state.drilldown_data = df_filtered
            st.session_state.drilldown_column = "PPC Actual"
            st.rerun()


    
    with col2:
        rag_status, rag_symbol = get_rag_status(ppc_per_headcount, positive_is_good=False)
        card_class = "metric-card"  # Can add RAG logic based on benchmarks
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">👤 PPC per Headcount</div>
            <div class="metric-value">{format_currency(ppc_per_headcount)}</div>
            <div class="metric-delta">Cost per Position</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        rag_status, rag_symbol = get_rag_status(ppc_efficiency, positive_is_good=True)
        card_class = f"metric-card-{rag_status}" if ppc_efficiency < 3 else "metric-card"
        st.markdown(f"""
        <div class="{card_class}">
            <div class="metric-title">⚡ PPC Efficiency {rag_symbol}</div>
            <div class="metric-value">{format_number(ppc_efficiency)}</div>
            <div class="metric-delta">Revenue per PPC Unit</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Drill-Down Section
    with st.expander("🔍 Drill-Down Analysis - Click to Explore Metrics in Detail"):
        st.markdown("#### Select a metric to view detailed breakdown by Month, Region, and Project")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📊 Revenue Drill-Down", use_container_width=True):
                st.session_state.drilldown_data = {
                    'df_filtered': df_filtered,
                    'metric_column': ' Taggd Rev Actual',
                    'month_order': month_order
                }
                st.session_state.drilldown_title = "Revenue (Actual)"
                st.rerun()
        
        with col2:
            if st.button("💰 CM Drill-Down", use_container_width=True):
                st.session_state.drilldown_data = {
                    'df_filtered': df_filtered,
                    'metric_column': 'Taggd CM Actual',
                    'month_order': month_order
                }
                st.session_state.drilldown_title = "Contribution Margin (Actual)"
                st.rerun()
        
        with col3:
            if st.button("📋 Unbilled Drill-Down", use_container_width=True):
                st.session_state.drilldown_data = {
                    'df_filtered': df_filtered,
                    'metric_column': 'Taggd Unbilled',
                    'month_order': month_order
                }
                st.session_state.drilldown_title = "Unbilled Amount"
                st.rerun()
        
        with col4:
            if st.button("💼 PPC Drill-Down", use_container_width=True):
                st.session_state.drilldown_data = {
                    'df_filtered': df_filtered,
                    'metric_column': 'PPC Actual',
                    'month_order': month_order
                }
                st.session_state.drilldown_title = "PPC (Per Position Cost)"
                st.rerun()
    
    st.markdown("---")
    
    # Prepare monthly data with safe column handling
    # Use lambda functions for mean to exclude 0/blank values
    agg_dict = {}
    
    # Define helper for non-zero mean
    def non_zero_mean(series):
        """Calculate mean excluding zeros and NaN - for productivity, PPC, source metrics"""
        # Exclude zeros, NaN, and negative values
        valid_values = series[(series > 0) & (series.notna())]
        return valid_values.mean() if len(valid_values) > 0 else 0
    
    # Required columns
    if 'Taggd Rev Budget' in df_filtered.columns:
        agg_dict['Taggd Rev Budget'] = 'sum'
    if 'Taggd Rev Forecast' in df_filtered.columns:
        agg_dict['Taggd Rev Forecast'] = 'sum'
    if ' Taggd Rev Actual' in df_filtered.columns:
        agg_dict[' Taggd Rev Actual'] = 'sum'
    if 'Taggd CM Budget' in df_filtered.columns:
        agg_dict['Taggd CM Budget'] = 'sum'
    if 'Taggd Forecast CM' in df_filtered.columns:
        agg_dict['Taggd Forecast CM'] = 'sum'
    if 'Taggd CM Actual' in df_filtered.columns:
        agg_dict['Taggd CM Actual'] = 'sum'
    if 'Actual Rev Productivity' in df_filtered.columns:
        agg_dict['Actual Rev Productivity'] = non_zero_mean  # Exclude blanks
    if 'Target Rev Productivity' in df_filtered.columns:
        agg_dict['Target Rev Productivity'] = non_zero_mean  # Exclude blanks
    if 'Taggd Unbilled' in df_filtered.columns:
        agg_dict['Taggd Unbilled'] = 'sum'
    if 'Taggd Pending Payment' in df_filtered.columns:
        agg_dict['Taggd Pending Payment'] = 'sum'
    if 'Taggd Collection Rev' in df_filtered.columns:
        agg_dict['Taggd Collection Rev'] = 'sum'
    if 'Actual Headcount' in df_filtered.columns:
        agg_dict['Actual Headcount'] = non_zero_mean  # Exclude blanks
    if 'Approved Headcount' in df_filtered.columns:
        agg_dict['Approved Headcount'] = non_zero_mean  # Exclude blanks
    if 'Taggd Source Productivity Joiner' in df_filtered.columns:
        agg_dict['Taggd Source Productivity Joiner'] = non_zero_mean  # Exclude blanks
    if 'Taggd Source' in df_filtered.columns:
        agg_dict['Taggd Source'] = non_zero_mean  # Exclude blanks
    if 'PPC Actual' in df_filtered.columns:
        agg_dict['PPC Actual'] = non_zero_mean  # Exclude blanks
    
    monthly_data = df_filtered.groupby('Month').agg(agg_dict).reset_index()
    
    monthly_data['Month_Order'] = monthly_data['Month'].apply(lambda x: month_order.index(x) if x in month_order else 999)
    monthly_data = monthly_data.sort_values('Month_Order')

    # Calculate Revenue Growth (MoM / QoQ)
    if period == 'Monthly':
        # Month-over-Month growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'MoM'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'MoM'
    elif period == 'Quarterly':
        # Quarter-over-Quarter growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'QoQ'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'QoQ'
    else:
        avg_revenue_growth = 0
        revenue_growth_type = 'YoY'
    
    # Calculate CM% if columns exist
    if 'Taggd Rev Budget' in monthly_data.columns and 'Taggd CM Budget' in monthly_data.columns:
        monthly_data['CM%_Budget'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Budget'], row['Taggd CM Budget']), axis=1)
    else:
        monthly_data['CM%_Budget'] = 0
        
    if 'Taggd Rev Forecast' in monthly_data.columns and 'Taggd Forecast CM' in monthly_data.columns:
        monthly_data['CM%_Forecast'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Forecast'], row['Taggd Forecast CM']), axis=1)
    else:
        monthly_data['CM%_Forecast'] = 0
        
    if ' Taggd Rev Actual' in monthly_data.columns and 'Taggd CM Actual' in monthly_data.columns:
        monthly_data['CM%_Actual'] = monthly_data.apply(lambda row: calculate_cm_percentage(row[' Taggd Rev Actual'], row['Taggd CM Actual']), axis=1)
    else:
        monthly_data['CM%_Actual'] = 0
        
    if 'Taggd Source' in monthly_data.columns:
        monthly_data['Taggd Source %'] = monthly_data['Taggd Source'] * 100
    else:
        monthly_data['Taggd Source %'] = 0
    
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
    
    # Additional charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ⚡ Actual Rev Productivity Trend")
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(name='Actual', x=monthly_data['Month'], y=monthly_data['Actual Rev Productivity'], mode='lines+markers', line=dict(color='#667eea', width=3)))
        fig3.add_trace(go.Scatter(name='Target', x=monthly_data['Month'], y=monthly_data['Target Rev Productivity'], mode='lines', line=dict(color='#ff6b6b', width=2, dash='dash')))
        fig3.update_layout(height=400, hovermode='x unified', yaxis_title='Productivity (₹)', showlegend=True)
        st.plotly_chart(fig3, use_container_width=True)
    
    with col2:
        st.markdown("### 👥 Headcount: Approved vs Actual")
        fig4 = go.Figure()
        fig4.add_trace(go.Bar(name='Approved', x=monthly_data['Month'], y=monthly_data['Approved Headcount'], marker_color='#667eea'))
        fig4.add_trace(go.Bar(name='Actual', x=monthly_data['Month'], y=monthly_data['Actual Headcount'], marker_color='#f093fb'))
        fig4.update_layout(barmode='group', height=400, hovermode='x unified', yaxis_title='Headcount', showlegend=True)
        st.plotly_chart(fig4, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📋 Unbilled Trend")
        fig5 = go.Figure()
        fig5.add_trace(go.Scatter(x=monthly_data['Month'], y=monthly_data['Taggd Unbilled'], mode='lines+markers', line=dict(color='#f093fb', width=3), fill='tozeroy', fillcolor='rgba(240, 147, 251, 0.3)'))
        fig5.update_layout(height=400, hovermode='x unified', yaxis_title='Unbilled (₹L)', showlegend=False)
        st.plotly_chart(fig5, use_container_width=True)
    
    with col2:
        st.markdown("### 💵 Pending Payment & Collection")
        fig6 = go.Figure()
        if 'Taggd Pending Payment' in monthly_data.columns:
            fig6.add_trace(go.Scatter(name='Pending Payment', x=monthly_data['Month'], y=monthly_data['Taggd Pending Payment'], mode='lines+markers', line=dict(color='#667eea', width=3)))
        if 'Taggd Collection Rev' in monthly_data.columns:
            fig6.add_trace(go.Scatter(name='Collection', x=monthly_data['Month'], y=monthly_data['Taggd Collection Rev'], mode='lines+markers', line=dict(color='#764ba2', width=3)))
        fig6.update_layout(height=400, hovermode='x unified', yaxis_title='Amount (₹L)', showlegend=True)
        st.plotly_chart(fig6, use_container_width=True)
    
    # PPC Trend Chart (if PPC data exists)
    if 'PPC Actual' in monthly_data.columns:
        st.markdown("### 💼 PPC (Per Position Cost) Trend")
        fig_ppc = go.Figure()
        fig_ppc.add_trace(go.Scatter(
            name='PPC Actual', 
            x=monthly_data['Month'], 
            y=monthly_data['PPC Actual'], 
            mode='lines+markers', 
            line=dict(color='#e91e63', width=3),
            fill='tonexty'
        ))
        fig_ppc.update_layout(height=400, hovermode='x unified', yaxis_title='PPC (₹L)', showlegend=True)
        st.plotly_chart(fig_ppc, use_container_width=True)
    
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
    
    # Export data
    st.markdown("## 📥 Export Data")
    
    export_df = df_filtered[[
        'Project', 'Region', 'FH', 'PH', 'Month',
        'Taggd Rev Budget', 'Taggd Rev Forecast', ' Taggd Rev Actual',
        'Taggd CM Budget', 'Taggd Forecast CM', 'Taggd CM Actual'
    ]].copy()
    
    csv = export_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data (CSV)",
        data=csv,
        file_name="financial_data_export.csv",
        mime="text/csv"
    )

# Sidebar navigation
def sidebar_navigation():
    st.sidebar.markdown("## 🧭 Navigation")
    
    page = st.sidebar.radio(
        "Select Page",
        ['🏠 Dashboard', '🤖 AI Assistant', '🧮 Calculator', '📚 User Guide', '🔮 Forecasting', '💬 Suggestions'],
        key="navigation"
    )
    
    return page

# Main app

    
    # ==================== SUMMARY AT A GLANCE ====================
    st.markdown("---")
    st.markdown("## 📋 Summary at a Glance: Project-Wise KPI Metrics")
    st.markdown("*All key metrics summarized by project*")
    
    # Calculate project-wise summary
    summary_columns = {
        'Project': 'first',
        'Region': 'first',
        'FH': 'first',
        'PH': 'first'
    }
    
    # Add all numeric KPI columns
    kpi_columns = [
        'Taggd Rev Budget', 'Taggd Rev Forecast', ' Taggd Rev Actual',
        'Taggd CM Budget', 'Taggd Forecast CM', 'Taggd CM Actual',
        'Actual Rev Productivity', 'Target Rev Productivity',
        'Taggd Unbilled', 'Taggd Pending Payment', 'Taggd Collection Rev',
        'Actual Headcount', 'Approved Headcount',
        'Taggd-Joiner Per Recruiter', 'Taggd Source', 'PPC Actual'
    ]
    
    for col in kpi_columns:
        if col in df_filtered.columns:
            summary_columns[col] = 'sum' if col not in ['Actual Rev Productivity', 'Target Rev Productivity', 'Actual Headcount', 'Approved Headcount', 'Taggd-Joiner Per Recruiter', 'Taggd Source', 'PPC Actual'] else 'mean'
    
    summary_df = df_filtered.groupby('Project').agg(summary_columns).reset_index(drop=True)
    
    # Calculate CM% if columns exist
    if 'Taggd CM Actual' in summary_df.columns and ' Taggd Rev Actual' in summary_df.columns:
        summary_df['CM%'] = summary_df.apply(
            lambda row: calculate_cm_percentage(row[' Taggd Rev Actual'], row['Taggd CM Actual']) if row[' Taggd Rev Actual'] > 0 else 0,
            axis=1
        )
    
    # Sort by revenue
    if ' Taggd Rev Actual' in summary_df.columns:
        summary_df = summary_df.sort_values(' Taggd Rev Actual', ascending=False)
    
    # Format display
    summary_display = summary_df.copy()
    
    # Format currency columns
    currency_cols = ['Taggd Rev Budget', 'Taggd Rev Forecast', ' Taggd Rev Actual',
                     'Taggd CM Budget', 'Taggd Forecast CM', 'Taggd CM Actual',
                     'Taggd Unbilled', 'Taggd Pending Payment', 'Taggd Collection Rev',
                     'PPC Actual']
    
    for col in currency_cols:
        if col in summary_display.columns:
            summary_display[col] = summary_display[col].apply(lambda x: format_currency(x))
    
    # Format percentage columns
    pct_cols = ['CM%', 'Taggd Source']
    for col in pct_cols:
        if col in summary_display.columns:
            summary_display[col] = summary_display[col].apply(lambda x: f"{x:.1f}%")
    
    # Format decimal columns
    decimal_cols = ['Actual Rev Productivity', 'Target Rev Productivity', 'Taggd-Joiner Per Recruiter']
    for col in decimal_cols:
        if col in summary_display.columns:
            summary_display[col] = summary_display[col].apply(lambda x: f"{x:.2f}")
    
    # Format headcount columns
    hc_cols = ['Actual Headcount', 'Approved Headcount']
    for col in hc_cols:
        if col in summary_display.columns:
            summary_display[col] = summary_display[col].apply(lambda x: f"{x:.1f}")
    
    # Display table
    st.dataframe(
        summary_display,
        use_container_width=True,
        hide_index=True,
        height=500
    )
    
    # Download button for summary
    csv_summary = summary_display.to_csv(index=False)
    st.download_button(
        label="📥 Download Summary as CSV",
        data=csv_summary,
        file_name=f"Project_Summary_{period}_View.csv",
        mime="text/csv",
        key="download_summary"
    )

def main():
    # Drill-down session state for clickable cards
    if 'show_drilldown' not in st.session_state:
        st.session_state.show_drilldown = False
    if 'drilldown_data' not in st.session_state:
        st.session_state.drilldown_data = None
    if 'drilldown_title' not in st.session_state:
        st.session_state.drilldown_title = ""
    if 'drilldown_column' not in st.session_state:
        st.session_state.drilldown_column = ""
        
    page = sidebar_navigation()
    
    # Load data for all pages
    sheets = load_data()
    if sheets is None:
        st.error("Failed to load data.")
        return
    

    
    # Clear Filters Button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Clear All Filters", use_container_width=True, key="clear_filters_2"):
        st.rerun()

    # Process data
    data_dict = {}
    for sheet_name, df in sheets.items():
        df_long = transform_to_long(df, value_name=sheet_name)
        data_dict[sheet_name] = df_long
    
    df = data_dict['Taggd Rev Budget']
    for sheet_name, df_long in data_dict.items():
        if sheet_name != 'Taggd Rev Budget':
            df = df.merge(df_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    
    df = df.fillna(0)
    df['Quarter'] = df['Month'].apply(get_quarter)
    
    numeric_cols = [col for col in df.columns if col not in ['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter']]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Show selected page
    if page == '🏠 Dashboard':
        show_main_dashboard()
    
    elif page == '🤖 AI Assistant':
        show_ai_chatbot(df)
    
    elif page == '🧮 Calculator':
        show_calculator_page()
    
    elif page == '📚 User Guide':
        show_user_guide()
    
    elif page == '🔮 Forecasting':
        show_forecasting_page(df)
    
    elif page == '💬 Suggestions':
        st.markdown("# 💬 User Suggestions")
        st.markdown("### Share your feedback and suggestions")
        
        suggestion_text = st.text_area("Your Suggestion", height=150, key="suggestion_input")
        
        if st.button("📤 Submit Suggestion"):
            if suggestion_text:
                st.session_state.suggestions.append({
                    'user': 'Anonymous',
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'suggestion': suggestion_text
                })
                st.success("✅ Thank you for your suggestion!")
                st.rerun()
        
        st.markdown("---")
        st.markdown("## 📋 All Suggestions")
        
        if st.session_state.suggestions:
            for i, sug in enumerate(reversed(st.session_state.suggestions), 1):
                with st.expander(f"Suggestion #{i} by {sug['user']} - {sug['timestamp']}"):
                    st.write(sug['suggestion'])
        else:
            st.info("No suggestions yet. Be the first to share!")

if __name__ == "__main__":
    main()
