#!/bin/bash

echo "🔨 Creating Enhanced V6..."

# Copy V5 as base (working dashboard)
cp financial_dashboard_v5.py financial_dashboard_v6_final.py

# Now add modifications using Python
python3 << 'PYEOF'
import re

# Read the V5 base
with open('financial_dashboard_v6_final.py', 'r') as f:
    content = f.read()

# 1. Add color palettes after imports
color_palette_code = '''

# 🎨 5 Professional Color Palettes
COLOR_PALETTES = {
    'Corporate Blue': {
        'name': 'Corporate Blue 🏢',
        'bg': '#f5f7fa',
        'primary': '#2c3e50',
        'secondary': '#3498db',
        'card_bg': 'linear-gradient(135deg, #3498db 0%, #2c3e50 100%)',
        'text': '#2c3e50'
    },
    'Modern Purple': {
        'name': 'Modern Purple 💜',
        'bg': '#f8f9fa',
        'primary': '#667eea',
        'secondary': '#764ba2',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'text': '#212529'
    },
    'Executive Dark': {
        'name': 'Executive Dark 🌙',
        'bg': '#1a202c',
        'primary': '#4299e1',
        'secondary': '#2d3748',
        'card_bg': 'linear-gradient(135deg, #2d3748 0%, #1a202c 100%)',
        'text': '#e2e8f0'
    },
    'Nature Green': {
        'name': 'Nature Green 🌿',
        'bg': '#f0fdf4',
        'primary': '#059669',
        'secondary': '#10b981',
        'card_bg': 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
        'text': '#064e3b'
    },
    'High Contrast': {
        'name': 'High Contrast ⚡',
        'bg': '#ffffff',
        'primary': '#000000',
        'secondary': '#333333',
        'card_bg': 'linear-gradient(135deg, #000000 0%, #333333 100%)',
        'text': '#000000'
    }
}

if 'color_theme' not in st.session_state:
    st.session_state.color_theme = 'Modern Purple'
'''

# Insert after LinearRegression import
insert_pos = content.find('from sklearn.linear_model import LinearRegression')
if insert_pos != -1:
    insert_pos = content.find('\n', insert_pos) + 1
    content = content[:insert_pos] + color_palette_code + content[insert_pos:]
    print("✅ Added 5 professional color palettes")

# 2. Add theme selector and CSS after st.set_page_config
theme_selector_code = '''

# 🎨 Theme Selector in Sidebar
st.sidebar.markdown("## 🎨 Color Theme")
selected_theme = st.sidebar.selectbox(
    "Choose Your Palette",
    list(COLOR_PALETTES.keys()),
    format_func=lambda x: COLOR_PALETTES[x]['name'],
    key="theme_select"
)

if selected_theme != st.session_state.color_theme:
    st.session_state.color_theme = selected_theme
    st.rerun()

theme = COLOR_PALETTES[st.session_state.color_theme]

# Apply Theme CSS
st.markdown(f"""
<style>
    .main {{ 
        background-color: {theme['bg']}; 
    }}
    .stApp {{ 
        color: {theme['text']}; 
    }}
    div[data-testid="stMetricValue"] {{
        color: {theme['primary']};
    }}
    .metric-card {{
        background: {theme['card_bg']};
        padding: 20px;
        border-radius: 10px;
        color: white;
    }}
    h1, h2, h3 {{
        color: {theme['text']};
    }}
    
    /* Mobile Responsive */
    @media (max-width: 768px) {{
        .metric-card {{ padding: 15px; }}
        h1 {{ font-size: 1.5rem !important; }}
    }}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
'''

# Insert after page config
config_pos = content.find('st.set_page_config(')
if config_pos != -1:
    config_end = content.find(')', config_pos) + 1
    config_end = content.find('\n', config_end) + 1
    content = content[:config_end] + theme_selector_code + content[config_end:]
    print("✅ Added theme selector in sidebar")

# 3. Update title to reflect V6
content = content.replace(
    'page_title="Taggd Financial Dashboard V5"',
    'page_title="Financial Health Dashboard V6 Enhanced"'
)
content = content.replace(
    'st.markdown("# 💰 Taggd Financial Dashboard V5 Pro")',
    'st.markdown("# 💰 Financial Health Dashboard V6 Enhanced")'
)

# Write updated content
with open('financial_dashboard_v6_final.py', 'w') as f:
    f.write(content)

print(f"✅ Enhanced V6 created: {len(content)} characters")
print("✅ Features: 5 color palettes + Working dashboard + Mobile responsive")

PYEOF

echo "✅ Enhanced V6 creation complete!"

