import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np
import sqlite3
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="Executive Dashboard - Taggd Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stMetric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stMetric label { color: white !important; font-size: 14px !important; }
    .stMetric [data-testid="stMetricValue"] { color: white !important; font-size: 32px !important; font-weight: bold !important; }
    .stMetric [data-testid="stMetricDelta"] { color: white !important; }
    h1 { color: #667eea; font-size: 42px !important; }
    h2 { color: #764ba2; font-size: 28px !important; }
    h3 { color: #667eea; font-size: 20px !important; }
    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #667eea 0%, #764ba2 100%); }
    div[data-testid="stSidebar"] * { color: white !important; }
</style>
""", unsafe_allow_html=True)

# Format currency in Indian Lakhs/Crores
def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0 L"
    
    lakhs = value / 1  # Data is already in Lakhs
    if lakhs >= 100:
        crores = lakhs / 100
        return f"₹{crores:.2f} Cr"
    else:
        return f"₹{lakhs:.2f} L"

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
        'productivity': pd.read_excel(file_path, sheet_name='Taggd Productivity'),
        'dso': pd.read_excel(file_path, sheet_name='Taggd DSO Collection'),
        'pending': pd.read_excel(file_path, sheet_name='Taggd Pending Payment'),
        'unbilled': pd.read_excel(file_path, sheet_name='Taggd Unbilled'),
    }
    
    return sheets

# Transform wide data to long format
def transform_to_long(df, value_name='Value'):
    # Get month columns (all columns except Project, Region, FH, PH, FY Total)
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
    
    # Transform data
    budget_long = transform_to_long(sheets['budget'], 'Budget')
    forecast_long = transform_to_long(sheets['forecast'], 'Forecast')
    actual_long = transform_to_long(sheets['actual'], 'Actual')
    cm_actual_long = transform_to_long(sheets['cm_actual'], 'CM_Actual')
    productivity_long = transform_to_long(sheets['productivity'], 'Productivity')
    
    # Merge all data
    df = budget_long.merge(forecast_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(actual_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(cm_actual_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    df = df.merge(productivity_long, on=['Project', 'Region', 'FH', 'PH', 'Month'], how='outer')
    
    # Add Quarter
    df['Quarter'] = df['Month'].apply(get_quarter)
    
    # Fill NaN with 0
    df = df.fillna(0)
    
    # Sidebar filters
    st.sidebar.markdown("## 🏢 Taggd Analytics")
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🎯 Filters")
    
    # Period filter
    period = st.sidebar.selectbox(
        "📅 Period",
        ['Monthly', 'Quarterly', 'YTD'],
        index=0
    )
    
    # Month/Quarter selection based on period
    if period == 'Monthly':
        month_options = ['All'] + sorted(df['Month'].unique().tolist())
        selected_month = st.sidebar.selectbox("📆 Month", month_options)
    else:
        selected_month = 'All'
    
    if period == 'Quarterly':
        quarter_options = ['All'] + sorted(df['Quarter'].unique().tolist())
        selected_quarter = st.sidebar.selectbox("📊 Quarter", quarter_options)
    else:
        selected_quarter = 'All'
    
    # Region filter
    regions = ['All'] + sorted(df['Region'].unique().tolist())
    selected_region = st.sidebar.selectbox("🌍 Region", regions)
    
    # PH filter (Practice Head)
    ph_list = ['All'] + sorted(df['PH'].unique().tolist())
    selected_ph = st.sidebar.selectbox("👤 PH (Practice Head)", ph_list)
    
    # FH filter (Function Head)
    fh_list = ['All'] + sorted(df['FH'].unique().tolist())
    selected_fh = st.sidebar.selectbox("💼 FH (Function Head)", fh_list)
    
    # Project filter
    projects = ['All'] + sorted(df['Project'].unique().tolist())
    selected_project = st.sidebar.selectbox("🏗️ Project", projects)
    
    # Apply filters
    df_filtered = df.copy()
    
    if selected_month != 'All':
        df_filtered = df_filtered[df_filtered['Month'] == selected_month]
    
    if selected_quarter != 'All':
        df_filtered = df_filtered[df_filtered['Quarter'] == selected_quarter]
    
    if selected_region != 'All':
        df_filtered = df_filtered[df_filtered['Region'] == selected_region]
    
    if selected_ph != 'All':
        df_filtered = df_filtered[df_filtered['PH'] == selected_ph]
    
    if selected_fh != 'All':
        df_filtered = df_filtered[df_filtered['FH'] == selected_fh]
    
    if selected_project != 'All':
        df_filtered = df_filtered[df_filtered['Project'] == selected_project]
    
    # File upload section
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 📤 Upload New Data")
    uploaded_file = st.sidebar.file_uploader("Choose Excel file", type=['xlsx', 'xls'])
    
    if uploaded_file:
        st.sidebar.success(f"✅ File uploaded: {uploaded_file.name}")
        if st.sidebar.button("🔄 Process Upload"):
            try:
                # Save uploaded file
                with open('/home/user/uploaded_files/New Dashboard Data.xlsx', 'wb') as f:
                    f.write(uploaded_file.getvalue())
                st.sidebar.success("✅ Data updated! Refreshing...")
                st.cache_data.clear()
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"❌ Error: {str(e)}")
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Dashboard"):
        st.cache_data.clear()
        st.rerun()
    
    # Calculate KPIs
    total_budget = df_filtered['Budget'].sum()
    total_forecast = df_filtered['Forecast'].sum()
    total_actual = df_filtered['Actual'].sum()
    avg_cm = df_filtered['CM_Actual'].mean() if df_filtered['CM_Actual'].sum() != 0 else 0
    avg_productivity = df_filtered['Productivity'].mean()
    
    # Calculate variances
    budget_var_pct = ((total_actual - total_budget) / total_budget * 100) if total_budget != 0 else 0
    forecast_var_pct = ((total_actual - total_forecast) / total_forecast * 100) if total_forecast != 0 else 0
    
    # Display KPI Cards
    st.markdown("## 📊 Key Performance Indicators")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="💰 Budget",
            value=format_currency(total_budget),
            delta=None
        )
    
    with col2:
        st.metric(
            label="📈 Forecast",
            value=format_currency(total_forecast),
            delta=f"{forecast_var_pct:.1f}% vs Budget"
        )
    
    with col3:
        st.metric(
            label="✅ Actual Revenue",
            value=format_currency(total_actual),
            delta=f"{budget_var_pct:.1f}% vs Budget"
        )
    
    with col4:
        st.metric(
            label="📊 CM%",
            value=f"{avg_cm:.1f}%",
            delta=None
        )
    
    with col5:
        st.metric(
            label="📈 Productivity",
            value=f"{avg_productivity:.1f}",
            delta=None
        )
    
    st.markdown("---")
    
    # Charts section
    if len(df_filtered) > 0:
        # Create tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Revenue Analysis", "📊 Regional View", "👥 Team Performance", "📋 Detailed Data"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 📈 Budget vs Forecast vs Actual")
                comparison_data = pd.DataFrame({
                    'Category': ['Budget', 'Forecast', 'Actual'],
                    'Revenue': [total_budget, total_forecast, total_actual]
                })
                
                fig = px.bar(
                    comparison_data,
                    x='Category',
                    y='Revenue',
                    color='Category',
                    color_discrete_map={
                        'Budget': '#60a5fa',
                        'Forecast': '#fbbf24',
                        'Actual': '#22c55e'
                    },
                    text='Revenue'
                )
                fig.update_traces(texttemplate='%{text:.2f}L', textposition='outside')
                fig.update_layout(yaxis_title="Revenue (₹ Lakhs)", showlegend=False, height=400)
                st.plotly_chart(fig, use_column_width=True)
            
            with col2:
                st.markdown("### 📊 Monthly Trend")
                monthly_data = df_filtered.groupby('Month').agg({
                    'Budget': 'sum',
                    'Forecast': 'sum',
                    'Actual': 'sum'
                }).reset_index()
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=monthly_data['Month'], y=monthly_data['Budget'], name='Budget', mode='lines+markers', line=dict(color='#60a5fa', width=2)))
                fig.add_trace(go.Scatter(x=monthly_data['Month'], y=monthly_data['Forecast'], name='Forecast', mode='lines+markers', line=dict(color='#fbbf24', width=2)))
                fig.add_trace(go.Scatter(x=monthly_data['Month'], y=monthly_data['Actual'], name='Actual', mode='lines+markers', line=dict(color='#22c55e', width=2)))
                fig.update_layout(yaxis_title="Revenue (₹ Lakhs)", hovermode='x unified', height=400)
                st.plotly_chart(fig, use_column_width=True)
        
        with tab2:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🌍 Revenue by Region")
                region_data = df_filtered.groupby('Region').agg({
                    'Budget': 'sum',
                    'Actual': 'sum'
                }).reset_index()
                
                fig = go.Figure(data=[
                    go.Bar(name='Budget', x=region_data['Region'], y=region_data['Budget'], marker_color='#60a5fa'),
                    go.Bar(name='Actual', x=region_data['Region'], y=region_data['Actual'], marker_color='#22c55e')
                ])
                fig.update_layout(barmode='group', yaxis_title="Revenue (₹ Lakhs)", height=400)
                st.plotly_chart(fig, use_column_width=True)
            
            with col2:
                st.markdown("### 📊 CM% by Region")
                cm_region = df_filtered.groupby('Region')['CM_Actual'].mean().reset_index()
                
                fig = px.bar(cm_region, x='Region', y='CM_Actual', color='CM_Actual', 
                            color_continuous_scale='Viridis', text='CM_Actual')
                fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                fig.update_layout(yaxis_title="CM%", showlegend=False, height=400)
                st.plotly_chart(fig, use_column_width=True)
        
        with tab3:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 👤 Top 10 PH by Actual Revenue")
                ph_data = df_filtered.groupby('PH')['Actual'].sum().sort_values(ascending=False).head(10).reset_index()
                
                fig = px.bar(ph_data, x='Actual', y='PH', orientation='h', 
                            color='Actual', color_continuous_scale='Blues', text='Actual')
                fig.update_traces(texttemplate='%{text:.2f}L', textposition='outside')
                fig.update_layout(xaxis_title="Revenue (₹ Lakhs)", yaxis_title="Practice Head", height=400)
                st.plotly_chart(fig, use_column_width=True)
            
            with col2:
                st.markdown("### 💼 Top 10 Projects by Revenue")
                project_data = df_filtered.groupby('Project')['Actual'].sum().sort_values(ascending=False).head(10).reset_index()
                
                fig = px.bar(project_data, x='Actual', y='Project', orientation='h',
                            color='Actual', color_continuous_scale='Greens', text='Actual')
                fig.update_traces(texttemplate='%{text:.2f}L', textposition='outside')
                fig.update_layout(xaxis_title="Revenue (₹ Lakhs)", yaxis_title="Project", height=400)
                st.plotly_chart(fig, use_column_width=True)
        
        with tab4:
            st.markdown("### 📋 Detailed Data Table")
            
            # Prepare display data
            display_df = df_filtered[['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter', 'Budget', 'Forecast', 'Actual', 'CM_Actual', 'Productivity']].copy()
            
            # Format currency columns
            display_df['Budget'] = display_df['Budget'].apply(lambda x: f"₹{x:.2f}L")
            display_df['Forecast'] = display_df['Forecast'].apply(lambda x: f"₹{x:.2f}L")
            display_df['Actual'] = display_df['Actual'].apply(lambda x: f"₹{x:.2f}L")
            display_df['CM_Actual'] = display_df['CM_Actual'].apply(lambda x: f"{x:.1f}%")
            display_df['Productivity'] = display_df['Productivity'].apply(lambda x: f"{x:.1f}")
            
            # Display table
            st.dataframe(display_df, height=600)
            
            # Export buttons
            col1, col2 = st.columns(2)
            
            with col1:
                csv = df_filtered.to_csv(index=False)
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv,
                    file_name=f"taggd_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                # Create Excel file
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df_filtered.to_excel(writer, sheet_name='Dashboard Data', index=False)
                excel_data = output.getvalue()
                
                st.download_button(
                    label="📥 Download as Excel",
                    data=excel_data,
                    file_name=f"taggd_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    
    else:
        st.warning("⚠️ No data available for the selected filters. Please adjust your filter criteria.")
    
    # Footer
    st.markdown("---")
    st.markdown(f"""
    **Data Summary:** {len(df_filtered):,} records | **Projects:** {df_filtered['Project'].nunique()} | 
    **Regions:** {df_filtered['Region'].nunique()} | **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 
    **Version:** 2.0 Executive Dashboard
    """)

if __name__ == "__main__":
    main()
