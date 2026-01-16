#!/usr/bin/env python3
"""
V11 Updates - Comprehensive Dashboard Improvements
"""

import re

def apply_v11_updates():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("=" * 80)
    print("APPLYING V11 UPDATES")
    print("=" * 80)
    
    # ============================================
    # 1. Update Title Renamings
    # ============================================
    print("\n1. Updating metric titles...")
    
    # Taggd Productivity → Taggd Source Productivity
    content = content.replace('Taggd Productivity', 'Taggd Source Productivity')
    content = content.replace('👥 Taggd Source Productivity', '👥 Taggd Source Productivity')
    
    # Target Productivity → Target Rev Productivity
    content = content.replace('Target Productivity', 'Target Rev Productivity')
    
    # Actual Productivity → Actual Rev Productivity  
    content = content.replace('Actual Productivity', 'Actual Rev Productivity')
    content = content.replace('Revenue Productivity', 'Revenue Rev Productivity')
    # Fix over-replacement
    content = content.replace('Revenue Rev Productivity', 'Actual Rev Productivity')
    
    print("   ✓ Titles updated")
    
    # ============================================
    # 2. Update Formatting: Target & Actual to 2 decimals
    # ============================================
    print("\n2. Updating productivity decimal formatting...")
    
    # Change format calls from 1 decimal to 2 decimals for Target & Actual
    content = re.sub(
        r'format_number_decimal\(rev_prod_actual, 1\)',
        'format_number_decimal(rev_prod_actual, 2)',
        content
    )
    content = re.sub(
        r'format_number_decimal\(rev_prod_target, 1\)',
        'format_number_decimal(rev_prod_target, 2)',
        content
    )
    
    print("   ✓ Target & Actual now use 2 decimals")
    
    # ============================================
    # 3. Add Revenue Growth (MoM / QoQ) calculation
    # ============================================
    print("\n3. Adding Revenue Growth metric...")
    
    # Find the metrics calculation section and add revenue growth
    revenue_growth_code = '''
    # Calculate Revenue Growth (MoM / QoQ)
    if period == 'Monthly':
        # Month-over-Month growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'MoM'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'MoM'
    elif period == 'Quarterly':
        # Quarter-over-Quarter growth
        if ' Taggd Rev Actual' in monthly_data.columns and len(monthly_data) > 1:
            monthly_data['Revenue_Growth_Pct'] = monthly_data[' Taggd Rev Actual'].pct_change() * 100
            avg_revenue_growth = monthly_data['Revenue_Growth_Pct'].mean()
            revenue_growth_type = 'QoQ'
        else:
            avg_revenue_growth = 0
            revenue_growth_type = 'QoQ'
    else:
        avg_revenue_growth = 0
        revenue_growth_type = 'YoY'
'''
    
    # Insert after monthly_data calculation
    pattern = r'(monthly_data = monthly_data\.sort_values\(\'Month_Order\'\)\n)'
    content = re.sub(pattern, r'\1' + revenue_growth_code, content)
    
    print("   ✓ Revenue Growth (MoM/QoQ) added")
    
    # ============================================
    # 4. Remove old drill-down modal functionality
    # ============================================
    print("\n4. Removing old drill-down modal...")
    
    # Comment out the drill-down modal display
    content = re.sub(
        r'(if st\.session_state\.drilldown_data is not None:)',
        r'# OLD DRILL-DOWN REMOVED\n    # \1',
        content
    )
    
    print("   ✓ Old drill-down modal removed")
    
    # Save
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ V11 BASIC UPDATES APPLIED")
    print("=" * 80)
    print("\nCompleted:")
    print("  ✓ Title renamings")
    print("  ✓ Productivity decimal formatting (2 for Target/Actual)")
    print("  ✓ Revenue Growth metric added")
    print("  ✓ Old drill-down removed")
    print("\nNext steps:")
    print("  - Add new drill-down to source data")
    print("  - Add Summary at a Glance table")

if __name__ == '__main__':
    apply_v11_updates()
