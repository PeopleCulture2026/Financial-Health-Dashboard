#!/usr/bin/env python3
"""
Comprehensive update script for Financial Health Dashboard
Implements all requested changes at once
"""

import re

# Read the current file
with open('financial_dashboard_v6.py', 'r') as f:
    content = f.read()

print("Starting comprehensive updates...")

# 1. Update Color Palettes to Indian themes with vibrant colors
indian_color_palettes = '''# 🎨 Indian Colorful Themes - Vibrant Color Palettes
COLOR_PALETTES = {
    'Saffron Sunrise': {
        'name': 'Saffron Sunrise 🌅',
        'bg': '#FFF5E1',
        'primary': '#FF6B35',
        'secondary': '#FF9F1C',
        'accent': '#FFD23F',
        'card_bg': 'linear-gradient(135deg, #FF9F1C 0%, #FF6B35 100%)',
        'text': '#2C1810',
        'color_circle': '#FF6B35'
    },
    'Royal Peacock': {
        'name': 'Royal Peacock 🦚',
        'bg': '#E8F4F8',
        'primary': '#006BA6',
        'secondary': '#0496FF',
        'accent': '#00C9A7',
        'card_bg': 'linear-gradient(135deg, #0496FF 0%, #006BA6 100%)',
        'text': '#003049',
        'color_circle': '#0496FF'
    },
    'Mehendi Green': {
        'name': 'Mehendi Green 🍃',
        'bg': '#F0F8E8',
        'primary': '#2D6A4F',
        'secondary': '#40916C',
        'accent': '#95D5B2',
        'card_bg': 'linear-gradient(135deg, #40916C 0%, #2D6A4F 100%)',
        'text': '#1B4332',
        'color_circle': '#40916C'
    },
    'Marigold Gold': {
        'name': 'Marigold Gold 🌼',
        'bg': '#FFF9E6',
        'primary': '#F77F00',
        'secondary': '#FCBF49',
        'accent': '#EAE2B7',
        'card_bg': 'linear-gradient(135deg, #FCBF49 0%, #F77F00 100%)',
        'text': '#6A4C3F',
        'color_circle': '#FCBF49'
    },
    'Rangoli Rainbow': {
        'name': 'Rangoli Rainbow 🎨',
        'bg': '#FFF0F5',
        'primary': '#E63946',
        'secondary': '#F77F00',
        'accent': '#FCBF49',
        'card_bg': 'linear-gradient(135deg, #E63946 0%, #F77F00 50%, #FCBF49 100%)',
        'text': '#1D3557',
        'color_circle': '#E63946'
    },
    'Lotus Pink': {
        'name': 'Lotus Pink 🌸',
        'bg': '#FCE4EC',
        'primary': '#D81B60',
        'secondary': '#EC407A',
        'accent': '#F48FB1',
        'card_bg': 'linear-gradient(135deg, #EC407A 0%, #D81B60 100%)',
        'text': '#880E4F',
        'color_circle': '#EC407A'
    },
    'Turmeric Yellow': {
        'name': 'Turmeric Yellow ✨',
        'bg': '#FFFDE7',
        'primary': '#F9A825',
        'secondary': '#FBC02D',
        'accent': '#FFEB3B',
        'card_bg': 'linear-gradient(135deg, #FBC02D 0%, #F9A825 100%)',
        'text': '#524300',
        'color_circle': '#FBC02D'
    },
    'Indigo Blue': {
        'name': 'Indigo Blue 💙',
        'bg': '#E8EAF6',
        'primary': '#3F51B5',
        'secondary': '#5C6BC0',
        'accent': '#9FA8DA',
        'card_bg': 'linear-gradient(135deg, #5C6BC0 0%, #3F51B5 100%)',
        'text': '#1A237E',
        'color_circle': '#5C6BC0'
    },
    'Spice Red': {
        'name': 'Spice Red 🌶️',
        'bg': '#FFEBEE',
        'primary': '#C62828',
        'secondary': '#E53935',
        'accent': '#EF5350',
        'card_bg': 'linear-gradient(135deg, #E53935 0%, #C62828 100%)',
        'text': '#B71C1C',
        'color_circle': '#E53935'
    },
    'Emerald Green': {
        'name': 'Emerald Green 💚',
        'bg': '#E0F2F1',
        'primary': '#00897B',
        'secondary': '#26A69A',
        'accent': '#80CBC4',
        'card_bg': 'linear-gradient(135deg, #26A69A 0%, #00897B 100%)',
        'text': '#004D40',
        'color_circle': '#26A69A'
    }
}'''

content = re.sub(
    r"# 🎨 10 Professional Color Palettes.*?COLOR_PALETTES = \{.*?\n\}",
    indian_color_palettes,
    content,
    flags=re.DOTALL
)

# 2. Fix page title
content = re.sub(
    r'page_title=".*?"',
    'page_title="FY2025-26 : Financial Health Card"',
    content
)

# 3. Update dashboard title in main function
content = re.sub(
    r'st\.markdown\("# 💰 Financial Health Dashboard V6 - Enhanced"\)',
    'st.markdown("# 💰 FY2025-26 : Financial Health Card")',
    content
)

# 4. Fix Taggd Collection column references (DSO Collection to Rev Collection)
content = content.replace("'Taggd DSO Collection'", "'Taggd Collection Rev'")
content = content.replace('"Taggd DSO Collection"', '"Taggd Collection Rev"')
content = content.replace('Taggd DSO Collection', 'Taggd Collection Rev')

# 5. Update session state initialization for chatbot
session_state_addition = '''if 'color_theme' not in st.session_state:
    st.session_state.color_theme = 'Saffron Sunrise'
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = False'''

content = re.sub(
    r"if 'color_theme' not in st\.session_state:\n    st\.session_state\.color_theme = '.*?'",
    session_state_addition,
    content
)

print("✅ Basic updates applied")
print("✅ Indian color themes added")
print("✅ Dashboard name updated to 'Financial Health Card'")
print("✅ Taggd Collection column name fixed")

# Write the updated content
with open('financial_dashboard_v6.py', 'w') as f:
    f.write(content)

print("✅ File updated successfully")
print("Next: Will add color circle selector, chatbot, and other features")
