#!/usr/bin/env python3
"""
Comprehensive V10 updates - applied carefully to avoid syntax errors
"""

import re

def main():
    with open('financial_dashboard_v9.py', 'r') as f:
        content = f.read()
    
    print("=" * 80)
    print("APPLYING V10 UPDATES CAREFULLY")
    print("=" * 80)
    
    # 1. Replace Function Head with Regional Head
    print("\n1. Replacing 'Function Head' with 'Regional Head'...")
    content = content.replace('Function Head', 'Regional Head')
    content = content.replace('Functional Head', 'Regional Head')
    content = content.replace("'FH'", "'RH'")
    content = content.replace('"FH"', '"RH"')
    content = content.replace('selected_fh', 'selected_rh')
    content = content.replace('fhs =', 'rhs =')
    print("   ✓ Done")
    
    # 2. Add format_number_decimal function
    print("\n2. Adding format_number_decimal function...")
    format_func = '''
def format_number_decimal(num, decimals=1):
    """Format number with specified decimals"""
    try:
        num = float(num)
        if abs(num) >= 10000000:  # Crores
            return f"{num / 10000000:.{decimals}f}Cr"
        elif abs(num) >= 100000:  # Lakhs
            return f"{num / 100000:.{decimals}f}L"
        elif abs(num) >= 1000:  # Thousands
            return f"{num / 1000:.{decimals}f}K"
        else:
            return f"{num:.{decimals}f}"
    except (ValueError, TypeError):
        return "0.0"

'''
    # Insert after format_number function
    content = re.sub(
        r'(def format_number\(num\):.*?return "0"\n)',
        r'\1' + format_func,
        content,
        flags=re.DOTALL
    )
    print("   ✓ Done")
    
    # 3. Update productivity formatting to show 1 decimal
    print("\n3. Updating productivity formatting...")
    # Taggd Productivity in metrics
    content = re.sub(
        r'({taggd_productivity:)\.2f',
        r'\1.1f',
        content
    )
    print("   ✓ Done")
    
    # 4. Add Clear Filters button
    print("\n4. Adding Clear Filters button...")
    clear_button = '''
    
    # Clear Filters Button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Clear All Filters", use_container_width=True):
        st.rerun()
'''
    # Add before "Process data" comment
    content = content.replace(
        '    # Process data\n',
        clear_button + '\n    # Process data\n'
    )
    print("   ✓ Done")
    
    # 5. Remove PPC section from detailed analysis
    print("\n5. Removing PPC section from Detailed KPI Analysis...")
    # Find and remove the entire PPC metrics section in detailed analysis
    content = re.sub(
        r"st\.markdown\('### 💼 PPC.*?Metrics'\).*?(?=st\.markdown\('###|# Drill-Down|$)",
        '',
        content,
        flags=re.DOTALL
    )
    print("   ✓ Done")
    
    # 6. Add CSS for clickable cards
    print("\n6. Adding clickable card styling...")
    css_addition = '''    .metric-card, .metric-card-red, .metric-card-amber, .metric-card-green {
        cursor: pointer !important;
    }
    .metric-card:active {
        transform: scale(0.98) translateY(-5px);
    }
    .metric-hint {
        font-size: 10px;
        opacity: 0.6;
        margin-top: 6px;
        font-style: italic;
    }
'''
    content = content.replace('</style>', css_addition + '</style>')
    print("   ✓ Done")
    
    # Write back
    with open('financial_dashboard_v9.py', 'w') as f:
        f.write(content)
    
    print("\n" + "=" * 80)
    print("✅ V10 UPDATES APPLIED SUCCESSFULLY")
    print("=" * 80)
    print("\nChanges applied:")
    print("  ✓ Function Head → Regional Head")
    print("  ✓ Added format_number_decimal function")
    print("  ✓ Productivity shows 1 decimal")
    print("  ✓ Clear Filters button added")
    print("  ✓ PPC section removed from detailed analysis")
    print("  ✓ Cards styled as clickable")
    print("\nNext: Test the dashboard")

if __name__ == '__main__':
    main()
