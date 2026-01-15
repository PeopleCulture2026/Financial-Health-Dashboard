#!/usr/bin/env python3
"""Clean removal of all theme-related code"""

with open('financial_dashboard_v6.py', 'r') as f:
    lines = f.readlines()

# Find the color picker section (should be around line 33-45)
# Find the old theme selector section (should be around line 47-93)
# Find the theme reference section (should be around line 92-118)

# Keep everything before line 47 (includes color picker)
# Skip lines 47-118 (old theme code)
# Keep everything after 118

output_lines = []
skip_mode = False
line_num = 0

for i, line in enumerate(lines, 1):
    # Start skipping at line 47 (after st.sidebar.markdown("---"))
    if i == 47 and '# 🎨 Color Circle' in ''.join(lines[46:50]):
        skip_mode = True
        print(f"Starting skip at line {i}")
    
    # Stop skipping at the "# Initialize session state" line
    if skip_mode and '# Initialize session state' in line:
        skip_mode = False
        print(f"Ending skip at line {i}")
    
    if not skip_mode:
        output_lines.append(line)

# Write back
with open('financial_dashboard_v6.py', 'w') as f:
    f.writelines(output_lines)

print(f"✅ Removed old theme code")
print(f"✅ Kept {len(output_lines)} lines out of {len(lines)}")
