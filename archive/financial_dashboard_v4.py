import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import numpy as np
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="Taggd Financial Dashboard",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    .metric-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; }
    .metric-value { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
    .metric-delta { font-size: 16px; }
    h1 { color: #667eea !important; }
    h2 { color: #764ba2 !important; }
    h3 { color: #667eea !important; }
    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #667eea 0%, #764ba2 100%); }
    div[data-testid="stSidebar"] * { color: white !important; }
    .upload-section {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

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

# Convert datetime columns to month strings
def convert_datetime_columns(df):
    """Convert datetime columns to 'MMM'YY format"""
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

# Load data from uploaded file or default
@st.cache_data
def load_data(uploaded_file=None):
    try:
        if uploaded_file is not None:
            file_path = uploaded_file
        else:
            file_path = '/home/user/uploaded_files/New Dashboard Data - V1.xlsx'
        
        sheets = {}
        xl = pd.ExcelFile(file_path)
        
        # Load all sheets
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
    
    # Only include id_cols that exist in the dataframe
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
    """Calculate CM% = (CM / Revenue) * 100"""
    if pd.isna(revenue) or pd.isna(cm) or revenue == 0:
        return 0
    return (cm / revenue) * 100

# Main app
def main():
    # Header
    st.markdown(f"# 💼 Taggd Financial Dashboard")
    st.markdown(f"### {get_greeting()} Comprehensive Financial Analytics")
    st.markdown("---")
    
    # Data upload section
    st.sidebar.markdown("## 📤 Data Upload")
    uploaded_file = st.sidebar.file_uploader(
        "Upload Excel File",
        type=['xlsx', 'xls'],
        help="Upload a new Excel file with the same structure as the template"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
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
    
    # Get first sheet for filter options
    first_sheet = list(sheets.values())[0]
    
    # Period filter
    period = st.sidebar.selectbox(
        "📅 Period View",
        ['Monthly', 'Quarterly', 'YTD', 'Annual'],
        index=0
    )
    
    # Month columns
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
        # Get months for selected quarter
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
    else:  # Annual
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
    
    # Process data
    try:
        # Create combined dataframe
        data_dict = {}
        
        for sheet_name, df in sheets.items():
            # Transform to long format
            df_long = transform_to_long(df, value_name=sheet_name)
            data_dict[sheet_name] = df_long
        
        # Merge all data
        df = data_dict['Taggd Rev Budget']
        for sheet_name, df_long in data_dict.items():
            if sheet_name != 'Taggd Rev Budget':
                df = df.merge(df_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
        
        # Fill NaN with 0
        df = df.fillna(0)
        
        # Add Quarter
        df['Quarter'] = df['Month'].apply(get_quarter)
        
        # Convert numeric columns
        numeric_cols = [col for col in df.columns if col not in ['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter']]
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Apply dimension filters
        df_filtered = df.copy()
        
        if selected_region != 'All':
            df_filtered = df_filtered[df_filtered['Region'].astype(str) == selected_region]
        if selected_ph != 'All':
            df_filtered = df_filtered[df_filtered['PH'].astype(str) == selected_ph]
        if selected_fh != 'All':
            df_filtered = df_filtered[df_filtered['FH'].astype(str) == selected_fh]
        if selected_project != 'All':
            df_filtered = df_filtered[df_filtered['Project'].astype(str) == selected_project]
        
        # Apply period filter
        df_filtered = df_filtered[df_filtered['Month'].isin(selected_months)]
        
        if len(df_filtered) == 0:
            st.warning("⚠️ No data available for selected filters. Please adjust your selection.")
            return
        
        # Calculate aggregated metrics
        # Revenue metrics
        rev_budget = df_filtered['Taggd Rev Budget'].sum()
        rev_forecast = df_filtered['Taggd Rev Forecast'].sum() if 'Taggd Rev Forecast' in df_filtered.columns else 0
        rev_actual = df_filtered[' Taggd Rev Actual'].sum() if ' Taggd Rev Actual' in df_filtered.columns else 0
        
        # CM metrics
        cm_budget = df_filtered['Taggd CM Budget'].sum()
        cm_forecast = df_filtered['Taggd Forecast CM'].sum() if 'Taggd Forecast CM' in df_filtered.columns else 0
        cm_actual = df_filtered['Taggd CM Actual'].sum() if 'Taggd CM Actual' in df_filtered.columns else 0
        
        # Calculate CM%
        cm_pct_budget = calculate_cm_percentage(rev_budget, cm_budget)
        cm_pct_forecast = calculate_cm_percentage(rev_forecast, cm_forecast)
        cm_pct_actual = calculate_cm_percentage(rev_actual, cm_actual)
        
        # Revenue Productivity
        rev_prod_target = df_filtered['Rev Target Productivity'].mean() if 'Rev Target Productivity' in df_filtered.columns else 0
        rev_prod_actual = df_filtered['Revenue Productivity Actual'].mean() if 'Revenue Productivity Actual' in df_filtered.columns else 0
        
        # Taggd metrics
        taggd_prod = df_filtered['Taggd Productivity Joiner'].mean() if 'Taggd Productivity Joiner' in df_filtered.columns else 0
        taggd_source = df_filtered['Taggd Source'].mean() if 'Taggd Source' in df_filtered.columns else 0
        taggd_source_variance = taggd_source - 100  # Assuming target is 100%
        
        # Financial metrics
        unbilled = df_filtered['Taggd Unbilled'].sum() if 'Taggd Unbilled' in df_filtered.columns else 0
        pending_payment = df_filtered['Taggd Pending Payment'].sum() if 'Taggd Pending Payment' in df_filtered.columns else 0
        dso = df_filtered['Taggd DSO Collection'].mean() if 'Taggd DSO Collection' in df_filtered.columns else 0
        
        # Headcount
        actual_hc = df_filtered['Actual Headcount'].mean() if 'Actual Headcount' in df_filtered.columns else 0
        approved_hc = df_filtered['Approved Headcount'].mean() if 'Approved Headcount' in df_filtered.columns else 0
        hc_variance = actual_hc - approved_hc
        hc_variance_pct = (hc_variance / approved_hc * 100) if approved_hc != 0 else 0
        
        # Display KPIs
        st.markdown("## 📊 Key Performance Indicators")
        
        # Row 1: Revenue metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            rev_var = rev_actual - rev_budget
            rev_var_pct = (rev_var / rev_budget * 100) if rev_budget != 0 else 0
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">💰 Revenue (Actual)</div>
                <div class="metric-value">{format_currency(rev_actual)}</div>
                <div class="metric-delta">Budget: {format_currency(rev_budget)} ({rev_var_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📈 Revenue (Forecast)</div>
                <div class="metric-value">{format_currency(rev_forecast)}</div>
                <div class="metric-delta">vs Budget: {format_currency(rev_forecast - rev_budget)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            cm_var = cm_pct_actual - cm_pct_budget
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📊 CM% (Actual)</div>
                <div class="metric-value">{format_percentage(cm_pct_actual)}</div>
                <div class="metric-delta">Budget: {format_percentage(cm_pct_budget)} ({cm_var:+.1f}pp)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">🎯 CM% (Forecast)</div>
                <div class="metric-value">{format_percentage(cm_pct_forecast)}</div>
                <div class="metric-delta">vs Budget: {format_percentage(cm_pct_forecast - cm_pct_budget)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Row 2: Productivity & Financial metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            prod_var = rev_prod_actual - rev_prod_target
            prod_var_pct = (prod_var / rev_prod_target * 100) if rev_prod_target != 0 else 0
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">⚡ Revenue Productivity</div>
                <div class="metric-value">₹{format_number(rev_prod_actual)}</div>
                <div class="metric-delta">Target: ₹{format_number(rev_prod_target)} ({prod_var_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">👥 Taggd Productivity</div>
                <div class="metric-value">{taggd_prod:.2f}</div>
                <div class="metric-delta">Per Resource</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📌 Taggd Source</div>
                <div class="metric-value">{format_percentage(taggd_source)}</div>
                <div class="metric-delta">Target: 100% ({taggd_source_variance:+.1f}pp)</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">👷 Headcount</div>
                <div class="metric-value">{format_number(actual_hc)}</div>
                <div class="metric-delta">Approved: {format_number(approved_hc)} ({hc_variance_pct:+.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Row 3: Financial Health
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">📋 Unbilled</div>
                <div class="metric-value">{format_currency(unbilled)}</div>
                <div class="metric-delta">Outstanding Work</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">💵 Pending Payment</div>
                <div class="metric-value">{format_currency(pending_payment)}</div>
                <div class="metric-delta">Collections Due</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">⏱️ DSO</div>
                <div class="metric-value">{format_number(dso)} days</div>
                <div class="metric-delta">Collection Period</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">💼 Total CM</div>
                <div class="metric-value">{format_currency(cm_actual)}</div>
                <div class="metric-delta">Contribution Margin</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Charts Section
        st.markdown("## 📈 Analytics & Insights")
        
        # Prepare monthly data for charts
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
            'Taggd DSO Collection': 'mean',
            'Actual Headcount': 'mean',
            'Approved Headcount': 'mean'
        }).reset_index()
        
        # Sort by month order
        monthly_data['Month_Order'] = monthly_data['Month'].apply(lambda x: month_order.index(x) if x in month_order else 999)
        monthly_data = monthly_data.sort_values('Month_Order')
        
        # Calculate CM% for each month
        monthly_data['CM%_Budget'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Budget'], row['Taggd CM Budget']), axis=1)
        monthly_data['CM%_Forecast'] = monthly_data.apply(lambda row: calculate_cm_percentage(row['Taggd Rev Forecast'], row['Taggd Forecast CM']), axis=1)
        monthly_data['CM%_Actual'] = monthly_data.apply(lambda row: calculate_cm_percentage(row[' Taggd Rev Actual'], row['Taggd CM Actual']), axis=1)
        
        # Chart 1: Revenue - Budget vs Forecast vs Actual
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
        
        # Chart 2: Revenue Productivity
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### ⚡ Revenue Productivity: Target vs Actual")
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(name='Target', x=monthly_data['Month'], y=monthly_data['Rev Target Productivity'], mode='lines+markers', line=dict(color='#667eea', width=3)))
            fig3.add_trace(go.Scatter(name='Actual', x=monthly_data['Month'], y=monthly_data['Revenue Productivity Actual'], mode='lines+markers', line=dict(color='#f5576c', width=3)))
            fig3.update_layout(height=400, hovermode='x unified', yaxis_title='Productivity (₹)', showlegend=True)
            st.plotly_chart(fig3, use_container_width=True)
        
        with col2:
            st.markdown("### 💼 Headcount: Actual vs Approved")
            fig4 = go.Figure()
            fig4.add_trace(go.Bar(name='Approved', x=monthly_data['Month'], y=monthly_data['Approved Headcount'], marker_color='#667eea'))
            fig4.add_trace(go.Bar(name='Actual', x=monthly_data['Month'], y=monthly_data['Actual Headcount'], marker_color='#f093fb'))
            fig4.update_layout(barmode='group', height=400, hovermode='x unified', yaxis_title='Headcount', showlegend=True)
            st.plotly_chart(fig4, use_container_width=True)
        
        # Chart 3: Financial Health
        st.markdown("### 💵 Financial Health: Unbilled, Pending, DSO")
        fig5 = make_subplots(specs=[[{"secondary_y": True}]])
        fig5.add_trace(go.Bar(name='Unbilled', x=monthly_data['Month'], y=monthly_data['Taggd Unbilled'], marker_color='#667eea'), secondary_y=False)
        fig5.add_trace(go.Bar(name='Pending Payment', x=monthly_data['Month'], y=monthly_data['Taggd Pending Payment'], marker_color='#764ba2'), secondary_y=False)
        fig5.add_trace(go.Scatter(name='DSO (days)', x=monthly_data['Month'], y=monthly_data['Taggd DSO Collection'], mode='lines+markers', line=dict(color='#f5576c', width=3)), secondary_y=True)
        fig5.update_layout(height=400, hovermode='x unified', showlegend=True)
        fig5.update_yaxes(title_text="Amount (₹L)", secondary_y=False)
        fig5.update_yaxes(title_text="DSO (days)", secondary_y=True)
        st.plotly_chart(fig5, use_container_width=True)
        
        st.markdown("---")
        
        # Data Table
        st.markdown("## 📋 Detailed Data Table")
        
        # Prepare display dataframe
        display_df = monthly_data[['Month', 'Taggd Rev Budget', 'Taggd Rev Forecast', ' Taggd Rev Actual', 
                                   'CM%_Budget', 'CM%_Forecast', 'CM%_Actual', 
                                   'Rev Target Productivity', 'Revenue Productivity Actual',
                                   'Actual Headcount', 'Approved Headcount',
                                   'Taggd Unbilled', 'Taggd Pending Payment', 'Taggd DSO Collection']].copy()
        
        display_df.columns = ['Month', 'Rev Budget', 'Rev Forecast', 'Rev Actual', 
                             'CM% Budget', 'CM% Forecast', 'CM% Actual',
                             'Prod Target', 'Prod Actual', 
                             'HC Actual', 'HC Approved',
                             'Unbilled', 'Pending', 'DSO']
        
        st.dataframe(display_df, use_container_width=True, height=400)
        
        # Export to CSV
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
