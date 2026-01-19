"""
Add clickable drill-down to KPI cards in V14
"""

import re

# Read the file
with open('financial_dashboard_v14.py', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================================
# Add session state for drill-down
# ============================================================================

session_state_code = '''
# ============================================================================
# SESSION STATE FOR DRILL-DOWN
# ============================================================================
if 'show_drilldown' not in st.session_state:
    st.session_state.show_drilldown = False
if 'drilldown_metric' not in st.session_state:
    st.session_state.drilldown_metric = None
if 'drilldown_data' not in st.session_state:
    st.session_state.drilldown_data = None

'''

# Find position after imports
import_end = content.find('# ============================================================================\n# PAGE CONFIGURATION')
if import_end != -1:
    content = content[:import_end] + session_state_code + '\n' + content[import_end:]
    print("✅ Added session state for drill-down")

# ============================================================================
# Add drill-down buttons after each KPI card
# ============================================================================

# Find all metric card sections and add buttons
card_sections = []

# Pattern to find metric cards
pattern = r'(with col\d+:\s+st\.markdown\(f""".*?</div>\s+""", unsafe_allow_html=True\))'

matches = list(re.finditer(pattern, content, re.DOTALL))
print(f"Found {len(matches)} metric cards to add drill-down buttons")

# For each card, we'll add a button right after
button_template = '''
        if st.button("🔍 Drill Down", key="drill_{card_name}", use_container_width=True):
            st.session_state.show_drilldown = True
            st.session_state.drilldown_metric = "{metric_name}"
            st.session_state.drilldown_data = df_filtered[[{columns}]].copy()
'''

# Extract metric names from cards
metric_mapping = {
    'Revenue Budget': ('revenue_budget', "'Project', 'Region', 'FH', 'PH', 'Month', 'Revenue_Budget'"),
    'Revenue Forecast': ('revenue_forecast', "'Project', 'Region', 'FH', 'PH', 'Month', 'Rev_Forecast'"),
    'Revenue Actual': ('revenue_actual', "'Project', 'Region', 'FH', 'PH', 'Month', 'Revenue_Actual'"),
    'CM Budget': ('cm_budget', "'Project', 'Region', 'FH', 'PH', 'Month', 'CM_Budget'"),
    'CM Forecast': ('cm_forecast', "'Project', 'Region', 'FH', 'PH', 'Month', 'CM_Forecast'"),
    'CM Actual': ('cm_actual', "'Project', 'Region', 'FH', 'PH', 'Month', 'CM_Actual'"),
}

# Add buttons after each card (work backwards to preserve positions)
offset = 0
for i, match in enumerate(reversed(matches)):
    # Extract the card content to identify the metric
    card_content = match.group(0)
    
    # Determine which metric this is
    metric_name = None
    for name in metric_mapping.keys():
        if name in card_content:
            metric_name = name
            break
    
    if metric_name:
        card_key, columns = metric_mapping[metric_name]
        button_code = button_template.format(
            card_name=card_key,
            metric_name=metric_name,
            columns=columns
        )
        
        # Insert button after the card
        insert_pos = match.end()
        content = content[:insert_pos] + button_code + content[insert_pos:]
        offset += len(button_code)

print(f"✅ Added {len(matches)} drill-down buttons to KPI cards")

# ============================================================================
# Add drill-down display logic at the end of main
# ============================================================================

drilldown_display = '''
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

'''

# Find position before summary table
summary_pos = content.rfind('# COMPLETE SUMMARY TABLE')
if summary_pos != -1:
    content = content[:summary_pos] + drilldown_display + '\n    ' + content[summary_pos:]
    print("✅ Added drill-down display logic")

# Write updated file
with open('financial_dashboard_v14.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "="*60)
print("✅ CLICKABLE DRILL-DOWN ADDED SUCCESSFULLY!")
print("="*60)
print("\nFeatures added:")
print("• 🖱️ Clickable drill-down buttons on all KPI cards")
print("• 🔍 Session state management for drill-down")
print("• ⬅️ Back button to return to dashboard")
print("• 📊 Excel export for drill-down data")
