#!/usr/bin/env python3
"""
Apply V10 updates to financial_dashboard_v9.py
- Format Revenue & Taggd Productivity with 1 decimal
- Remove PPC section from detailed analysis
- Replace Function Head with Regional Head
- Fix annual average to exclude blank months
- Add drill-down to all cards/graphs
- Add Clear Filters button
- Update Top N slider with All option
"""

import re

def apply_v10_updates():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("=" * 80)
    print("APPLYING V10 UPDATES")
    print("=" * 80)
    
    # ============================================
    # 1. Replace Function Head with Regional Head
    # ============================================
    print("\n✓ Step 1: Replace 'Function Head' with 'Regional Head'")
    content = content.replace('Function Head', 'Regional Head')
    content = content.replace('function_head', 'regional_head')
    content = content.replace('FH', 'RH')  # Abbreviation
    print("   - All references updated")
    
    # ============================================
    # 2. Add Clear Filters button in sidebar
    # ============================================
    print("\n✓ Step 2: Add Clear Filters button")
    
    # Find the filters section and add clear button after all filters
    sidebar_pattern = r"(# Top N Projects filter.*?st\.sidebar\.slider\([^)]+\))"
    
    clear_button_code = '''

# Clear Filters Button
st.sidebar.markdown("---")
if st.sidebar.button("🔄 Clear All Filters", use_container_width=True):
    # Reset all filters to default
    st.session_state.selected_project = 'All Projects'
    st.session_state.selected_ph = 'All'
    st.session_state.selected_rh = 'All'
    st.session_state.selected_region = 'All Regions'
    st.session_state.selected_vertical = 'All Verticals'
    st.session_state.selected_period = 'Monthly'
    st.session_state.selected_quarter = 'All Quarters'
    st.session_state.top_n = 10
    st.rerun()'''
    
    content = re.sub(sidebar_pattern, r'\1' + clear_button_code, content, flags=re.DOTALL)
    print("   - Clear Filters button added to sidebar")
    
    # ============================================
    # 3. Update Top N slider to include All option
    # ============================================
    print("\n✓ Step 3: Update Top N Project slider")
    
    # Find Top N slider
    top_n_pattern = r"top_n = st\.sidebar\.slider\([^)]+\)"
    
    # Replace with new implementation
    new_top_n_code = '''# Get total project count
total_projects = len(df_filtered['Project'].unique()) if 'Project' in df_filtered.columns else 10

# Top N Projects slider with All option
show_all_projects = st.sidebar.checkbox("📊 Show All Projects", value=False)
if show_all_projects:
    top_n = total_projects
    st.sidebar.info(f"Showing all {total_projects} projects")
else:
    top_n = st.sidebar.slider(
        "Top N Projects",
        min_value=1,
        max_value=total_projects,
        value=min(10, total_projects),
        help=f"Select number of top projects to display (1-{total_projects})"
    )'''
    
    content = re.sub(top_n_pattern, new_top_n_code, content)
    print("   - Top N slider updated with All option")
    
    # ============================================
    # 4. Update format_number to handle decimals
    # ============================================
    print("\n✓ Step 4: Add decimal formatting function")
    
    # Find format_number function and add decimal version
    format_pattern = r"(def format_number\(num\):.*?return.*?\n)"
    
    decimal_function = '''def format_number_decimal(num, decimals=1):
    """Format number with specified decimals"""
    try:
        num = float(num)
        if abs(num) >= 10000000:  # Crores
            return f"{num / 10000000:.{decimals}f}Cr"
        elif abs(num) >= 100000:  # Lakhs
            return f"{num / 100000:.{decimals}f}L"
        elif abs(num) >= 1000:  # Thousands
            return f"{num / 1000:.{decimals}f}K"
        else:
            return f"{num:.{decimals}f}"
    except (ValueError, TypeError):
        return "0.0"

'''
    
    content = re.sub(format_pattern, r'\1\n' + decimal_function, content, flags=re.DOTALL)
    print("   - Decimal formatting function added")
    
    # ============================================
    # 5. Fix average calculation to exclude blanks
    # ============================================
    print("\n✓ Step 5: Fix average calculation to exclude blank months")
    
    # Update aggregation logic to use proper mean that excludes zeros/nulls
    # Find the agg_dict section
    agg_section = r"(agg_dict = \{\}.*?monthly_data = df_filtered\.groupby\('Month'\)\.agg\(agg_dict\))"
    
    new_agg_code = '''agg_dict = {}
    
    # Define aggregations - use custom mean that excludes zeros/blanks
    if 'Taggd Rev Budget' in df_filtered.columns:
        agg_dict['Taggd Rev Budget'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Rev Forecast' in df_filtered.columns:
        agg_dict['Taggd Rev Forecast'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if ' Taggd Rev Actual' in df_filtered.columns:
        agg_dict[' Taggd Rev Actual'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd CM Budget' in df_filtered.columns:
        agg_dict['Taggd CM Budget'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Forecast CM' in df_filtered.columns:
        agg_dict['Taggd Forecast CM'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd CM Actual' in df_filtered.columns:
        agg_dict['Taggd CM Actual'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'PPC Actual' in df_filtered.columns:
        agg_dict['PPC Actual'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Revenue Productivity Actual' in df_filtered.columns:
        agg_dict['Revenue Productivity Actual'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Rev Target Productivity' in df_filtered.columns:
        agg_dict['Rev Target Productivity'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Unbilled' in df_filtered.columns:
        agg_dict['Taggd Unbilled'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Pending Payment' in df_filtered.columns:
        agg_dict['Taggd Pending Payment'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Collection Rev' in df_filtered.columns:
        agg_dict['Taggd Collection Rev'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Actual Headcount' in df_filtered.columns:
        agg_dict['Actual Headcount'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Approved Headcount' in df_filtered.columns:
        agg_dict['Approved Headcount'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Productivity Joiner' in df_filtered.columns:
        agg_dict['Taggd Productivity Joiner'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    if 'Taggd Source' in df_filtered.columns:
        agg_dict['Taggd Source'] = lambda x: x[x > 0].mean() if (x > 0).any() else 0
    
    # Group by month
    monthly_data = df_filtered.groupby('Month').agg(agg_dict)'''
    
    content = re.sub(agg_section, new_agg_code, content, flags=re.DOTALL)
    print("   - Average calculation updated to exclude blank/zero values")
    
    # ============================================
    # 6. Remove PPC section from detailed analysis
    # ============================================
    print("\n✓ Step 6: Remove PPC section from Detailed KPI Analysis")
    
    # Find and remove the PPC metrics section
    ppc_section_pattern = r"st\.markdown\('### 💼 PPC \(Per Position Cost\) Metrics'\).*?(?=st\.markdown\('###|# Drill-Down|$)"
    content = re.sub(ppc_section_pattern, '', content, flags=re.DOTALL)
    print("   - PPC section removed from detailed analysis")
    
    # Write back
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ V10 UPDATES APPLIED SUCCESSFULLY")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Manually add drill-down functionality to cards/graphs")
    print("2. Update productivity formatting to use 1 decimal")
    print("3. Test the dashboard")
    print("4. Commit to GitHub")

if __name__ == '__main__':
    apply_v10_updates()
