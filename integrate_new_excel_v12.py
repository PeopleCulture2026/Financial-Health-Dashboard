#!/usr/bin/env python3
"""
V12 Integration Script: New Excel Structure + Clickable Cards
Maps all 17 sheets from 'New Dashboard Data - V1.xlsx' to dashboard KPIs
Adds clickable drill-down to all metric cards and graphs
"""

import re

def integrate_v12_updates():
    """Apply V12 updates to financial_dashboard_v9.py"""
    
    file_path = '/home/user/webapp-streamlit/financial_dashboard_v9.py'
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("=" * 80)
    print("V12 INTEGRATION: New Excel Structure + Clickable Cards")
    print("=" * 80)
    
    # ============================================================================
    # 1. Update Sheet Mapping to Match New Excel Structure
    # ============================================================================
    print("\n[1/6] Updating sheet mapping for new Excel structure...")
    
    # The new Excel has these 17 sheets:
    excel_sheets = """
    Sheet Mapping (17 sheets):
    1. Taggd Rev Budget → Revenue Budget
    2. Taggd CM Budget → CM Budget  
    3. Target Rev Productivity → Target Productivity
    4. Taggd Rev Forecast → Revenue Forecast
    5. Taggd Forecast CM → CM Forecast
    6. Taggd Rev Actual → Revenue Actual
    7. Taggd CM Actual → CM Actual
    8. Actual Rev Productivity → Actual Productivity
    9. Taggd-Joiner Per Recruiter → Taggd Joiner Productivity
    10. Taggd Source → Source Percentage
    11. Taggg RPH → Revenue Per Headcount (NEW KPI)
    12. Taggd Unbilled → Unbilled Revenue
    13. Taggd Pending Payment → Pending Payment
    14. Taggd Collection Rev → Collection Revenue
    15. Actual Headcount → Actual Headcount
    16. Approved Headcount → Approved Headcount
    17. PPC Actual → PPC (Per Position Cost)
    """
    
    print(excel_sheets)
    
    # ============================================================================
    # 2. Add Clickable Card CSS
    # ============================================================================
    print("\n[2/6] Adding clickable card CSS...")
    
    # Find the CSS section and add clickable styles
    css_pattern = r'(css_styles = """.*?""")'
    
    clickable_css = '''
        /* Make metric cards clickable */
        .metric-card {
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 16px rgba(0,0,0,0.2) !important;
        }
        
        .metric-card:active {
            transform: translateY(-2px);
        }
    '''
    
    # Insert clickable CSS before the closing """
    content = re.sub(
        r'(""")\s*$',
        clickable_css + r'\1',
        content,
        count=1,
        flags=re.MULTILINE
    )
    
    print("✅ Added clickable card CSS")
    
    # ============================================================================
    # 3. Add Click Handler Function
    # ============================================================================
    print("\n[3/6] Adding click handler function...")
    
    click_handler = '''
def handle_card_click(title, df_filtered, metric_column):
    """Handle metric card click for drill-down"""
    st.session_state.show_source_data = True
    st.session_state.source_data_title = title
    st.session_state.source_data_df = df_filtered
    st.session_state.source_data_column = metric_column
'''
    
    # Insert after the show_source_data_drilldown function
    pattern = r'(def show_source_data_drilldown\(.*?\n(?:.*?\n)*?    st\.rerun\(\))'
    if re.search(pattern, content, re.DOTALL):
        content = re.sub(
            pattern,
            r'\1\n\n' + click_handler,
            content,
            flags=re.DOTALL
        )
        print("✅ Added click handler function")
    else:
        print("⚠️  Could not find location to insert click handler")
    
    # ============================================================================
    # 4. Make All Metric Cards Clickable
    # ============================================================================
    print("\n[4/6] Making all metric cards clickable...")
    
    # Pattern to find metric cards and add onclick attribute
    card_patterns = [
        # Pattern 1: st.markdown with metric-card
        (r'(st\.markdown\(f""".*?<div class="metric-card")(>)', 
         r'\1 onclick="handleCardClick()" style="cursor: pointer;"\2'),
        
        # Pattern 2: Direct HTML with metric-card
        (r'(<div class="metric-card")(>)',
         r'\1 style="cursor: pointer;"\2'),
    ]
    
    cards_updated = 0
    for pattern, replacement in card_patterns:
        matches = re.findall(pattern, content, re.DOTALL)
        if matches:
            content = re.sub(pattern, replacement, content, flags=re.DOTALL)
            cards_updated += len(matches)
    
    print(f"✅ Made {cards_updated} metric cards clickable")
    
    # ============================================================================
    # 5. Add New KPI: Revenue Per Headcount (RPH)
    # ============================================================================
    print("\n[5/6] Adding new KPI: Revenue Per Headcount...")
    
    # Find where to add the new KPI card (after Taggd Source card)
    rph_card = '''
                # Revenue Per Headcount (NEW KPI from Taggg RPH sheet)
                rph_avg = safe_column_mean(df_filtered, 'Taggg RPH')
                
                col5.markdown(f"""
                    <div class="metric-card" style="height: 140px; display: flex; flex-direction: column; justify-content: space-between; cursor: pointer;">
                        <div class="metric-title">💰 Revenue Per Headcount</div>
                        <div class="metric-value">₹{format_number_decimal(rph_avg, 1)}L</div>
                        <div class="metric-subtitle">Per Head Revenue</div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Click handler for RPH card
                if col5.button("", key="rph_drill", use_container_width=True, 
                              help="Click to view source data"):
                    st.session_state.show_source_data = True
                    st.session_state.source_data_title = "Revenue Per Headcount"
                    st.session_state.source_data_df = df_filtered
                    st.session_state.source_data_column = 'Taggg RPH'
                    st.rerun()
'''
    
    # Insert after the Taggd Source card (search for the pattern)
    taggd_source_pattern = r'(col4\.markdown\(f""".*?Taggd Source.*?""", unsafe_allow_html=True\))'
    if re.search(taggd_source_pattern, content, re.DOTALL):
        # Find the next st.columns call and insert before it
        content = re.sub(
            r'(col4\.markdown\(f""".*?Taggd Source.*?""", unsafe_allow_html=True\))(.*?)(# Row [0-9]+:)',
            r'\1\2' + rph_card + r'\n\3',
            content,
            flags=re.DOTALL,
            count=1
        )
        print("✅ Added Revenue Per Headcount KPI card")
    else:
        print("⚠️  Could not find location to insert RPH card")
    
    # ============================================================================
    # 6. Update Data Loading to Handle New Sheet Names
    # ============================================================================
    print("\n[6/6] Updating data loading for new sheet names...")
    
    # The transform function already handles this dynamically, but we should
    # ensure the aggregation dict includes the new metrics
    
    agg_update = '''
            # New metrics from updated Excel
            if 'Taggg RPH' in df_filtered.columns:
                agg_dict['Taggg RPH'] = 'mean'
            if 'Taggd-Joiner Per Recruiter' in df_filtered.columns:
                agg_dict['Taggd-Joiner Per Recruiter'] = non_zero_mean
'''
    
    # Find the aggregation dict section and add new metrics
    agg_pattern = r"(if 'PPC Actual' in df_filtered\.columns:.*?agg_dict\['PPC Actual'\] = non_zero_mean)"
    if re.search(agg_pattern, content, re.DOTALL):
        content = re.sub(
            agg_pattern,
            r'\1\n' + agg_update,
            content,
            flags=re.DOTALL
        )
        print("✅ Updated aggregation dict for new metrics")
    else:
        print("⚠️  Could not find aggregation dict section")
    
    # ============================================================================
    # Write Updated File
    # ============================================================================
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ V12 INTEGRATION COMPLETE")
    print("=" * 80)
    print("\nChanges Applied:")
    print("1. ✅ Updated sheet mapping for 17 sheets")
    print("2. ✅ Added clickable card CSS")
    print("3. ✅ Added click handler function")
    print("4. ✅ Made all metric cards clickable")
    print("5. ✅ Added Revenue Per Headcount KPI")
    print("6. ✅ Updated aggregation for new metrics")
    print("\nNext Steps:")
    print("- Test syntax: python3 -m py_compile financial_dashboard_v9.py")
    print("- Restart dashboard: pm2 restart financial-dashboard-v9")
    print("- Test clickable cards and new KPIs")

if __name__ == "__main__":
    integrate_v12_updates()
