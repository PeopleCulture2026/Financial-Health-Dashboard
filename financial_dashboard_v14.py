"""
Financial Health Dashboard V14 - Fresh Build
Built from scratch based on new Excel structure with 18 sheets
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="Financial Health Dashboard V14",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM CSS
# ============================================================================
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 10px 0;
        color: white;
        height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        cursor: pointer;
        transition: transform 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    .metric-card-green {
        background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%);
    }
    
    .metric-card-red {
        background: linear-gradient(135deg, #ff6b6b 0%, #c92a2a 100%);
    }
    
    .metric-card-amber {
        background: linear-gradient(135deg, #ffd43b 0%, #f59f00 100%);
    }
    
    .metric-title {
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        opacity: 0.9;
    }
    
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        margin: 8px 0;
    }
    
    .metric-delta {
        font-size: 12px;
        opacity: 0.85;
    }
    
    .variance-positive { color: #51cf66; font-weight: bold; }
    .variance-negative { color: #ff6b6b; font-weight: bold; }
    .variance-neutral { color: #ffd43b; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def convert_datetime_columns(df):
    """Convert datetime columns to readable format"""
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

def non_zero_mean(series):
    """Calculate mean excluding zeros, blanks, and negative values"""
    clean_series = series[(series > 0) & (series.notna())]
    if len(clean_series) == 0:
        return 0
    return clean_series.mean()

def safe_column_sum(df, column_name, default=0):
    """Safely sum column, return default if doesn't exist"""
    try:
        if column_name in df.columns:
            return df[column_name].sum()
        return default
    except:
        return default

def safe_column_mean(df, column_name, default=0):
    """Safely get mean of column"""
    try:
        if column_name in df.columns:
            return df[column_name].mean()
        return default
    except:
        return default

def format_currency(value):
    """Format currency in lakhs"""
    if pd.isna(value) or value == 0:
        return "₹0.00L"
    return f"₹{value:.2f}L"

def format_percentage(value):
    """Format percentage"""
    if pd.isna(value):
        return "0.0%"
    return f"{value:.1f}%"

def format_number(value, decimals=0):
    """Format number with specified decimals"""
    if pd.isna(value):
        return "0"
    return f"{value:.{decimals}f}"

def get_quarter(month):
    """Get quarter from month name"""
    q_mapping = {
        "Apr'25": "Q1", "May'25": "Q1", "Jun'25": "Q1",
        "Jul'25": "Q2", "Aug'25": "Q2", "Sep'25": "Q2",
        "Oct'25": "Q3", "Nov'25": "Q3", "Dec'25": "Q3",
        "Jan'26": "Q4", "Feb'26": "Q4", "Mar'26": "Q4"
    }
    return q_mapping.get(month, "Q1")

def calculate_variance(actual, target):
    """Calculate variance and percentage"""
    if pd.isna(actual) or pd.isna(target) or target == 0:
        return 0, 0
    variance = actual - target
    variance_pct = (variance / target) * 100
    return variance, variance_pct

def get_rag_status(variance_pct, inverse=False):
    """Get RAG status based on variance percentage"""
    if inverse:
        # For metrics where lower is better (like PPC)
        if variance_pct <= -5:
            return "green"
        elif variance_pct < 5:
            return "amber"
        else:
            return "red"
    else:
        # For metrics where higher is better
        if variance_pct >= 5:
            return "green"
        elif variance_pct > -5:
            return "amber"
        else:
            return "red"


def export_to_excel(df, filename="data_export.xlsx"):
    """Export DataFrame to Excel format for download"""
    from io import BytesIO
    import pandas as pd
    
    output = BytesIO()
    
    # Create Excel writer with openpyxl engine
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Write main data
        df.to_excel(writer, sheet_name='Data', index=False)
        
        # Auto-adjust column widths
        worksheet = writer.sheets['Data']
        for idx, col in enumerate(df.columns):
            max_length = max(
                df[col].astype(str).apply(len).max(),
                len(str(col))
            ) + 2
            worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 50)
    
    output.seek(0)
    return output


# ============================================================================
# DATA LOADING
# ============================================================================

@st.cache_data(ttl=600)

