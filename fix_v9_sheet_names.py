"""
Fix V9 to work with new Excel sheet names
Maps old sheet names to new ones
"""

import re

# Read V9
with open('financial_dashboard_v9.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Sheet name mapping: old -> new
sheet_mapping = {
    'Taggd Rev Budget': 'Revenue_Budget',
    'Taggd CM Budget': 'CM_Budget',
    'Target Rev Productivity': 'Rev_Productivity',
    'Taggd Rev Forecast': 'Rev_Forecast',
    'Taggd Forecast CM': 'CM_Forecast',
    'Taggd Rev Actual': 'Revenue_Actual',
    'Taggd CM Actual': 'CM_Actual',
    'Actual Rev Productivity': 'Rev_Productivity_Actual',
    'Taggd-Joiner Per Recruiter': 'Joiner_Per_Recruiter_Taggd',
    'Taggd Source': 'Taggd_Source',
    'Taggg RPH': 'RPH',
    'Taggd Unbilled': 'Unbilled',
    'Actual Headcount': 'Actual_Headcount',
    'Approved Headcount': 'Approved_Headcount',
    'PPC Actual': 'Actual_PPC',
    'Taggd Pending Payment': 'Payment_Pending_Monthly',
    'Taggd Collection Rev': 'Revenue_Collection',
}

# Replace all sheet name references
changes_made = 0
for old_name, new_name in sheet_mapping.items():
    # Replace in dictionary access like ['Taggd Rev Budget']
    old_pattern = f"['\"{old_name}\"]"
    new_pattern = f"['{new_name}']"
    
    # Count occurrences
    count = content.count(f"'{old_name}'")
    count += content.count(f'"{old_name}"')
    
    if count > 0:
        content = content.replace(f"'{old_name}'", f"'{new_name}'")
        content = content.replace(f'"{old_name}"', f"'{new_name}'")
        print(f"✅ Replaced '{old_name}' -> '{new_name}' ({count} times)")
        changes_made += count

# Also update the file path
old_path = "'/home/user/uploaded_files/New Dashboard Data - V1.xlsx'"
if old_path in content:
    print(f"✅ File path already correct")
else:
    # Try to find and update old path
    content = re.sub(
        r"'/home/user/uploaded_files/[^']+\.xlsx'",
        "'/home/user/uploaded_files/New Dashboard Data - V1.xlsx'",
        content
    )
    print(f"✅ Updated file path")

# Write updated content
with open('financial_dashboard_v9.py', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n{'='*60}")
print(f"✅ V9 UPDATED SUCCESSFULLY!")
print(f"{'='*60}")
print(f"Total changes: {changes_made}")
print(f"New Excel sheet names applied to V9")
print(f"\nNext: Restart V9 dashboard")
