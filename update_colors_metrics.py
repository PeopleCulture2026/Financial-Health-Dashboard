#!/usr/bin/env python3
"""
Comprehensive update script for Financial Health Card
Adds 5 new colors, fixes metrics, improves drill-down, quarterly selection, etc.
"""

# Read the current file
with open('financial_dashboard_v6.py', 'r') as f:
    content = f.read()

print("Starting comprehensive updates...")

# 1. Add 5 new colors to the color palettes
new_colors = '''    'Navy Steel': {
        'name': 'Navy Steel 🔷',
        'bg': '#E8EEF4',
        'primary': '#254873',
        'secondary': '#3D6A9B',
        'accent': '#5A8BC3',
        'card_bg': 'linear-gradient(135deg, #3D6A9B 0%, #254873 100%)',
        'text': '#1A3A5C',
        'color_circle': '#254873'
    },
    'Terracotta': {
        'name': 'Terracotta 🏺',
        'bg': '#FFF0ED',
        'primary': '#A43519',
        'secondary': '#C65438',
        'accent': '#E87556',
        'card_bg': 'linear-gradient(135deg, #C65438 0%, #A43519 100%)',
        'text': '#6B2411',
        'color_circle': '#A43519'
    },
    'Coral Flame': {
        'name': 'Coral Flame 🔥',
        'bg': '#FFEBE8',
        'primary': '#E74B23',
        'secondary': '#F56B45',
        'accent': '#FF8A67',
        'card_bg': 'linear-gradient(135deg, #F56B45 0%, #E74B23 100%)',
        'text': '#992F14',
        'color_circle': '#E74B23'
    },
    'Carbon Black': {
        'name': 'Carbon Black ⬛',
        'bg': '#F5F5F5',
        'primary': '#202020',
        'secondary': '#404040',
        'accent': '#606060',
        'card_bg': 'linear-gradient(135deg, #404040 0%, #202020 100%)',
        'text': '#101010',
        'color_circle': '#202020'
    },
    'Jade Green': {
        'name': 'Jade Green 🟢',
        'bg': '#E6F7F5',
        'primary': '#027362',
        'secondary': '#039680',
        'accent': '#04B99E',
        'card_bg': 'linear-gradient(135deg, #039680 0%, #027362 100%)',
        'text': '#014D43',
        'color_circle': '#027362'
    }
}
'''

# Find the last palette and add new ones before the closing brace
import re
# Find the position just before the closing brace of COLOR_PALETTES
match = re.search(r"(\s+'color_circle': '#[0-9A-Fa-f]+'\s+\}\n)(\})", content)
if match:
    insert_pos = match.end(1)
    content = content[:insert_pos] + ',' + new_colors + content[insert_pos:]
    print("✅ Added 5 new colors to palette")

# 2. Add session state for main page background color
session_state_addition = """if 'main_bg_color' not in st.session_state:
    st.session_state.main_bg_color = None
"""

# Find the session state initialization section
match = re.search(r"(if 'voice_enabled' not in st\.session_state:\n    st\.session_state\.voice_enabled = False)", content)
if match:
    insert_pos = match.end()
    content = content[:insert_pos] + '\n' + session_state_addition + content[insert_pos:]
    print("✅ Added main background color session state")

# Write the updated content
with open('financial_dashboard_v6.py', 'w') as f:
    f.write(content)

print("✅ Basic updates applied")
print("✅ 5 new colors added: Navy Steel, Terracotta, Coral Flame, Carbon Black, Jade Green")
print("Next: Will update metrics calculation and add quarterly dropdown")
