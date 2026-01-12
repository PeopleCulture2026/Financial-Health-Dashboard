import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Taggd Executive Dashboard",
    page_icon="📊",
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
</style>
""", unsafe_allow_html=True)

# Format currency in Indian Lakhs/Crores
def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0 L"
    
    lakhs = abs(value)  # Values are already in Lakhs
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
    return f"{value*100:.1f}%"

def format_number(value):
    if pd.isna(value):
        return "0"
    return f"{value:,.0f}"

# Get dynamic greeting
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

# Load all sheets from Excel
@st.cache_data(ttl=300)
def load_all_data():
    file_path = '/home/user/uploaded_files/New Dashboard Data.xlsx'
    
    # Read all sheets
    sheets = {
        'budget': pd.read_excel(file_path, sheet_name='Taggd Rev Budget'),
        'forecast': pd.read_excel(file_path, sheet_name='Taggd Rev Forecast'),
        'actual': pd.read_excel(file_path, sheet_name=' Taggd Rev Actual'),
        'cm_actual': pd.read_excel(file_path, sheet_name='Taggd CM% Actual'),
        'cm_forecast': pd.read_excel(file_path, sheet_name='Taggd Forecast CM%'),
        'rev_productivity': pd.read_excel(file_path, sheet_name='Revenue Productivity'),
        'taggd_productivity': pd.read_excel(file_path, sheet_name='Taggd Productivity'),
        'taggd_source': pd.read_excel(file_path, sheet_name='Taggd Source'),
        'unbilled': pd.read_excel(file_path, sheet_name='Taggd Unbilled'),
        'pending': pd.read_excel(file_path, sheet_name='Taggd Pending Payment'),
        'dso': pd.read_excel(file_path, sheet_name='Taggd DSO Collection'),
    }
    
    return sheets

# Transform wide data to long format
def transform_to_long(df, value_name='Value'):
    # Get month columns
    month_cols = [col for col in df.columns if "'" in col and 'Total' not in col]
    id_cols = ['Project', 'Region', 'FH', 'PH']
    
    df_long = df.melt(
        id_vars=id_cols,
        value_vars=month_cols,
        var_name='Month',
        value_name=value_name
    )
    
    return df_long

# Get quarter from month
def get_quarter(month):
    month_mapping = {
        "Apr'25": "Q1", "May'25": "Q1", "June'25": "Q1",
        "July'25": "Q2", "Aug'25": "Q2", "Sep'25": "Q2",
        "Oct'25": "Q3", "Nov'25": "Q3", "Dec'25": "Q3",
        "Jan'26": "Q4", "Feb'26": "Q4", "Mar'26": "Q4"
    }
    return month_mapping.get(month, "Q1")

# Calculate correlation
def calculate_correlation(df):
    numeric_cols = ['Revenue_Actual', 'CM_Actual', 'Rev_Productivity', 
                    'Taggd_Productivity', 'Taggd_Source', 'Unbilled', 
                    'Pending_Payment', 'DSO']
    
    corr_data = df[numeric_cols].corr()
    return corr_data

# Main app
def main():
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"# 🏢 Taggd Executive Dashboard")
        st.markdown(f"### {get_greeting()} FY'26 Financial Analytics")
    with col2:
        st.markdown("### ")
        st.markdown("**Admin User** 👤")
    
    st.markdown("---")
    
    # Load data
    sheets = load_all_data()
    
    # Transform all data to long format
    budget_long = transform_to_long(sheets['budget'], 'Revenue_Budget')
    forecast_long = transform_to_long(sheets['forecast'], 'Revenue_Forecast')
    actual_long = transform_to_long(sheets['actual'], 'Revenue_Actual')
    cm_actual_long = transform_to_long(sheets['cm_actual'], 'CM_Actual')
    cm_forecast_long = transform_to_long(sheets['cm_forecast'], 'CM_Forecast')
    rev_prod_long = transform_to_long(sheets['rev_productivity'], 'Rev_Productivity')
    taggd_prod_long = transform_to_long(sheets['taggd_productivity'], 'Taggd_Productivity')
    taggd_source_long = transform_to_long(sheets['taggd_source'], 'Taggd_Source')
    unbilled_long = transform_to_long(sheets['unbilled'], 'Unbilled')
    pending_long = transform_to_long(sheets['pending'], 'Pending_Payment')
    dso_long = transform_to_long(sheets['dso'], 'DSO')
    
    # Merge all data
    df = budget_long
    df = df.merge(forecast_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(actual_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(cm_actual_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(cm_forecast_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(rev_prod_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(taggd_prod_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(taggd_source_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(unbilled_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(pending_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(dso_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    
    # Add Quarter
    df['Quarter'] = df['Month'].apply(get_quarter)
    
    # Fill NaN with 0 for calculations
    df = df.fillna(0)
    
    # Convert all numeric columns to proper numeric types
    numeric_columns = ['Revenue_Budget', 'Revenue_Forecast', 'Revenue_Actual', 
                      'CM_Actual', 'CM_Forecast', 'Rev_Productivity', 
                      'Taggd_Productivity', 'Taggd_Source', 'Unbilled', 
                      'Pending_Payment', 'DSO']
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Sidebar filters
    st.sidebar.markdown("## 🏢 Taggd Analytics")
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🎯 Filters")
    
    # Period filter
    period = st.sidebar.selectbox(
        "📅 Period View",
        ['Monthly', 'Quarterly', 'YTD'],
        index=0
    )
    
    # Month/Quarter selection
    if period == 'Monthly':
        month_options = sorted(df['Month'].unique().tolist())
        selected_month = st.sidebar.selectbox("📆 Select Month", month_options, index=len(month_options)-1)
    else:
        selected_month = None
    
    if period == 'Quarterly':
        quarter_options = ['Q1', 'Q2', 'Q3', 'Q4']
        selected_quarter = st.sidebar.selectbox("📊 Select Quarter", quarter_options)
    else:
        selected_quarter = None
    
    # Dimension filters
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔍 Dimension Filters")
    
    # Convert to string and sort (handles mixed types)
    regions = ['All'] + sorted([str(x) for x in df['Region'].unique() if pd.notna(x)])
    selected_region = st.sidebar.selectbox("🌍 Region", regions)
    
    ph_list = ['All'] + sorted([str(x) for x in df['PH'].unique() if pd.notna(x)])
    selected_ph = st.sidebar.selectbox("👤 PH (Practice Head)", ph_list)
    
    fh_list = ['All'] + sorted([str(x) for x in df['FH'].unique() if pd.notna(x)])
    selected_fh = st.sidebar.selectbox("💼 FH (Function Head)", fh_list)
    
    projects = ['All'] + sorted([str(x) for x in df['Project'].unique() if pd.notna(x)])
    selected_project = st.sidebar.selectbox("🏗️ Project", projects)
    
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
    
    # Apply period filters
    if period == 'Monthly' and selected_month:
        df_filtered = df_filtered[df_filtered['Month'] == selected_month]
    elif period == 'Quarterly' and selected_quarter:
        df_filtered = df_filtered[df_filtered['Quarter'] == selected_quarter]
    elif period == 'YTD':
        # YTD: All months from Apr'25 to current
        month_order = ["Apr'25", "May'25", "June'25", "July'25", "Aug'25", "Sep'25", 
                       "Oct'25", "Nov'25", "Dec'25", "Jan'26", "Feb'26", "Mar'26"]
        # Get latest available month
        available_months = sorted(df['Month'].unique(), 
                                 key=lambda x: month_order.index(x) if x in month_order else 999)
        if available_months:
            latest_month = available_months[-1]
            latest_idx = month_order.index(latest_month)
            ytd_months = month_order[:latest_idx+1]
            df_filtered = df_filtered[df_filtered['Month'].isin(ytd_months)]
    
    # Check if filtered data is empty
    if len(df_filtered) == 0:
        st.warning("⚠️ No data available for the selected filters. Please adjust your filter selection.")
        st.stop()
    
    # Aggregate data with safe handling
    def safe_sum(series):
        try:
            # Convert to numeric, coerce errors to NaN
            numeric_series = pd.to_numeric(series, errors='coerce')
            return numeric_series.sum() if len(numeric_series) > 0 else 0
        except:
            return 0
    
    def safe_mean(series):
        try:
            # Convert to numeric, coerce errors to NaN
            numeric_series = pd.to_numeric(series, errors='coerce')
            # Filter out zeros and NaN before calculating mean
            valid_data = numeric_series[(numeric_series != 0) & (numeric_series.notna())]
            return valid_data.mean() if len(valid_data) > 0 else 0
        except:
            return 0
    
    agg_data = {
        'Revenue_Budget': safe_sum(df_filtered['Revenue_Budget']),
        'Revenue_Forecast': safe_sum(df_filtered['Revenue_Forecast']),
        'Revenue_Actual': safe_sum(df_filtered['Revenue_Actual']),
        'CM_Actual': safe_mean(df_filtered['CM_Actual']),
        'CM_Forecast': safe_mean(df_filtered['CM_Forecast']),
        'Rev_Productivity': safe_mean(df_filtered['Rev_Productivity']),
        'Taggd_Productivity': safe_mean(df_filtered['Taggd_Productivity']),
        'Taggd_Source': safe_mean(df_filtered['Taggd_Source']),
        'Unbilled': safe_sum(df_filtered['Unbilled']),
        'Pending_Payment': safe_sum(df_filtered['Pending_Payment']),
        'DSO': safe_mean(df_filtered['DSO']),
    }
    
    # Calculate variances
    revenue_var = agg_data['Revenue_Actual'] - agg_data['Revenue_Budget']
    revenue_var_pct = (revenue_var / agg_data['Revenue_Budget'] * 100) if agg_data['Revenue_Budget'] != 0 else 0
    
    cm_var = agg_data['CM_Actual'] - agg_data['CM_Forecast']
    cm_var_pct = (cm_var * 100) if cm_var != 0 else 0
    
    # Display KPI Cards
    st.markdown("## 📊 Key Performance Indicators")
    
    # Row 1: Revenue and CM%
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💰 Revenue (Actual)</div>
            <div class="metric-value">{format_currency(agg_data['Revenue_Actual'])}</div>
            <div class="metric-delta">Budget: {format_currency(agg_data['Revenue_Budget'])} | Var: {revenue_var_pct:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📊 CM% (Contribution Margin)</div>
            <div class="metric-value">{format_percentage(agg_data['CM_Actual'])}</div>
            <div class="metric-delta">Budget vs Actual | Var: {cm_var_pct:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📈 Revenue Productivity</div>
            <div class="metric-value">{format_number(agg_data['Rev_Productivity'])}</div>
            <div class="metric-delta">Revenue per person</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 2: Productivity metrics
    col4, col5, col6 = st.columns(3)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🎯 Taggd Productivity</div>
            <div class="metric-value">{agg_data['Taggd_Productivity']:.2f}</div>
            <div class="metric-delta">Productivity ratio</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🔍 Taggd Source %</div>
            <div class="metric-value">{format_percentage(agg_data['Taggd_Source'])}</div>
            <div class="metric-delta">Source percentage</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">⏰ DSO Collection</div>
            <div class="metric-value">{agg_data['DSO']:.0f} days</div>
            <div class="metric-delta">Days Sales Outstanding</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 3: Financial metrics
    col7, col8, col9 = st.columns(3)
    
    with col7:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📋 Unbilled Amount</div>
            <div class="metric-value">{format_currency(agg_data['Unbilled'])}</div>
            <div class="metric-delta">Outstanding unbilled</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col8:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">💳 Pending Payment</div>
            <div class="metric-value">{format_currency(agg_data['Pending_Payment'])}</div>
            <div class="metric-delta">Awaiting payment</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col9:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📊 CM Forecast</div>
            <div class="metric-value">{format_percentage(agg_data['CM_Forecast'])}</div>
            <div class="metric-delta">Forecasted margin</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Charts Section
    st.markdown("## 📈 Analytics & Visualizations")
    
    # Check if we have enough data for charts
    if len(df_filtered) < 2:
        st.info("📊 Not enough data to display charts. Please select a broader filter range.")
    else:
        # Revenue Trends
        col_chart1, col_chart2 = st.columns(2)
    
        with col_chart1:
            st.markdown("### 💰 Revenue: Budget vs Actual")
            revenue_df = df_filtered.groupby('Month').agg({
                'Revenue_Budget': 'sum',
                'Revenue_Actual': 'sum',
                'Revenue_Forecast': 'sum'
            }).reset_index()
        
            fig_revenue = go.Figure()
            fig_revenue.add_trace(go.Bar(x=revenue_df['Month'], y=revenue_df['Revenue_Budget'], 
                                          name='Budget', marker_color='#667eea'))
            fig_revenue.add_trace(go.Bar(x=revenue_df['Month'], y=revenue_df['Revenue_Actual'], 
                                          name='Actual', marker_color='#764ba2'))
            fig_revenue.add_trace(go.Scatter(x=revenue_df['Month'], y=revenue_df['Revenue_Forecast'], 
                                             name='Forecast', mode='lines+markers', marker_color='#ff6b6b'))
            fig_revenue.update_layout(barmode='group', height=400)
            st.plotly_chart(fig_revenue, use_container_width=True)
    
        with col_chart2:
            st.markdown("### 📊 CM%: Forecast vs Actual")
            cm_df = df_filtered.groupby('Month').agg({
                'CM_Forecast': 'mean',
                'CM_Actual': 'mean'
            }).reset_index()
        
            fig_cm = go.Figure()
            fig_cm.add_trace(go.Bar(x=cm_df['Month'], y=cm_df['CM_Forecast']*100, 
                                    name='Forecast', marker_color='#667eea'))
            fig_cm.add_trace(go.Bar(x=cm_df['Month'], y=cm_df['CM_Actual']*100, 
                                    name='Actual', marker_color='#764ba2'))
            fig_cm.update_layout(barmode='group', yaxis_title='CM %', height=400)
            st.plotly_chart(fig_cm, use_container_width=True)
    
        # Productivity and Source
        col_chart3, col_chart4 = st.columns(2)
    
        with col_chart3:
            st.markdown("### 📈 Productivity Metrics")
            prod_df = df_filtered.groupby('Month').agg({
                'Taggd_Productivity': 'mean',
                'Taggd_Source': 'mean'
            }).reset_index()
        
            fig_prod = make_subplots(specs=[[{"secondary_y": True}]])
            fig_prod.add_trace(
                go.Bar(x=prod_df['Month'], y=prod_df['Taggd_Productivity'], 
                       name='Taggd Productivity', marker_color='#667eea'),
                secondary_y=False
            )
            fig_prod.add_trace(
                go.Scatter(x=prod_df['Month'], y=prod_df['Taggd_Source']*100, 
                           name='Source %', mode='lines+markers', marker_color='#ff6b6b'),
                secondary_y=True
            )
            fig_prod.update_yaxes(title_text="Productivity", secondary_y=False)
            fig_prod.update_yaxes(title_text="Source %", secondary_y=True)
            fig_prod.update_layout(height=400)
            st.plotly_chart(fig_prod, use_container_width=True)
    
        with col_chart4:
            st.markdown("### 💳 Financial Metrics")
            fin_df = df_filtered.groupby('Month').agg({
                'Unbilled': 'sum',
                'Pending_Payment': 'sum',
                'DSO': 'mean'
            }).reset_index()
        
            fig_fin = make_subplots(specs=[[{"secondary_y": True}]])
            fig_fin.add_trace(
                go.Bar(x=fin_df['Month'], y=fin_df['Unbilled'], 
                       name='Unbilled', marker_color='#667eea'),
                secondary_y=False
            )
            fig_fin.add_trace(
                go.Bar(x=fin_df['Month'], y=fin_df['Pending_Payment'], 
                       name='Pending Payment', marker_color='#764ba2'),
                secondary_y=False
            )
            fig_fin.add_trace(
                go.Scatter(x=fin_df['Month'], y=fin_df['DSO'], 
                           name='DSO (days)', mode='lines+markers', marker_color='#ff6b6b'),
                secondary_y=True
            )
            fig_fin.update_yaxes(title_text="Amount (Lakhs)", secondary_y=False)
            fig_fin.update_yaxes(title_text="DSO (days)", secondary_y=True)
            fig_fin.update_layout(barmode='stack', height=400)
            st.plotly_chart(fig_fin, use_container_width=True)
    
        st.markdown("---")
    
    # Correlation Matrix
    st.markdown("## 🔗 Correlation Analysis")
    st.markdown("### Relationship between key metrics")
    
    # Prepare correlation data
    corr_df = df_filtered[df_filtered['Revenue_Actual'] > 0].copy()
    corr_metrics = ['Revenue_Actual', 'CM_Actual', 'Rev_Productivity', 
                    'Taggd_Productivity', 'Taggd_Source', 'Unbilled', 
                    'Pending_Payment', 'DSO']
    
    if len(corr_df) > 0:
        corr_matrix = corr_df[corr_metrics].corr()
        
        fig_corr = px.imshow(
            corr_matrix,
            labels=dict(color="Correlation"),
            x=corr_metrics,
            y=corr_metrics,
            color_continuous_scale='RdBu',
            zmin=-1, zmax=1,
            text_auto='.2f'
        )
        fig_corr.update_layout(height=500)
        st.plotly_chart(fig_corr, use_container_width=True)
        
        # Correlation insights
        st.markdown("### 📊 Key Correlations")
        col_ins1, col_ins2, col_ins3 = st.columns(3)
        
        with col_ins1:
            rev_cm_corr = corr_matrix.loc['Revenue_Actual', 'CM_Actual']
            st.metric("Revenue ↔ CM%", f"{rev_cm_corr:.2f}", 
                     help="Correlation between Revenue and Contribution Margin")
        
        with col_ins2:
            prod_source_corr = corr_matrix.loc['Taggd_Productivity', 'Taggd_Source']
            st.metric("Productivity ↔ Source%", f"{prod_source_corr:.2f}",
                     help="Correlation between Productivity and Source percentage")
        
        with col_ins3:
            dso_pending_corr = corr_matrix.loc['DSO', 'Pending_Payment']
            st.metric("DSO ↔ Pending Payment", f"{dso_pending_corr:.2f}",
                     help="Correlation between DSO and Pending Payments")
    else:
        st.info("No data available for correlation analysis with current filters")
    
    st.markdown("---")
    
    # Comprehensive Data Table
    st.markdown("## 📋 Detailed Data Table")
    
    # Prepare table data
    table_df = df_filtered.groupby(['Month', 'Project', 'Region', 'FH', 'PH']).agg({
        'Revenue_Budget': 'sum',
        'Revenue_Actual': 'sum',
        'CM_Actual': 'mean',
        'CM_Forecast': 'mean',
        'Rev_Productivity': 'mean',
        'Taggd_Productivity': 'mean',
        'Taggd_Source': 'mean',
        'Unbilled': 'sum',
        'Pending_Payment': 'sum',
        'DSO': 'mean'
    }).reset_index()
    
    # Format for display
    table_display = table_df.copy()
    table_display['Revenue_Budget'] = table_display['Revenue_Budget'].apply(lambda x: f"₹{x:.2f}L")
    table_display['Revenue_Actual'] = table_display['Revenue_Actual'].apply(lambda x: f"₹{x:.2f}L")
    table_display['CM_Actual'] = table_display['CM_Actual'].apply(lambda x: f"{x*100:.1f}%")
    table_display['CM_Forecast'] = table_display['CM_Forecast'].apply(lambda x: f"{x*100:.1f}%")
    table_display['Rev_Productivity'] = table_display['Rev_Productivity'].apply(lambda x: f"{x:,.0f}")
    table_display['Taggd_Productivity'] = table_display['Taggd_Productivity'].apply(lambda x: f"{x:.2f}")
    table_display['Taggd_Source'] = table_display['Taggd_Source'].apply(lambda x: f"{x*100:.1f}%")
    table_display['Unbilled'] = table_display['Unbilled'].apply(lambda x: f"₹{x:.2f}L")
    table_display['Pending_Payment'] = table_display['Pending_Payment'].apply(lambda x: f"₹{x:.2f}L")
    table_display['DSO'] = table_display['DSO'].apply(lambda x: f"{x:.0f} days")
    
    st.dataframe(table_display, use_container_width=True, height=400)
    
    # Export button
    csv = table_df.to_csv(index=False)
    st.download_button(
        label="📥 Export to CSV",
        data=csv,
        file_name=f"taggd_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    # Sidebar - Data Upload
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 📤 Data Upload")
    uploaded_file = st.sidebar.file_uploader("Upload Excel file", type=['xlsx'])
    if uploaded_file:
        st.sidebar.success("✅ File uploaded! Dashboard will refresh.")
        st.cache_data.clear()
        st.rerun()

if __name__ == "__main__":
    main()
