#!/usr/bin/env python3
"""
Add new drill-down to source data and Summary at a Glance table
"""

import re

def add_new_features():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("=" * 80)
    print("ADDING NEW DRILL-DOWN AND SUMMARY TABLE")
    print("=" * 80)
    
    # ============================================
    # 1. Add new drill-down to source data function
    # ============================================
    print("\n1. Adding new drill-down to source data function...")
    
    new_drilldown_function = '''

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
        'Taggd Rev Actual': ['Taggd CM Actual', 'Revenue Productivity Actual'],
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

'''
    
    # Insert after show_drilldown_modal function
    pattern = r'(def ai_chatbot_answer\(question, df_data\):)'
    content = re.sub(pattern, new_drilldown_function + r'\1', content)
    
    print("   ✓ New drill-down function added")
    
    # ============================================
    # 2. Add session state for source data drill-down
    # ============================================
    print("\n2. Adding session state for source data...")
    
    session_state_code = '''
if 'show_source_data' not in st.session_state:
    st.session_state.show_source_data = False
if 'source_data_title' not in st.session_state:
    st.session_state.source_data_title = ''
if 'source_data_df' not in st.session_state:
    st.session_state.source_data_df = None
if 'source_data_column' not in st.session_state:
    st.session_state.source_data_column = ''
'''
    
    # Insert after other session state initializations
    pattern = r"(if 'drilldown_title' not in st\.session_state:)"
    content = re.sub(pattern, session_state_code + r'\1', content)
    
    print("   ✓ Session state added")
    
    # ============================================
    # 3. Add Summary at a Glance table at the end
    # ============================================
    print("\n3. Adding Summary at a Glance table...")
    
    summary_table_code = '''
    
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
        'Revenue Productivity Actual', 'Rev Target Productivity',
        'Taggd Unbilled', 'Taggd Pending Payment', 'Taggd Collection Rev',
        'Actual Headcount', 'Approved Headcount',
        'Taggd Productivity Joiner', 'Taggd Source', 'PPC Actual'
    ]
    
    for col in kpi_columns:
        if col in df_filtered.columns:
            summary_columns[col] = 'sum' if col not in ['Revenue Productivity Actual', 'Rev Target Productivity', 'Actual Headcount', 'Approved Headcount', 'Taggd Productivity Joiner', 'Taggd Source', 'PPC Actual'] else 'mean'
    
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
    decimal_cols = ['Revenue Productivity Actual', 'Rev Target Productivity', 'Taggd Productivity Joiner']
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
'''
    
    # Add before the final return in show_main_dashboard
    # Find the last section before function end
    pattern = r'(# Drill-Down Analysis.*?st\.rerun\(\))'
    if re.search(pattern, content, re.DOTALL):
        content = re.sub(pattern, r'\1' + summary_table_code, content, flags=re.DOTALL)
    else:
        # Alternative: add before the end of show_main_dashboard
        pattern = r'(def main\(\):)'
        content = re.sub(pattern, summary_table_code + r'\n\1', content)
    
    print("   ✓ Summary table added")
    
    # Save
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ NEW FEATURES ADDED")
    print("=" * 80)
    print("\nCompleted:")
    print("  ✓ New drill-down to source data function")
    print("  ✓ Session state for drill-down")
    print("  ✓ Summary at a Glance table (project-wise)")

if __name__ == '__main__':
    add_new_features()
