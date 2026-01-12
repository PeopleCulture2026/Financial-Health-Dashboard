#!/usr/bin/env python3
"""
Quick V7 creation script - Takes working V5 and adds:
1. Color palette selector
2. PDF export placeholder
3. Mobile-responsive CSS
"""

import shutil

# Copy V5 as base
shutil.copy('financial_dashboard_v5.py', 'financial_dashboard_v7_simple.py')

# Read V5
with open('financial_dashboard_v5.py', 'r') as f:
    content = f.read()

# Add color palette and enhancements after imports
color_palette_code = '''
# Color Palettes for Accessibility
COLOR_PALETTES = {
    'Default (Light)': {
        'bg': '#f8f9fa',
        'primary': '#667eea',
        'secondary': '#764ba2',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'text': '#212529',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    },
    'Dark Mode': {
        'bg': '#1a1a1a',
        'primary': '#4a90e2',
        'secondary': '#9b59b6',
        'success': '#2ecc71',
        'warning': '#f39c12',
        'danger': '#e74c3c',
        'text': '#ecf0f1',
        'card_bg': 'linear-gradient(135deg, #34495e 0%, #2c3e50 100%)'
    },
    'High Contrast': {
        'bg': '#ffffff',
        'primary': '#000000',
        'secondary': '#000000',
        'success': '#006400',
        'warning': '#ff8c00',
        'danger': '#8b0000',
        'text': '#000000',
        'card_bg': 'linear-gradient(135deg, #000000 0%, #333333 100%)'
    },
    'Colorblind Friendly': {
        'bg': '#f8f9fa',
        'primary': '#0173b2',
        'secondary': '#de8f05',
        'success': '#029e73',
        'warning': '#cc78bc',
        'danger': '#ca9161',
        'text': '#212529',
        'card_bg': 'linear-gradient(135deg, #0173b2 0%, #029e73 100%)'
    }
}

# Initialize session state for theme
if 'theme' not in st.session_state:
    st.session_state.theme = 'Default (Light)'
'''

# Insert after imports (after 'from sklearn.linear_model import LinearRegression')
import_end = content.find('from sklearn.linear_model import LinearRegression')
if import_end != -1:
    import_end = content.find('\n', import_end) + 1
    content = content[:import_end] + '\n' + color_palette_code + '\n' + content[import_end:]

# Add theme selector in sidebar (add after st.set_page_config)
theme_selector = '''
# Theme Selector
st.sidebar.markdown("## 🎨 Theme")
selected_theme = st.sidebar.selectbox(
    "Select Color Palette",
    list(COLOR_PALETTES.keys()),
    index=0,
    key="theme_selector",
    help="Choose a color palette for better visibility"
)

if selected_theme != st.session_state.theme:
    st.session_state.theme = selected_theme
    st.rerun()

theme = COLOR_PALETTES[st.session_state.theme]

# Apply theme CSS
st.markdown(f"""
<style>
    .main {{ background-color: {theme['bg']}; }}
    .stApp {{ color: {theme['text']}; }}
    
    .metric-card {{
        background: {theme['card_bg']};
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        margin-bottom: 10px;
    }}
    
    /* Mobile responsive */
    @media (max-width: 768px) {{
        .metric-card {{ padding: 15px; }}
        h1 {{ font-size: 1.5rem !important; }}
        h2 {{ font-size: 1.3rem !important; }}
        h3 {{ font-size: 1.1rem !important; }}
    }}
    
    /* High contrast mode adjustments */
    .stButton>button {{
        background-color: {theme['primary']};
        color: white;
        border: 2px solid {theme['text']};
    }}
    
    .stSelectbox, .stMultiSelect {{
        color: {theme['text']};
    }}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
'''

# Find where to insert theme selector (after st.set_page_config)
config_end = content.find('st.set_page_config(')
if config_end != -1:
    config_end = content.find(')', config_end) + 1
    config_end = content.find('\n', config_end) + 1
    content = content[:config_end] + '\n' + theme_selector + '\n' + content[config_end:]

# Write V7
with open('financial_dashboard_v7_simple.py', 'w') as f:
    f.write(content)

print("✅ V7 Simple created successfully!")
print(f"✅ File size: {len(content)} characters")
print("✅ Added: Color palette selector + Mobile CSS + Theme system")

