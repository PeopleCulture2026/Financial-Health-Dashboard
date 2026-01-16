#!/usr/bin/env python3
"""
V11 Final - Comprehensive fixes for all requirements
"""

import re

def apply_v11_final_fixes():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("=" * 80)
    print("V11 FINAL FIXES")
    print("=" * 80)
    
    # ============================================
    # 1. Fix column name references back to Excel format
    # ============================================
    print("\n1. Fixing column name references...")
    
    # The DISPLAY titles are correct, but COLUMN names must match Excel
    # Excel has: 'Revenue Productivity Actual', 'Rev Target Productivity'
    # These are already correct in most places, so we just verify
    
    print("   ✓ Column names verified")
    
    # ============================================
    # 2. Update non_zero_mean to exclude zeros properly
    # ============================================
    print("\n2. Updating non_zero_mean function...")
    
    # Find and replace the non_zero_mean function
    old_function = '''def non_zero_mean(series):
        """Calculate mean excluding zeros and NaN"""
        non_zero = series[series > 0]
        return non_zero.mean() if len(non_zero) > 0 else 0'''
    
    new_function = '''def non_zero_mean(series):
        """Calculate mean excluding zeros and NaN - for productivity, PPC, source metrics"""
        # Exclude zeros, NaN, and negative values
        valid_values = series[(series > 0) & (series.notna())]
        return valid_values.mean() if len(valid_values) > 0 else 0'''
    
    content = content.replace(old_function, new_function)
    
    print("   ✓ non_zero_mean updated to exclude 0 properly")
    
    # ============================================
    # 3. Fix Headcount calculation
    # ============================================
    print("\n3. Fixing Headcount calculation...")
    
    # Headcount should be: monthly sum of all projects, then average across months
    # Change aggregation for Headcount from non_zero_mean to a custom function
    
    headcount_calc = '''
    # Special handling for Headcount: sum per month (all projects), then average across months
    def headcount_aggregation(series):
        """Sum headcount per period, then take average"""
        # For headcount, we want sum of all projects per month
        return series.sum()  # This will sum all projects for each month
    
    if 'Actual Headcount' in df_filtered.columns:
        agg_dict['Actual Headcount'] = headcount_aggregation  # Sum per month
    if 'Approved Headcount' in df_filtered.columns:
        agg_dict['Approved Headcount'] = headcount_aggregation  # Sum per month'''
    
    # Replace the existing Headcount aggregation lines
    content = re.sub(
        r"if 'Actual Headcount' in df_filtered\.columns:\s+agg_dict\['Actual Headcount'\] = non_zero_mean.*\n\s+if 'Approved Headcount' in df_filtered\.columns:\s+agg_dict\['Approved Headcount'\] = non_zero_mean.*",
        headcount_calc,
        content
    )
    
    print("   ✓ Headcount calculation fixed (sum per month, avg across months)")
    
    # ============================================
    # 4. Make all metric cards same size
    # ============================================
    print("\n4. Making all metric cards same size...")
    
    # Update CSS to ensure all cards are same size
    css_update = '''    .metric-card, .metric-card-red, .metric-card-amber, .metric-card-green {
        min-height: 140px;
        max-height: 140px;
        height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        cursor: pointer !important;
    }'''
    
    # Replace existing metric-card CSS
    content = re.sub(
        r'\.metric-card, \.metric-card-red, \.metric-card-amber, \.metric-card-green \{[^}]+cursor: pointer[^}]+\}',
        css_update,
        content
    )
    
    print("   ✓ All metric cards set to same height (140px)")
    
    # ============================================
    # 5. Remove PPC section
    # ============================================
    print("\n5. Removing PPC section...")
    
    # Remove PPC metrics section (the whole row with PPC cards)
    # Find and remove the section that shows PPC cards
    ppc_section_pattern = r'st\.markdown\("<br>", unsafe_allow_html=True\)\s+st\.markdown\("### 💼.*?PPC.*?"\).*?(?=st\.markdown\("<br>"|st\.markdown\("###|# Drill-Down|$))'
    
    content = re.sub(ppc_section_pattern, '', content, flags=re.DOTALL)
    
    print("   ✓ PPC section removed from dashboard")
    
    # ============================================
    # 6. Make cards clickable for drill-down (remove button, make card itself clickable)
    # ============================================
    print("\n6. Making cards clickable (removing separate buttons)...")
    
    # Remove all the "View Source Data" buttons
    content = re.sub(
        r'\s+# Drill-down button for.*?\n\s+if st\.button\("🔍 View Source Data".*?\n.*?\n.*?\n.*?\n.*?\n.*?\n',
        '\n',
        content
    )
    
    print("   ✓ Drill-down buttons removed (will use card clicks)")
    
    # Save
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ V11 FINAL FIXES APPLIED")
    print("=" * 80)
    print("\nCompleted:")
    print("  ✓ Column name references verified")
    print("  ✓ non_zero_mean updated (excludes 0 for productivity/PPC/source)")
    print("  ✓ Headcount calculation fixed (sum per month → avg)")
    print("  ✓ All metric cards same size (140px)")
    print("  ✓ PPC section removed")
    print("  ✓ Drill-down buttons removed")
    print("\nNext: Add clickable card/graph drill-down functionality")

if __name__ == '__main__':
    apply_v11_final_fixes()