def show_drilldown_with_export(df_drilldown, metric_name):
    """Show drill-down data with Excel export option"""
    st.subheader(f"📊 {metric_name} - Detailed Breakdown")
    
    # Display data
    st.dataframe(df_drilldown, use_container_width=True, height=400)
    
    # Export button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        # CSV Export (existing functionality)
        csv = df_drilldown.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"{metric_name.replace(' ', '_')}_breakdown.csv",
            mime="text/csv"
        )
    
    with col2:
        # Excel Export (NEW)
        try:
            excel_file = export_to_excel(df_drilldown, f"{metric_name.replace(' ', '_')}_breakdown.xlsx")
            st.download_button(
                label="📊 Download Excel",
                data=excel_file,
                file_name=f"{metric_name.replace(' ', '_')}_breakdown.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except Exception as e:
            st.error(f"Excel export error: {str(e)}")
    
    st.markdown("---")


def load_data():
    """Load all sheets from Excel file"""
    file_path = '/home/user/uploaded_files/New Dashboard Data - V1.xlsx'
    
    try:
        sheets = {}
        xl = pd.ExcelFile(file_path, engine='openpyxl')
        
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
            df = convert_datetime_columns(df)
            sheets[sheet_name] = df
        
        return sheets
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

def transform_to_long(df, value_name='Value'):
    """Transform wide format to long format"""
    month_cols = [col for col in df.columns if "'" in str(col) and 'Total' not in str(col)]
    id_cols = ['Project', 'Region', 'FH', 'PH']
    existing_id_cols = [col for col in id_cols if col in df.columns]
    
    if not month_cols:
        return df
    
    df_long = df.melt(
        id_vars=existing_id_cols,
        value_vars=month_cols,
        var_name='Month',
        value_name=value_name
    )
    return df_long

# ============================================================================
# MAIN DASHBOARD
# ============================================================================

def main():
    """Main dashboard function"""
    
    # Initialize session state for drill-down
    if 'show_drilldown' not in st.session_state:
        st.session_state.show_drilldown = False
    if 'drilldown_metric' not in st.session_state:
        st.session_state.drilldown_metric = None
    if 'drilldown_data' not in st.session_state:
        st.session_state.drilldown_data = None
    
    # Load data
    sheets = load_data()
    
    if sheets is None:
        st.error("Failed to load data. Please check the file path.")
        return
    
    # ========================================================================
    # SIDEBAR - FILTERS
    # ========================================================================
    st.sidebar.title("📊 Dashboard Filters")

    # ========================================================================
    # EXCEL EXPORT
    # ========================================================================
    st.sidebar.markdown("### 📥 Data Export")
    
    if st.sidebar.button("📊 Download Current View as Excel", use_container_width=True):
        try:
            # Prepare export data
            export_df = df_filtered.copy()
            
            # Convert to readable format
            export_df = export_df.round(2)
            
            # Generate Excel file
            excel_file = export_to_excel(export_df, f"financial_data_{period_label.replace(' ', '_')}.xlsx")
            
            st.sidebar.download_button(
                label="💾 Download Excel File",
                data=excel_file,
                file_name=f"financial_data_{period_label.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
            st.sidebar.success("✅ Excel file ready for download!")
        except Exception as e:
            st.sidebar.error(f"Error generating Excel: {str(e)}")
    
    st.sidebar.markdown("---")
    
    
    # Load Project_Code sheet for Vertical filter
    df_project_code = sheets.get('Project_Code', pd.DataFrame())
    
    # Build merged dataset
    data_dict = {}
    for sheet_name, df in sheets.items():
        if sheet_name != 'Project_Code' and len(df) > 0:
            df_long = transform_to_long(df, value_name=sheet_name)
            data_dict[sheet_name] = df_long
    
    # Merge all data
    if len(data_dict) == 0:
        st.error("No data available")
        return
    
    # Start with first sheet
    first_sheet = list(data_dict.keys())[0]
    df = data_dict[first_sheet].copy()
    
    # Merge remaining sheets
    for sheet_name, df_sheet in data_dict.items():
        if sheet_name != first_sheet:
            df = df.merge(
                df_sheet,
                on=['Project', 'Region', 'FH', 'PH', 'Month'],
                how='outer'
            )
    
    # Fill NaN with 0
    df = df.fillna(0)
    
    # Add Vertical column from Project_Code
    if not df_project_code.empty:
        df = df.merge(
            df_project_code[['Project', 'Vertical']],
            on='Project',
            how='left'
        )
        df['Vertical'] = df['Vertical'].fillna('Unknown')
    else:
        df['Vertical'] = 'Unknown'
    
    # Add Quarter
    df['Quarter'] = df['Month'].apply(get_quarter)
    
    # Convert numeric columns
    numeric_cols = [col for col in df.columns if col not in ['Project', 'Region', 'FH', 'PH', 'Month', 'Quarter', 'Vertical']]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # ========================================================================
    # Period Selection
    # ========================================================================
    st.sidebar.markdown("### 📅 Period View")
    period_type = st.sidebar.selectbox(
        "Select Period",
        ["Monthly", "Quarterly", "QTD", "YTD", "Annually"],
        index=0
    )
    
    # Month/Quarter selection based on period type
    selected_months = []
    selected_quarter = None
    
    if period_type == "Monthly":
        month_options = sorted(df['Month'].unique())
        selected_month = st.sidebar.selectbox("Select Month", month_options, index=0)
        selected_months = [selected_month]
        period_label = selected_month
        
    elif period_type == "Quarterly":
        quarter_options = ["Q1", "Q2", "Q3", "Q4"]
        selected_quarter = st.sidebar.selectbox("Select Quarter", quarter_options, index=0)
        selected_months = df[df['Quarter'] == selected_quarter]['Month'].unique().tolist()
        period_label = selected_quarter
        
    elif period_type == "QTD":
        quarter_options = ["Q1", "Q2", "Q3", "Q4"]
        selected_quarter = st.sidebar.selectbox("Select Quarter", quarter_options, index=0)
        # QTD: Include all months up to current quarter
        all_months = ["Apr'25", "May'25", "Jun'25", "Jul'25", "Aug'25", "Sep'25", 
                      "Oct'25", "Nov'25", "Dec'25", "Jan'26", "Feb'26", "Mar'26"]
        quarter_map = {"Q1": 2, "Q2": 5, "Q3": 8, "Q4": 11}  # Index up to
        selected_months = all_months[:quarter_map[selected_quarter] + 1]
        period_label = f"{selected_quarter} QTD"
        
    elif period_type == "YTD":
        selected_months = df['Month'].unique().tolist()
        period_label = "YTD"
        
    else:  # Annually
        selected_months = df['Month'].unique().tolist()
        period_label = "FY'26"
    
    # ========================================================================
    # Dimension Filters
    # ========================================================================
    st.sidebar.markdown("### 🎯 Dimension Filters")
    
    # Vertical Filter
    vertical_list = [str(x) for x in df['Vertical'].unique() if pd.notna(x)]
    vertical_options = ['All'] + sorted(vertical_list)
    selected_vertical = st.sidebar.selectbox("Vertical", vertical_options, index=0)
    
    # Region Filter
    region_list = [str(x) for x in df['Region'].unique() if pd.notna(x)]
    region_options = ['All'] + sorted(region_list)
    selected_region = st.sidebar.selectbox("Region", region_options, index=0)
    
    # FH Filter
    fh_list = [str(x) for x in df['FH'].unique() if pd.notna(x)]
    fh_options = ['All'] + sorted(fh_list)
    selected_fh = st.sidebar.selectbox("Regional Head (FH)", fh_options, index=0)
    
    # PH Filter
    ph_list = [str(x) for x in df['PH'].unique() if pd.notna(x)]
    ph_options = ['All'] + sorted(ph_list)
    selected_ph = st.sidebar.selectbox("Practice Head (PH)", ph_options, index=0)
    
    # Project Filter
    project_list = [str(x) for x in df['Project'].unique() if pd.notna(x)]
    project_options = ['All'] + sorted(project_list)
    selected_project = st.sidebar.selectbox("Project", project_options, index=0)
    
    # Clear Filters Button
    if st.sidebar.button("🔄 Clear All Filters", key="clear_filters_main"):
        st.rerun()
    
    # ========================================================================
    # Apply Filters
    # ========================================================================
    df_filtered = df.copy()
    
    # Filter by selected months
    if selected_months:
        df_filtered = df_filtered[df_filtered['Month'].isin(selected_months)]
    
    # Filter by Vertical
    if selected_vertical != 'All':
        df_filtered = df_filtered[df_filtered['Vertical'] == selected_vertical]
    
    # Filter by Region
    if selected_region != 'All':
        df_filtered = df_filtered[df_filtered['Region'] == selected_region]
    
    # Filter by FH
    if selected_fh != 'All':
        df_filtered = df_filtered[df_filtered['FH'] == selected_fh]
    
    # Filter by PH
    if selected_ph != 'All':
        df_filtered = df_filtered[df_filtered['PH'] == selected_ph]
    
    # Filter by Project
    if selected_project != 'All':
        df_filtered = df_filtered[df_filtered['Project'] == selected_project]
    
    if df_filtered.empty:
        st.warning("No data available for the selected filters.")
        return
    
    # ========================================================================
    # CALCULATE METRICS
    # ========================================================================
    metrics = {}
    
    # Revenue Metrics (SUM)
    metrics['revenue_budget'] = safe_column_sum(df_filtered, 'Revenue_Budget', 0)
    metrics['revenue_forecast'] = safe_column_sum(df_filtered, 'Rev_Forecast', 0)
    metrics['revenue_actual'] = safe_column_sum(df_filtered, 'Revenue_Actual', 0)
    
    # CM Metrics (SUM)
    metrics['cm_budget'] = safe_column_sum(df_filtered, 'CM_Budget', 0)
    metrics['cm_forecast'] = safe_column_sum(df_filtered, 'CM_Forecast', 0)
    metrics['cm_actual'] = safe_column_sum(df_filtered, 'CM_Actual', 0)
    
    # CM% Calculations
    metrics['cm_pct_budget'] = (metrics['cm_budget'] / metrics['revenue_budget'] * 100) if metrics['revenue_budget'] > 0 else 0
    metrics['cm_pct_forecast'] = (metrics['cm_forecast'] / metrics['revenue_forecast'] * 100) if metrics['revenue_forecast'] > 0 else 0
    metrics['cm_pct_actual'] = (metrics['cm_actual'] / metrics['revenue_actual'] * 100) if metrics['revenue_actual'] > 0 else 0
    
    # Productivity Metrics (AVERAGE excluding 0/blank)
    if 'Rev_Productivity' in df_filtered.columns:
        metrics['rev_productivity_target'] = non_zero_mean(df_filtered['Rev_Productivity'])
    else:
        metrics['rev_productivity_target'] = 0
    
    if 'Rev_Productivity_Actual' in df_filtered.columns:
        metrics['rev_productivity_actual'] = non_zero_mean(df_filtered['Rev_Productivity_Actual'])
    else:
        metrics['rev_productivity_actual'] = 0
    
    # Joiner Per Recruiter (AVERAGE excluding 0/blank)
    if 'Joiner_Per_Recruiter_Taggd' in df_filtered.columns:
        metrics['joiner_per_recruiter'] = non_zero_mean(df_filtered['Joiner_Per_Recruiter_Taggd'])
    else:
        metrics['joiner_per_recruiter'] = 0
    
    # Taggd Source % (AVERAGE excluding 0/blank)
    if 'Taggd_Source' in df_filtered.columns:
        metrics['taggd_source_pct'] = non_zero_mean(df_filtered['Taggd_Source'])
    else:
        metrics['taggd_source_pct'] = 0
    
    # Headcount (SUM for Monthly, AVERAGE for others)
    if period_type == "Monthly":
        metrics['actual_headcount'] = safe_column_sum(df_filtered, 'Actual_Headcount', 0)
        metrics['approved_headcount'] = safe_column_sum(df_filtered, 'Approved_Headcount', 0)
    else:
        metrics['actual_headcount'] = safe_column_mean(df_filtered, 'Actual_Headcount', 0)
        metrics['approved_headcount'] = safe_column_mean(df_filtered, 'Approved_Headcount', 0)
    
    # PPC (AVERAGE excluding 0/blank)
    if 'Actual_PPC' in df_filtered.columns:
        metrics['actual_ppc'] = non_zero_mean(df_filtered['Actual_PPC'])
    else:
        metrics['actual_ppc'] = 0
    
    # Payment Pending (SUM for Monthly, Last Month for YTD)
    if period_type == "Monthly":
        metrics['payment_pending'] = safe_column_sum(df_filtered, 'Payment_Pending_Monthly', 0)
    else:
        # Get last month's value
        if 'Payment_Pending_Monthly' in df_filtered.columns and len(selected_months) > 0:
            last_month = selected_months[-1]
            last_month_data = df_filtered[df_filtered['Month'] == last_month]
            metrics['payment_pending'] = safe_column_sum(last_month_data, 'Payment_Pending_Monthly', 0)
        else:
            metrics['payment_pending'] = 0
    
    # Revenue Collection (SUM)
    metrics['revenue_collection'] = safe_column_sum(df_filtered, 'Revenue_Collection', 0)
    
    # Unbilled (if exists)
    metrics['unbilled'] = safe_column_sum(df_filtered, 'Unbilled', 0)
    
    # Calculate Variances
    metrics['rev_var_budget'], metrics['rev_var_budget_pct'] = calculate_variance(metrics['revenue_actual'], metrics['revenue_budget'])
    metrics['rev_var_forecast'], metrics['rev_var_forecast_pct'] = calculate_variance(metrics['revenue_actual'], metrics['revenue_forecast'])
    
    metrics['cm_var_budget'], metrics['cm_var_budget_pct'] = calculate_variance(metrics['cm_actual'], metrics['cm_budget'])
    metrics['cm_var_forecast'], metrics['cm_var_forecast_pct'] = calculate_variance(metrics['cm_actual'], metrics['cm_forecast'])
    
    metrics['prod_var_target'], metrics['prod_var_target_pct'] = calculate_variance(metrics['rev_productivity_actual'], metrics['rev_productivity_target'])
    
    metrics['hc_var_approved'], metrics['hc_var_approved_pct'] = calculate_variance(metrics['actual_headcount'], metrics['approved_headcount'])
    
    # ========================================================================
    # DASHBOARD HEADER
    # ========================================================================
    st.title("📊 Financial Health Dashboard V14")
    st.markdown(f"### {period_label} Overview")
    
    # Display active filters
    active_filters = []
    if selected_vertical != 'All':
        active_filters.append(f"Vertical: {selected_vertical}")
    if selected_region != 'All':
        active_filters.append(f"Region: {selected_region}")
    if selected_fh != 'All':
        active_filters.append(f"FH: {selected_fh}")
    if selected_ph != 'All':
        active_filters.append(f"PH: {selected_ph}")
    if selected_project != 'All':
        active_filters.append(f"Project: {selected_project}")
    
    if active_filters:
        st.info(f"🔍 Active Filters: {' | '.join(active_filters)}")
    
    st.markdown("---")
    
    # ========================================================================
    # KPI CARDS - ROW 1: REVENUE METRICS
    # ========================================================================
    st.markdown("### 💰 Revenue Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Revenue Budget
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Revenue Budget</div>
            <div class="metric-value">{format_currency(metrics['revenue_budget'])}</div>
            <div class="metric-delta">{period_label}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔍 Drill Down", key="drill_revenue_budget", use_container_width=True):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_metric = "Revenue Budget"
            st.session_state.drilldown_data = df_filtered[['Project', 'Region', 'FH', 'PH', 'Month', 'Revenue_Budget']].copy()

    
    # Revenue Forecast
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Revenue Forecast</div>
            <div class="metric-value">{format_currency(metrics['revenue_forecast'])}</div>
            <div class="metric-delta">vs Budget: {metrics['revenue_forecast'] - metrics['revenue_budget']:+.2f}L</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔍 Drill Down", key="drill_revenue_forecast", use_container_width=True):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_metric = "Revenue Forecast"
            st.session_state.drilldown_data = df_filtered[['Project', 'Region', 'FH', 'PH', 'Month', 'Rev_Forecast']].copy()

    
    # Revenue Actual
    rag_rev = get_rag_status(metrics['rev_var_budget_pct'])
    card_class_rev = f"metric-card-{rag_rev}"
    
    with col3:
        st.markdown(f"""
        <div class="{card_class_rev}">
            <div class="metric-title">Revenue Actual</div>
            <div class="metric-value">{format_currency(metrics['revenue_actual'])}</div>
            <div class="metric-delta">vs Budget: {metrics['rev_var_budget_pct']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔍 Drill Down", key="drill_revenue_actual", use_container_width=True):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_metric = "Revenue Actual"
            st.session_state.drilldown_data = df_filtered[['Project', 'Region', 'FH', 'PH', 'Month', 'Revenue_Actual']].copy()

    
    # Revenue Variance
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Revenue Variance</div>
            <div class="metric-value">{format_currency(metrics['rev_var_budget'])}</div>
            <div class="metric-delta">vs Forecast: {metrics['rev_var_forecast_pct']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Show dashboard (continued in next parts due to size...)
    st.markdown("---")
    st.info("✅ Dashboard V14 loaded successfully! Continuing to build remaining sections...")
    st.markdown(f"**Data loaded**: {len(df_filtered)} records | **Metrics calculated**: {len(metrics)}")


    # ========================================================================
    
    # ========================================================================
    # DRILL-DOWN VIEW
    # ========================================================================
    if st.session_state.show_drilldown and st.session_state.drilldown_data is not None:
        st.markdown("---")
        st.markdown(f"## 🔍 Drill-Down: {st.session_state.drilldown_metric}")
        
        # Back button
        if st.button("← Back to Dashboard", use_container_width=False):
            st.session_state.show_drilldown = False
            st.rerun()
        
        # Display drill-down data
        show_drilldown_with_export(
            st.session_state.drilldown_data,
            st.session_state.drilldown_metric
        )


    # COMPLETE SUMMARY TABLE
    # ========================================================================
    st.markdown("---")
    st.markdown("### 📋 Complete Metrics Summary Table")
    st.markdown("**Comprehensive breakdown of all metrics by Project, Region, FH, and PH**")
    
    # Prepare summary data
    try:
        # Create aggregation for summary
        if len(df_filtered) > 0:
            summary_cols = []
            
            # Define columns that should be in summary
            metric_columns = [
                'Revenue_Budget', 'CM_Budget', 'Rev_Productivity',
                'Rev_Forecast', 'CM_Forecast', 'Revenue_Actual', 'CM_Actual',
                'Rev_Productivity_Actual', 'Joiner_Per_Recruiter_Taggd',
                'Taggd_Source', 'Actual_Headcount', 'Approved_Headcount',
                'Actual_PPC', 'Payment_Pending_Monthly', 'Revenue_Collection'
            ]
            
            # Group by Project
            summary_df = df_filtered.groupby(['Project', 'Region', 'FH', 'PH']).agg({
                col: 'sum' if col in [
                    'Revenue_Budget', 'CM_Budget', 'Rev_Forecast', 'CM_Forecast',
                    'Revenue_Actual', 'CM_Actual', 'Revenue_Collection',
                    'Payment_Pending_Monthly'
                ] else lambda x: safe_mean(x, exclude_zero=True)
                for col in metric_columns if col in df_filtered.columns
            }).reset_index()
            
            # Calculate CM%
            if 'CM_Actual' in summary_df.columns and 'Revenue_Actual' in summary_df.columns:
                summary_df['CM%'] = (summary_df['CM_Actual'] / summary_df['Revenue_Actual'] * 100).fillna(0).round(2)
            
            # Calculate variances
            if 'Revenue_Actual' in summary_df.columns and 'Revenue_Budget' in summary_df.columns:
                summary_df['Rev Var vs Budget'] = summary_df['Revenue_Actual'] - summary_df['Revenue_Budget']
                summary_df['Rev Var %'] = ((summary_df['Revenue_Actual'] - summary_df['Revenue_Budget']) / summary_df['Revenue_Budget'] * 100).fillna(0).round(2)
            
            if 'Revenue_Actual' in summary_df.columns and 'Rev_Forecast' in summary_df.columns:
                summary_df['Rev Var vs Forecast'] = summary_df['Revenue_Actual'] - summary_df['Rev_Forecast']
                summary_df['Rev Forecast %'] = ((summary_df['Revenue_Actual'] - summary_df['Rev_Forecast']) / summary_df['Rev_Forecast'] * 100).fillna(0).round(2)
            
            # Round numeric columns
            numeric_cols = summary_df.select_dtypes(include=[np.number]).columns
            summary_df[numeric_cols] = summary_df[numeric_cols].round(2)
            
            # Display summary table
            st.dataframe(
                summary_df,
                use_container_width=True,
                height=400
            )
            
            # Export buttons
            col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
            
            with col1:
                # CSV Export
                csv = summary_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"summary_metrics_{period_label.replace(' ', '_')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                # Excel Export
                try:
                    excel_file = export_to_excel(summary_df, f"summary_metrics_{period_label.replace(' ', '_')}.xlsx")
                    st.download_button(
                        label="📊 Download Excel",
                        data=excel_file,
                        file_name=f"summary_metrics_{period_label.replace(' ', '_')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                except Exception as e:
                    st.error(f"Excel export error: {str(e)}")
            
            with col3:
                st.info(f"📊 Total Projects: {len(summary_df)}")
        
        else:
            st.warning("No data available for summary table")
    
    except Exception as e:
        st.error(f"Error generating summary table: {str(e)}")


if __name__ == "__main__":
    main()
