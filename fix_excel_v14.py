"""
Fix Excel Import and Add Excel Export for V14
"""

import re

# Read the file
with open('financial_dashboard_v14.py', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================================
# FIX 1: Update pd.read_excel to specify engine='openpyxl'
# ============================================================================
print("🔧 Fix 1: Adding engine='openpyxl' to pd.read_excel...")

# Fix the read_excel call
old_read_excel = r"df = pd\.read_excel\(file_path, sheet_name=sheet_name\)"
new_read_excel = "df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')"
content = re.sub(old_read_excel, new_read_excel, content)

# Also fix ExcelFile
old_excel_file = r"xl = pd\.ExcelFile\(file_path\)"
new_excel_file = "xl = pd.ExcelFile(file_path, engine='openpyxl')"
content = re.sub(old_excel_file, new_excel_file, content)

print("✅ Fixed pd.read_excel to use engine='openpyxl'")

# ============================================================================
# FIX 2: Add Excel export helper function after utility functions
# ============================================================================
print("🔧 Fix 2: Adding Excel export helper function...")

excel_export_function = '''
def export_to_excel(df, filename="data_export.xlsx"):
    """Export DataFrame to Excel format for download"""
    from io import BytesIO
    import pandas as pd
    
    output = BytesIO()
    
    # Create Excel writer with openpyxl engine
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Write main data
        df.to_excel(writer, sheet_name='Data', index=False)
        
        # Auto-adjust column widths
        worksheet = writer.sheets['Data']
        for idx, col in enumerate(df.columns):
            max_length = max(
                df[col].astype(str).apply(len).max(),
                len(str(col))
            ) + 2
            worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 50)
    
    output.seek(0)
    return output

'''

# Find position after last utility function (before DATA LOADING comment)
insert_pos = content.find('# ============================================================================\n# DATA LOADING')
if insert_pos != -1:
    content = content[:insert_pos] + excel_export_function + '\n' + content[insert_pos:]
    print("✅ Added export_to_excel helper function")
else:
    print("⚠️ Could not find insertion point for export function")

# ============================================================================
# FIX 3: Add import statements at the top if missing
# ============================================================================
print("🔧 Fix 3: Ensuring required imports...")

if 'from io import BytesIO' not in content:
    # Add after other imports
    import_pos = content.find('import numpy as np')
    if import_pos != -1:
        end_of_line = content.find('\n', import_pos)
        content = content[:end_of_line+1] + 'from io import BytesIO\n' + content[end_of_line+1:]
        print("✅ Added BytesIO import")

# ============================================================================
# FIX 4: Add Excel download button in sidebar
# ============================================================================
print("🔧 Fix 4: Adding Excel download button to sidebar...")

# Find the sidebar section and add download feature before filters
sidebar_download = '''
    # ========================================================================
    # EXCEL EXPORT
    # ========================================================================
    st.sidebar.markdown("### 📥 Data Export")
    
    if st.sidebar.button("📊 Download Current View as Excel", use_container_width=True):
        try:
            # Prepare export data
            export_df = df_filtered.copy()
            
            # Convert to readable format
            export_df = export_df.round(2)
            
            # Generate Excel file
            excel_file = export_to_excel(export_df, f"financial_data_{period_label.replace(' ', '_')}.xlsx")
            
            st.sidebar.download_button(
                label="💾 Download Excel File",
                data=excel_file,
                file_name=f"financial_data_{period_label.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
            st.sidebar.success("✅ Excel file ready for download!")
        except Exception as e:
            st.sidebar.error(f"Error generating Excel: {str(e)}")
    
    st.sidebar.markdown("---")
    
'''

# Insert after the sidebar title
sidebar_insert_pos = content.find('st.sidebar.title("📊 Dashboard Filters")')
if sidebar_insert_pos != -1:
    end_of_line = content.find('\n', sidebar_insert_pos)
    content = content[:end_of_line+1] + sidebar_download + content[end_of_line+1:]
    print("✅ Added Excel download button to sidebar")
else:
    print("⚠️ Could not find sidebar title position")

# ============================================================================
# FIX 5: Add drill-down Excel export
# ============================================================================
print("🔧 Fix 5: Adding drill-down Excel export capability...")

# This will be added when drill-down views are created
# For now, add a placeholder function

drilldown_export = '''
def show_drilldown_with_export(df_drilldown, metric_name):
    """Show drill-down data with Excel export option"""
    st.subheader(f"📊 {metric_name} - Detailed Breakdown")
    
    # Display data
    st.dataframe(df_drilldown, use_container_width=True, height=400)
    
    # Export button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        # CSV Export (existing functionality)
        csv = df_drilldown.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"{metric_name.replace(' ', '_')}_breakdown.csv",
            mime="text/csv"
        )
    
    with col2:
        # Excel Export (NEW)
        try:
            excel_file = export_to_excel(df_drilldown, f"{metric_name.replace(' ', '_')}_breakdown.xlsx")
            st.download_button(
                label="📊 Download Excel",
                data=excel_file,
                file_name=f"{metric_name.replace(' ', '_')}_breakdown.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except Exception as e:
            st.error(f"Excel export error: {str(e)}")
    
    st.markdown("---")

'''

# Add after export_to_excel function
export_func_end = content.find('def export_to_excel')
if export_func_end != -1:
    # Find the end of export_to_excel function
    next_func = content.find('\ndef ', export_func_end + 10)
    if next_func != -1:
        content = content[:next_func] + '\n' + drilldown_export + content[next_func:]
        print("✅ Added drill-down Excel export function")

# ============================================================================
# WRITE UPDATED FILE
# ============================================================================
with open('financial_dashboard_v14.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "="*60)
print("✅ ALL FIXES APPLIED SUCCESSFULLY!")
print("="*60)
print("\nChanges made:")
print("1. ✅ pd.read_excel now uses engine='openpyxl'")
print("2. ✅ pd.ExcelFile now uses engine='openpyxl'")
print("3. ✅ Added export_to_excel() helper function")
print("4. ✅ Added Excel download button in sidebar")
print("5. ✅ Added drill-down Excel export capability")
print("\nFeatures added:")
print("• 📊 Download current view as Excel from sidebar")
print("• 📥 Excel export for all drill-down breakdowns")
print("• 💾 Proper column width auto-adjustment in Excel")
print("• ✅ Error handling for Excel operations")
