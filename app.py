import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Executive Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Indian styling
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stMetric label {
        color: white !important;
        font-size: 14px !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: white !important;
        font-size: 32px !important;
        font-weight: bold !important;
    }
    .stMetric [data-testid="stMetricDelta"] {
        color: white !important;
    }
    h1 {
        color: #667eea;
        font-size: 42px !important;
    }
    h2 {
        color: #764ba2;
        font-size: 28px !important;
    }
    h3 {
        color: #667eea;
        font-size: 20px !important;
    }
</style>
""", unsafe_allow_html=True)

# Database connection
@st.cache_resource
def get_connection():
    return sqlite3.connect('dashboard.db', check_same_thread=False)

# Format currency in Indian Lakhs/Crores
def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0 L"
    
    lakhs = value / 100000
    if lakhs >= 100:
        crores = lakhs / 100
        return f"₹{crores:.2f} Cr"
    else:
        return f"₹{lakhs:.2f} L"

# Format percentage
def format_percent(value):
    if pd.isna(value):
        return "0.0%"
    if value < 1:
        value = value * 100
    return f"{value:.1f}%"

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

# Load data
@st.cache_data(ttl=300)
def load_data():
    conn = get_connection()
    query = "SELECT * FROM financial_data ORDER BY id"
    df = pd.read_sql_query(query, conn)
    return df

# Get filter options
@st.cache_data(ttl=300)
def get_filter_options():
    conn = get_connection()
    
    regions = pd.read_sql_query("SELECT DISTINCT region FROM financial_data WHERE region IS NOT NULL ORDER BY region", conn)['region'].tolist()
    region_heads = pd.read_sql_query("SELECT DISTINCT region_head FROM financial_data WHERE region_head IS NOT NULL ORDER BY region_head", conn)['region_head'].tolist()
    practice_heads = pd.read_sql_query("SELECT DISTINCT practice_head FROM financial_data WHERE practice_head IS NOT NULL ORDER BY practice_head", conn)['practice_head'].tolist()
    clients = pd.read_sql_query("SELECT DISTINCT client FROM financial_data WHERE client IS NOT NULL ORDER BY client", conn)['client'].tolist()
    months = pd.read_sql_query("SELECT DISTINCT month FROM financial_data WHERE month IS NOT NULL ORDER BY month", conn)['month'].tolist()
    
    return {
        'regions': regions,
        'region_heads': region_heads,
        'practice_heads': practice_heads,
        'clients': clients,
        'months': months
    }

# Calculate KPIs
def calculate_kpis(df, period='monthly'):
    if len(df) == 0:
        return {
            'revenue': {'actual': 0, 'budget': 0, 'forecast': 0, 'variance_pct': 0},
            'cm': {'actual': 0, 'budget': 0, 'forecast': 0, 'variance_pct': 0},
            'productivity': {'actual': 0, 'target': 0, 'variance_pct': 0},
            'attrition': {'actual': 0, 'count': 0}
        }
    
    # Sort by month (latest first)
    df_sorted = df.sort_values('month', ascending=False)
    
    if period == 'monthly':
        df_period = df_sorted.head(1)
    elif period == 'quarterly':
        df_period = df_sorted.head(3)
    elif period == 'half-yearly':
        df_period = df_sorted.head(6)
    else:  # YTD
        df_period = df_sorted.head(12)
    
    kpis = {
        'revenue': {
            'actual': df_period['actual_revenue'].sum(),
            'budget': df_period['budget_revenue'].sum(),
            'forecast': df_period['forecast_revenue'].sum(),
        },
        'cm': {
            'actual': df_period['actual_cm_percent'].mean(),
            'budget': df_period['budget_cm_percent'].mean(),
            'forecast': df_period['forecast_cm_percent'].mean(),
        },
        'productivity': {
            'actual': df_period['actual_productivity'].mean(),
            'target': df_period['target_productivity'].mean(),
        },
        'attrition': {
            'actual': df_period['attrition_percentage'].mean(),
            'count': df_period['attrition_count'].sum()
        }
    }
    
    # Calculate variances
    kpis['revenue']['variance_pct'] = ((kpis['revenue']['actual'] - kpis['revenue']['budget']) / kpis['revenue']['budget'] * 100) if kpis['revenue']['budget'] != 0 else 0
    kpis['cm']['variance_pct'] = (kpis['cm']['actual'] - kpis['cm']['budget']) * 100 if kpis['cm']['budget'] != 0 else 0
    kpis['productivity']['variance_pct'] = ((kpis['productivity']['actual'] - kpis['productivity']['target']) / kpis['productivity']['target'] * 100) if kpis['productivity']['target'] != 0 else 0
    
    return kpis

# Main app
def main():
    # Header with greeting
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"# 🏢 Executive Dashboard")
        st.markdown(f"### {get_greeting()} Financial & Operational Analytics")
    with col2:
        st.markdown("### ")
        st.markdown("**Admin User** 👤")
    
    st.markdown("---")
    
    # Sidebar filters
    st.sidebar.markdown("## 🏢 Company Logo")
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🎯 Filters")
    
    # Load filter options
    filter_options = get_filter_options()
    
    # Period filter
    period = st.sidebar.selectbox(
        "📅 Period",
        ['Monthly', 'Quarterly', 'Half-Yearly', 'YTD'],
        index=0
    )
    
    # Region filter
    region = st.sidebar.selectbox(
        "🌍 Region",
        ['All'] + filter_options['regions']
    )
    
    # Region Head filter
    region_head = st.sidebar.selectbox(
        "👤 Region Head",
        ['All'] + filter_options['region_heads']
    )
    
    # Practice Head filter
    practice_head = st.sidebar.selectbox(
        "💼 Practice Head",
        ['All'] + filter_options['practice_heads']
    )
    
    # Client filter
    client = st.sidebar.selectbox(
        "🏢 Client",
        ['All'] + filter_options['clients']
    )
    
    # Month filter
    month = st.sidebar.selectbox(
        "📆 Month",
        ['All'] + filter_options['months']
    )
    
    # Theme selector
    st.sidebar.markdown("---")
    theme = st.sidebar.selectbox(
        "🎨 Theme",
        ['Purple Gradient', 'Ocean Blue', 'Emerald Green', 'Sunset Orange', 'Rose Pink']
    )
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    # Load and filter data
    df = load_data()
    
    # Apply filters
    if region != 'All':
        df = df[df['region'] == region]
    if region_head != 'All':
        df = df[df['region_head'] == region_head]
    if practice_head != 'All':
        df = df[df['practice_head'] == practice_head]
    if client != 'All':
        df = df[df['client'] == client]
    if month != 'All':
        df = df[df['month'] == month]
    
    # Calculate KPIs
    period_map = {
        'Monthly': 'monthly',
        'Quarterly': 'quarterly',
        'Half-Yearly': 'half-yearly',
        'YTD': 'ytd'
    }
    kpis = calculate_kpis(df, period_map[period])
    
    # Display KPI Cards
    st.markdown("## 📊 Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Revenue",
            value=format_currency(kpis['revenue']['actual']),
            delta=f"{kpis['revenue']['variance_pct']:.1f}% vs Budget"
        )
        st.caption(f"Budget: {format_currency(kpis['revenue']['budget'])}")
        st.caption(f"Forecast: {format_currency(kpis['revenue']['forecast'])}")
    
    with col2:
        st.metric(
            label="📊 CM%",
            value=format_percent(kpis['cm']['actual']),
            delta=f"{kpis['cm']['variance_pct']:.1f}% vs Budget"
        )
        st.caption(f"Budget: {format_percent(kpis['cm']['budget'])}")
        st.caption(f"Forecast: {format_percent(kpis['cm']['forecast'])}")
    
    with col3:
        st.metric(
            label="📈 Productivity",
            value=f"{kpis['productivity']['actual']:.1f}",
            delta=f"{kpis['productivity']['variance_pct']:.1f}% vs Target"
        )
        st.caption(f"Target: {kpis['productivity']['target']:.1f}")
    
    with col4:
        st.metric(
            label="👥 Attrition",
            value=format_percent(kpis['attrition']['actual']),
            delta=f"{int(kpis['attrition']['count'])} employees",
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    # Charts
    if len(df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Revenue Trend")
            
            # Sort by month for trend
            df_trend = df.sort_values('month')
            revenue_data = df_trend.groupby('month').agg({
                'budget_revenue': 'sum',
                'forecast_revenue': 'sum',
                'actual_revenue': 'sum'
            }).reset_index().tail(12)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=revenue_data['month'],
                y=revenue_data['budget_revenue'] / 100000,
                name='Budget',
                mode='lines+markers',
                line=dict(color='#60a5fa', width=2)
            ))
            fig.add_trace(go.Scatter(
                x=revenue_data['month'],
                y=revenue_data['forecast_revenue'] / 100000,
                name='Forecast',
                mode='lines+markers',
                line=dict(color='#fbbf24', width=2)
            ))
            fig.add_trace(go.Scatter(
                x=revenue_data['month'],
                y=revenue_data['actual_revenue'] / 100000,
                name='Actual',
                mode='lines+markers',
                line=dict(color='#22c55e', width=2)
            ))
            fig.update_layout(
                yaxis_title="Revenue (₹ Lakhs)",
                xaxis_title="Month",
                hovermode='x unified',
                height=400
            )
            st.plotly_chart(fig, use_column_width=True)
        
        with col2:
            st.markdown("### 📊 Budget vs Forecast vs Actual")
            
            comparison_data = pd.DataFrame({
                'Category': ['Budget', 'Forecast', 'Actual'],
                'Revenue': [
                    kpis['revenue']['budget'] / 100000,
                    kpis['revenue']['forecast'] / 100000,
                    kpis['revenue']['actual'] / 100000
                ]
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
            fig.update_traces(texttemplate='₹%{text:.2f}L', textposition='outside')
            fig.update_layout(
                yaxis_title="Revenue (₹ Lakhs)",
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig, use_column_width=True)
        
        # Second row of charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Productivity & PPC Trends")
            
            productivity_data = df_trend.groupby('month').agg({
                'actual_productivity': 'mean',
                'actual_ppc': 'mean'
            }).reset_index().tail(12)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=productivity_data['month'],
                y=productivity_data['actual_productivity'],
                name='Productivity',
                mode='lines+markers',
                line=dict(color='#a855f7', width=2),
                yaxis='y'
            ))
            fig.add_trace(go.Scatter(
                x=productivity_data['month'],
                y=productivity_data['actual_ppc'],
                name='PPC',
                mode='lines+markers',
                line=dict(color='#ec4899', width=2),
                yaxis='y2'
            ))
            fig.update_layout(
                yaxis=dict(title="Productivity", side='left'),
                yaxis2=dict(title="PPC", overlaying='y', side='right'),
                hovermode='x unified',
                height=400
            )
            st.plotly_chart(fig, use_column_width=True)
        
        with col2:
            st.markdown("### 📊 DSO & Headcount")
            
            dso_data = df_trend.groupby('month').agg({
                'dso': 'mean',
                'actual_hc': 'sum'
            }).reset_index().tail(12)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dso_data['month'],
                y=dso_data['dso'],
                name='DSO',
                mode='lines+markers',
                line=dict(color='#ef4444', width=2),
                yaxis='y'
            ))
            fig.add_trace(go.Bar(
                x=dso_data['month'],
                y=dso_data['actual_hc'],
                name='Headcount',
                marker_color='#22c55e',
                yaxis='y2'
            ))
            fig.update_layout(
                yaxis=dict(title="DSO (Days)", side='left'),
                yaxis2=dict(title="Headcount", overlaying='y', side='right'),
                hovermode='x unified',
                height=400
            )
            st.plotly_chart(fig, use_column_width=True)
        
        st.markdown("---")
        
        # Comprehensive KPI Table
        st.markdown("### 📋 Comprehensive KPI Analysis")
        
        # Calculate metrics for all periods
        periods = ['monthly', 'quarterly', 'half-yearly', 'ytd']
        period_labels = ['Monthly', 'Quarterly', 'Half-Yearly', 'YTD']
        
        table_data = []
        for p, label in zip(periods, period_labels):
            kpi = calculate_kpis(df, p)
            
            # Revenue
            table_data.append({
                'Period': label,
                'KPI': 'Revenue',
                'Budget': format_currency(kpi['revenue']['budget']),
                'Forecast': format_currency(kpi['revenue']['forecast']),
                'Actual': format_currency(kpi['revenue']['actual']),
                'Budget Var %': f"{kpi['revenue']['variance_pct']:.1f}%"
            })
            
            # CM%
            table_data.append({
                'Period': label,
                'KPI': 'CM%',
                'Budget': format_percent(kpi['cm']['budget']),
                'Forecast': format_percent(kpi['cm']['forecast']),
                'Actual': format_percent(kpi['cm']['actual']),
                'Budget Var %': f"{kpi['cm']['variance_pct']:.1f}%"
            })
            
            # Productivity
            table_data.append({
                'Period': label,
                'KPI': 'Productivity',
                'Budget': '-',
                'Forecast': '-',
                'Actual': f"{kpi['productivity']['actual']:.1f}",
                'Budget Var %': f"{kpi['productivity']['variance_pct']:.1f}%"
            })
            
            # Attrition
            table_data.append({
                'Period': label,
                'KPI': 'Attrition',
                'Budget': '-',
                'Forecast': '-',
                'Actual': format_percent(kpi['attrition']['actual']),
                'Budget Var %': f"{int(kpi['attrition']['count'])} employees"
            })
        
        table_df = pd.DataFrame(table_data)
        st.dataframe(table_df, height=600)
        
        # Export button
        csv = table_df.to_csv(index=False)
        st.download_button(
            label="📥 Download KPI Report (CSV)",
            data=csv,
            file_name=f"kpi_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            # Auto-width
        )
    
    else:
        st.warning("⚠️ No data available for the selected filters. Please adjust your filter criteria.")
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Data Records:** {len(df):,} | **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | **Version:** 3.0 Streamlit")

if __name__ == "__main__":
    main()
