#!/usr/bin/env python3
"""Script to simplify color theme system - remove all presets, add simple color picker"""

import re

# Read the file
with open('financial_dashboard_v6.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and remove the entire COLOR_PALETTES dictionary (lines 16-167)
# Replace with simple color picker setup
old_section_start = "COLOR_PALETTES = {"
old_section_end = "# Session state initialization"

start_idx = content.find(old_section_start)
end_idx = content.find(old_section_end, start_idx)

if start_idx != -1 and end_idx != -1:
    # Extract parts
    before_palettes = content[:start_idx]
    after_init = content[end_idx:]
    
    # New simplified color system
    new_content = before_palettes + """# Session state initialization
if 'primary_color' not in st.session_state:
    st.session_state.primary_color = '#667eea'  # Default purple-blue
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = False


# Page configuration
st.set_page_config(
    page_title="FY2025-26 : Financial Health Card",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🎨 Simple Color Picker in Sidebar
st.sidebar.markdown("## 🎨 Dashboard Color")
selected_color = st.sidebar.color_picker(
    "Pick a color for the entire dashboard",
    value=st.session_state.primary_color,
    key="color_picker_widget"
)

if selected_color != st.session_state.primary_color:
    st.session_state.primary_color = selected_color
    st.rerun()

# Get the selected color
primary_color = st.session_state.primary_color
st.sidebar.markdown("---")

""" + after_init[len("# Session state initialization"):]
    
    # Remove old theme selector section (looking for the theme circles code)
    # Find and remove: "# Apply selected theme" through "st.markdown(f"..."
    pattern1 = r"# Apply selected theme.*?st\.sidebar\.markdown\(\"---\"\)\n\n"
    new_content = re.sub(pattern1, "", new_content, flags=re.DOTALL)
    
    # Find and remove references to theme['bg'], theme['primary'], etc
    # Replace with primary_color
    new_content = new_content.replace("theme['primary']", "primary_color")
    new_content = new_content.replace('theme["primary"]', "primary_color")
    new_content = new_content.replace("theme['bg']", "'#f8f9fa'")  # Light gray background
    new_content = new_content.replace('theme["bg"]', "'#f8f9fa'")
    new_content = new_content.replace("main_bg", "'#f8f9fa'")
    
    # Write back
    with open('financial_dashboard_v6.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Simplified color system implemented")
    print("✅ Removed all preset color themes")
    print("✅ Added simple color picker")
else:
    print("❌ Could not find COLOR_PALETTES section")
