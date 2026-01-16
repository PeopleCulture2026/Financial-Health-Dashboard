#!/usr/bin/env python3
"""
Add drill-down buttons to all metric cards
"""

import re

def add_drilldown_buttons():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("Adding drill-down buttons to metric cards...")
    
    # Define metric cards and their corresponding columns
    metric_mappings = [
        ('Revenue.*Actual', ' Taggd Rev Actual', 'Revenue Actual'),
        ('CM.*Actual', 'Taggd CM Actual', 'CM Actual'),
        ('Unbilled', 'Taggd Unbilled', 'Unbilled'),
        ('Pending Payment', 'Taggd Pending Payment', 'Pending Payment'),
        ('Collection', 'Taggd Collection Rev', 'Collection Revenue'),
        ('Actual Rev Productivity', 'Revenue Productivity Actual', 'Actual Rev Productivity'),
        ('Target Rev Productivity', 'Rev Target Productivity', 'Target Rev Productivity'),
        ('Taggd Source Productivity', 'Taggd Productivity Joiner', 'Taggd Source Productivity'),
        ('Taggd Source', 'Taggd Source', 'Taggd Source'),
        ('Actual Headcount', 'Actual Headcount', 'Actual Headcount'),
        ('Approved Headcount', 'Approved Headcount', 'Approved Headcount'),
        ('PPC', 'PPC Actual', 'PPC Per Position Cost'),
    ]
    
    # Add drill-down buttons after each card
    button_count = 0
    for metric_pattern, column_name, title in metric_mappings:
        # Find the metric card and add button after it
        pattern = rf'(st\.markdown\(f?"""[\s\S]*?{metric_pattern}[\s\S]*?</div>[\s\S]*?""", unsafe_allow_html=True\))'
        
        # Check if pattern exists
        if re.search(pattern, content):
            button_code = f'''
        
        # Drill-down button for {title}
        if st.button("🔍 View Source Data", key="drill_{title.replace(' ', '_').lower()}_{button_count}", use_container_width=True):
            st.session_state.show_source_data = True
            st.session_state.source_data_title = "{title}"
            st.session_state.source_data_df = df_filtered
            st.session_state.source_data_column = "{column_name}"
            st.rerun()'''
            
            content = re.sub(pattern, r'\1' + button_code, content, count=1)
            button_count += 1
            print(f"  ✓ Added button for: {title}")
    
    # Save
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print(f"\n✅ Added {button_count} drill-down buttons to metric cards")

if __name__ == '__main__':
    add_drilldown_buttons()
