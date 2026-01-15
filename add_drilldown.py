#!/usr/bin/env python3
"""
Add drill-down functionality to all KPI cards and graphs
"""

import re

def add_drilldown_to_cards():
    with open('financial_dashboard_v9.py', 'r') as f:
        lines = f.readlines()
    
    print("Adding drill-down buttons to all metric cards...")
    
    # Card metrics that need drill-down
    card_drilldowns = [
        ('Revenue.*Actual', ' Taggd Rev Actual', 'Revenue (Actual)'),
        ('CM.*Actual', 'Taggd CM Actual', 'Contribution Margin (Actual)'),
        ('Revenue Productivity', 'Revenue Productivity Actual', 'Revenue Productivity'),
        ('Taggd Productivity', 'Taggd Productivity Joiner', 'Taggd Productivity'),
        ('Taggd Source', 'Taggd Source', 'Taggd Source'),
        ('Unbilled', 'Taggd Unbilled', 'Unbilled Amount'),
        ('Pending Payment', 'Taggd Pending Payment', 'Pending Payment'),
        ('Collection', 'Taggd Collection Rev', 'Collection Revenue'),
        ('Actual Headcount', 'Actual Headcount', 'Actual Headcount'),
        ('Approved Headcount', 'Approved Headcount', 'Approved Headcount'),
        ('PPC', 'PPC Actual', 'PPC (Per Position Cost)'),
    ]
    
    # Pattern to find metric cards
    card_pattern = r'(<div class="metric-card[^"]*">.*?</div>\s*</div>\s*</div>)'
    
    new_content = []
    in_card = False
    card_buffer = []
    
    for line in lines:
        new_content.append(line)
    
    content = ''.join(new_content)
    
    # Add drill-down click handlers to cards
    # Pattern: After each metric card div, add an onclick handler
    
    for card_name, column_name, title in card_drilldowns:
        # Find cards with this metric
        pattern = rf'(st\.markdown\(f?"""[\s\S]*?{card_name}[\s\S]*?</div>[\s\S]*?</div>[\s\S]*?</div>[\s\S]*?""", unsafe_allow_html=True\))'
        
        # Add drill-down button after the card
        replacement = rf'''\1
        
        # Drill-down button for {title}
        if st.button("🔍 Drill-Down", key="drilldown_{title.replace(' ', '_').lower()}", use_container_width=True):
            st.session_state.drilldown_data = {{
                'df_filtered': df_filtered,
                'metric_column': '{column_name}',
                'month_order': month_order
            }}
            st.session_state.drilldown_title = "{title}"
            st.rerun()'''
        
        content = re.sub(pattern, replacement, content, count=1)
    
    # Save
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("✅ Drill-down buttons added to all metric cards")

if __name__ == '__main__':
    add_drilldown_to_cards()
