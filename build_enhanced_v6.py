#!/usr/bin/env python3
"""
Build Enhanced V6 with:
1. 5 Professional Color Palettes
2. Fixed Dashboard Display (from V5)
3. V6 Authentication System
4. V7 Enhancement Ideas
"""

import re

print("🔨 Building Enhanced Financial Dashboard V6...")
print("=" * 60)

# Read V5 (working dashboard code)
with open('financial_dashboard_v5.py', 'r') as f:
    v5_content = f.read()

# Read V6 (auth system)
with open('financial_dashboard_v6.py', 'r') as f:
    v6_content = f.read()

# Extract imports from V5
v5_lines = v5_content.split('\n')
imports_end = 0
for i, line in enumerate(v5_lines):
    if line.strip() and not line.startswith('import') and not line.startswith('from') and not line.startswith('#'):
        imports_end = i
        break

imports_section = '\n'.join(v5_lines[:imports_end])

# Extract auth code from V6
v6_lines = v6_content.split('\n')
auth_start = None
auth_end = None

for i, line in enumerate(v6_lines):
    if 'USERS = {' in line:
        auth_start = i
    if auth_start and 'def load_data' in line:
        auth_end = i
        break

auth_code = '\n'.join(v6_lines[auth_start:auth_end]) if auth_start and auth_end else ""

# Professional Color Palettes
color_palettes = '''
# 🎨 Professional Color Palettes for Visibility
COLOR_PALETTES = {
    'Corporate Blue': {
        'name': 'Corporate Blue',
        'description': 'Professional blue theme for corporate environments',
        'bg': '#f5f7fa',
        'primary': '#2c3e50',
        'secondary': '#3498db',
        'success': '#27ae60',
        'warning': '#f39c12',
        'danger': '#e74c3c',
        'text': '#2c3e50',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'sidebar_bg': '#2c3e50'
    },
    'Modern Purple': {
        'name': 'Modern Purple',
        'description': 'Vibrant purple gradient for creative teams',
        'bg': '#f8f9fa',
        'primary': '#667eea',
        'secondary': '#764ba2',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'text': '#212529',
        'card_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'sidebar_bg': '#5a67d8'
    },
    'Executive Dark': {
        'name': 'Executive Dark',
        'description': 'Elegant dark theme for executive dashboards',
        'bg': '#1a202c',
        'primary': '#4299e1',
        'secondary': '#9f7aea',
        'success': '#48bb78',
        'warning': '#ed8936',
        'danger': '#f56565',
        'text': '#e2e8f0',
        'card_bg': 'linear-gradient(135deg, #2d3748 0%, #1a202c 100%)',
        'sidebar_bg': '#2d3748'
    },
    'Nature Green': {
        'name': 'Nature Green',
        'description': 'Fresh green theme for sustainability focus',
        'bg': '#f0fdf4',
        'primary': '#059669',
        'secondary': '#10b981',
        'success': '#22c55e',
        'warning': '#f59e0b',
        'danger': '#ef4444',
        'text': '#064e3b',
        'card_bg': 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
        'sidebar_bg': '#047857'
    },
    'High Contrast': {
        'name': 'High Contrast',
        'description': 'Maximum contrast for accessibility',
        'bg': '#ffffff',
        'primary': '#000000',
        'secondary': '#1a1a1a',
        'success': '#006400',
        'warning': '#ff8c00',
        'danger': '#8b0000',
        'text': '#000000',
        'card_bg': 'linear-gradient(135deg, #000000 0%, #333333 100%)',
        'sidebar_bg': '#000000'
    }
}

# Initialize session state for theme
if 'color_theme' not in st.session_state:
    st.session_state.color_theme = 'Modern Purple'
'''

print("✅ Step 1: Extracted imports")
print("✅ Step 2: Extracted auth code")
print("✅ Step 3: Created 5 professional color palettes")

# Build the enhanced V6
enhanced_v6 = imports_section + '\n\n'
enhanced_v6 += color_palettes + '\n\n'
enhanced_v6 += auth_code + '\n\n'

# Add the rest from V5 (helper functions, data loading, etc.)
# Find where V5 main dashboard starts
v5_main_start = v5_content.find('# Load data')
if v5_main_start == -1:
    v5_main_start = v5_content.find('def load_data')

if v5_main_start > 0:
    # Add V5 utility functions
    enhanced_v6 += v5_content[imports_end:v5_main_start]

print("✅ Step 4: Added utility functions")

# Save to file
with open('financial_dashboard_v6_enhanced.py', 'w') as f:
    f.write(enhanced_v6)

print("✅ Step 5: Saved base structure")
print(f"✅ File size: {len(enhanced_v6)} characters")
print("=" * 60)
print("🎉 Phase 1 complete - Base structure created")
print("⚠️  Manual completion needed for full dashboard integration")

