#!/usr/bin/env python3
"""
Fix V6 Dashboard - Add complete dashboard implementation from V5
"""

# Read V5 to extract complete dashboard code (lines 200-780)
with open('financial_dashboard_v5.py', 'r') as f:
    v5_lines = f.readlines()

# Read V6
with open('financial_dashboard_v6.py', 'r') as f:
    v6_lines = f.readlines()

# Extract the complete dashboard implementation from V5
# Starting from the filters section through the KPI calculator
v5_dashboard_start = None
v5_dashboard_end = None

for i, line in enumerate(v5_lines):
    if 'st.sidebar.markdown("## 🎯 Filters")' in line and v5_dashboard_start is None:
        v5_dashboard_start = i - 2  # Include some context before
    if 'st.markdown("## 🧮 KPI Calculator")' in line:
        v5_dashboard_end = i + 30  # Include calculator section
        break

print(f"V5 Dashboard section: lines {v5_dashboard_start} to {v5_dashboard_end}")

# Find where to insert in V6 (after line 976: st.sidebar.markdown("## 🎯 Filters"))
v6_insert_point = None
v6_remove_end = None

for i, line in enumerate(v6_lines):
    if 'st.sidebar.markdown("## 🎯 Filters")' in line:
        v6_insert_point = i + 1
    if 'st.info("✨ Main dashboard content' in line:
        v6_remove_end = i + 1
        break

print(f"V6 insertion point: {v6_insert_point}, remove until: {v6_remove_end}")

if v5_dashboard_start and v5_dashboard_end and v6_insert_point and v6_remove_end:
    # Create new V6 content
    new_v6_lines = (
        v6_lines[:v6_insert_point] +  # Keep V6 header and navigation
        ["\n", "    # Complete dashboard implementation from V5\n"] +
        v5_lines[v5_dashboard_start:v5_dashboard_end] +  # Insert V5 dashboard
        v6_lines[v6_remove_end:]  # Keep V6 footer
    )
    
    # Write fixed V6
    with open('financial_dashboard_v6_fixed.py', 'w') as f:
        f.writelines(new_v6_lines)
    
    print(f"✅ Created financial_dashboard_v6_fixed.py ({len(new_v6_lines)} lines)")
else:
    print("❌ Failed to find required sections")
