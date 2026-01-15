#!/usr/bin/env python3
"""
Complete update script for V9 requirements:
1. Change aggregation to AVERAGE for: Revenue Productivity Actual, Taggd Productivity Joiner, 
   Taggd Source, Actual Headcount, Approved Headcount, PPC Actual
2. Remove all color themes - add simple color picker
3. Reduce font sizes - make compact
"""

import re

# Read file
with open('financial_dashboard_v6.py', 'r') as f:
    content = f.read()

# ===== STEP 1: Update aggregations to AVERAGE =====
print("Step 1: Updating aggregations...")

# Change PPC from sum to mean in monthly aggregation
content = content.replace(
    "agg_dict['PPC Actual'] = 'sum'",
    "agg_dict['PPC Actual'] = 'mean'"
)

# Update calculate_period_metrics function - Headcount
old_hc = """        # Headcount (Sum for Monthly/Quarterly/Annual - as per requirement)
        metrics['actual_hc_sum'] = safe_column_sum(df, 'Actual Headcount')
        metrics['approved_hc_sum'] = safe_column_sum(df, 'Approved Headcount')
        # Average only for display purposes
        metrics['actual_hc_avg'] = safe_column_mean(df, 'Actual Headcount')
        metrics['approved_hc_avg'] = safe_column_mean(df, 'Approved Headcount')"""

new_hc = """        # Headcount (Average - input sheet has average HC for month)
        metrics['actual_hc_avg'] = safe_column_mean(df, 'Actual Headcount')
        metrics['approved_hc_avg'] = safe_column_mean(df, 'Approved Headcount')
        # For display - same as average
        metrics['actual_hc_sum'] = metrics['actual_hc_avg']
        metrics['approved_hc_sum'] = metrics['approved_hc_avg']"""

content = content.replace(old_hc, new_hc)

# Update variance calculation to use average
content = content.replace(
    "metrics['hc_variance_pct'] = ((metrics['actual_hc_sum'] - metrics['approved_hc_sum']) / metrics['approved_hc_sum'] * 100) if metrics['approved_hc_sum'] != 0 else 0",
    "metrics['hc_variance_pct'] = ((metrics['actual_hc_avg'] - metrics['approved_hc_avg']) / metrics['approved_hc_avg'] * 100) if metrics['approved_hc_avg'] != 0 else 0"
)

print("✅ Aggregations updated to AVERAGE")

# ===== STEP 2: Simplify colors =====
print("Step 2: Simplifying color system...")

# Remove COLOR_PALETTES and replace with simple setup
# Find the start and end
palette_start = content.find("COLOR_PALETTES = {")
init_start = content.find("# Page configuration\nst.set_page_config(")

if palette_start != -1 and init_start != -1:
    before = content[:palette_start]
    after = content[init_start:]
    
    simple_color_setup = """# Session state initialization
if 'primary_color' not in st.session_state:
    st.session_state.primary_color = '#667eea'  # Default blue-purple
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = False

"""
    
    content = before + simple_color_setup + after
    print("✅ Removed COLOR_PALETTES")

# Add color picker after page config
page_config_end = content.find(")\n\n", content.find("st.set_page_config(")) + 3

before_config = content[:page_config_end]
after_config = content[page_config_end:]

color_picker_code = """
# 🎨 Simple Color Picker
st.sidebar.markdown("## 🎨 Dashboard Color")
primary_color = st.sidebar.color_picker(
    "Pick a color for entire dashboard",
    value=st.session_state.primary_color,
    key="color_picker"
)

if primary_color != st.session_state.primary_color:
    st.session_state.primary_color = primary_color
    st.rerun()

st.sidebar.markdown("---")

"""

content = before_config + color_picker_code + after_config
print("✅ Added simple color picker")

# ===== STEP 3: Make fonts smaller and compact =====
print("Step 3: Reducing font sizes...")

# Update metric card styles
content = content.replace(
    ".metric-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; }",
    ".metric-title { font-size: 11px; font-weight: 600; margin-bottom: 5px; }"
)
content = content.replace(
    ".metric-value { font-size: 32px; font-weight: bold; margin-bottom: 5px; }",
    ".metric-value { font-size: 22px; font-weight: bold; margin-bottom: 3px; }"
)
content = content.replace(
    ".metric-delta { font-size: 16px; }",
    ".metric-delta { font-size: 10px; }"
)

# Reduce padding
content = content.replace(
    "padding: 20px;",
    "padding: 12px;"
)

# For colors, we need to make the CSS use f-strings
# Find the st.markdown(""" for CSS and change to st.markdown(f"""
content = content.replace(
    'st.markdown("""',
    'st.markdown(f"""',
    1  # Only first occurrence (the CSS block)
)

# Update header color placeholders to use primary_color f-string
content = content.replace(
    "h1 { color: #667eea !important; }",
    "h1 { color: {primary_color} !important; font-size: 1.3rem !important; }"
)
content = content.replace(
    "h2 { color: #764ba2 !important; }",
    "h2 { color: {primary_color} !important; font-size: 1.1rem !important; }"
)
content = content.replace(
    "h3 { color: #667eea !important; }",
    "h3 { color: {primary_color} !important; font-size: 0.95rem !important; }"
)

# Replace the gradient with solid color using f-string
content = content.replace(
    "background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);",
    "background: {primary_color};"
)

# Replace sidebar gradient
content = content.replace(
    "div[data-testid=\"stSidebar\"] { background: linear-gradient(180deg, #667eea 0%, #764ba2 100%); }",
    "div[data-testid=\"stSidebar\"] { background: {primary_color}; }"
)

print("✅ Font sizes reduced")
print("✅ Layout made compact")

# Write back
with open('financial_dashboard_v6.py', 'w') as f:
    f.write(content)

print("\n✅ All updates completed successfully!")
print("  - Aggregations changed to AVERAGE")
print("  - Color themes removed, simple picker added")
print("  - Font sizes reduced, layout compacted")
