#!/usr/bin/env python3
"""Script to reduce font sizes and make dashboard more compact"""

# Read the file
with open('financial_dashboard_v6.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Update CSS with smaller, more compact sizing
old_css = """    .metric-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; }
    .metric-value { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
    .metric-delta { font-size: 16px; }"""

new_css = """    .metric-title { font-size: 11px; font-weight: 600; margin-bottom: 5px; }
    .metric-value { font-size: 22px; font-weight: bold; margin-bottom: 3px; }
    .metric-delta { font-size: 10px; }"""

content = content.replace(old_css, new_css)

# Update metric card padding to be more compact
old_padding = """        padding: 20px;"""
new_padding = """        padding: 12px;"""
content = content.replace(old_padding, new_padding)

# Update headers to be smaller
old_h_sizing = """        h1 {{ font-size: 1.5rem !important; }}
        h2 {{ font-size: 1.3rem !important; }}
        h3 {{ font-size: 1.1rem !important; }}"""

new_h_sizing = """        h1 {{ font-size: 1.2rem !important; }}
        h2 {{ font-size: 1.0rem !important; }}
        h3 {{ font-size: 0.9rem !important; }}"""

content = content.replace(old_h_sizing, new_h_sizing)

# Update tablet headers
old_tablet = """        h1 {{ font-size: 1.8rem !important; }}
        h2 {{ font-size: 1.5rem !important; }}"""

new_tablet = """        h1 {{ font-size: 1.3rem !important; }}
        h2 {{ font-size: 1.1rem !important; }}"""

content = content.replace(old_tablet, new_tablet)

# Make h1, h2, h3 smaller globally
old_h1 = """    h1 { color: #667eea !important; }
    h2 { color: #764ba2 !important; }
    h3 { color: #667eea !important; }"""

new_h1 = """    h1 { color: #667eea !important; font-size: 1.3rem !important; margin: 0.5em 0 !important; }
    h2 { color: #764ba2 !important; font-size: 1.1rem !important; margin: 0.4em 0 !important; }
    h3 { color: #667eea !important; font-size: 0.95rem !important; margin: 0.3em 0 !important; }"""

content = content.replace(old_h1, new_h1)

# Write back
with open('financial_dashboard_v6.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Reduced font sizes across dashboard")
print("✅ Made layout more compact")
print("✅ Updated header sizes")
print("✅ Reduced card padding")
