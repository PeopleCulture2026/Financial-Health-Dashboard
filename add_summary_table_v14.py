"""
Add comprehensive summary table with Excel export to V14
"""

import re

# Read the file
with open('financial_dashboard_v14.py', 'r', encoding='utf-8') as f:
    content = f.read()

# ============================================================================
# Add complete summary table before if __name__ == "__main__":
# ============================================================================

summary_table_code = '''
    # ========================================================================
    # COMPLETE SUMMARY TABLE
    # ========================================================================
    st.markdown("---")
    st.markdown("### 📋 Complete Metrics Summary Table")
    st.markdown("**Comprehensive breakdown of all metrics by Project, Region, FH, and PH**")
    
    # Prepare summary data
    try:
        # Create aggregation for summary
        if len(df_filtered) > 0:
            summary_cols = []
            
            # Define columns that should be in summary
            metric_columns = [
                'Revenue_Budget', 'CM_Budget', 'Rev_Productivity',
                'Rev_Forecast', 'CM_Forecast', 'Revenue_Actual', 'CM_Actual',
                'Rev_Productivity_Actual', 'Joiner_Per_Recruiter_Taggd',
                'Taggd_Source', 'Actual_Headcount', 'Approved_Headcount',
                'Actual_PPC', 'Payment_Pending_Monthly', 'Revenue_Collection'
            ]
            
            # Group by Project
            summary_df = df_filtered.groupby(['Project', 'Region', 'FH', 'PH']).agg({
                col: 'sum' if col in [
                    'Revenue_Budget', 'CM_Budget', 'Rev_Forecast', 'CM_Forecast',
                    'Revenue_Actual', 'CM_Actual', 'Revenue_Collection',
                    'Payment_Pending_Monthly'
                ] else lambda x: safe_mean(x, exclude_zero=True)
                for col in metric_columns if col in df_filtered.columns
            }).reset_index()
            
            # Calculate CM%
            if 'CM_Actual' in summary_df.columns and 'Revenue_Actual' in summary_df.columns:
                summary_df['CM%'] = (summary_df['CM_Actual'] / summary_df['Revenue_Actual'] * 100).fillna(0).round(2)
            
            # Calculate variances
            if 'Revenue_Actual' in summary_df.columns and 'Revenue_Budget' in summary_df.columns:
                summary_df['Rev Var vs Budget'] = summary_df['Revenue_Actual'] - summary_df['Revenue_Budget']
                summary_df['Rev Var %'] = ((summary_df['Revenue_Actual'] - summary_df['Revenue_Budget']) / summary_df['Revenue_Budget'] * 100).fillna(0).round(2)
            
            if 'Revenue_Actual' in summary_df.columns and 'Rev_Forecast' in summary_df.columns:
                summary_df['Rev Var vs Forecast'] = summary_df['Revenue_Actual'] - summary_df['Rev_Forecast']
                summary_df['Rev Forecast %'] = ((summary_df['Revenue_Actual'] - summary_df['Rev_Forecast']) / summary_df['Rev_Forecast'] * 100).fillna(0).round(2)
            
            # Round numeric columns
            numeric_cols = summary_df.select_dtypes(include=[np.number]).columns
            summary_df[numeric_cols] = summary_df[numeric_cols].round(2)
            
            # Display summary table
            st.dataframe(
                summary_df,
                use_container_width=True,
                height=400
            )
            
            # Export buttons
            col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
            
            with col1:
                # CSV Export
                csv = summary_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"summary_metrics_{period_label.replace(' ', '_')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                # Excel Export
                try:
                    excel_file = export_to_excel(summary_df, f"summary_metrics_{period_label.replace(' ', '_')}.xlsx")
                    st.download_button(
                        label="📊 Download Excel",
                        data=excel_file,
                        file_name=f"summary_metrics_{period_label.replace(' ', '_')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                except Exception as e:
                    st.error(f"Excel export error: {str(e)}")
            
            with col3:
                st.info(f"📊 Total Projects: {len(summary_df)}")
        
        else:
            st.warning("No data available for summary table")
    
    except Exception as e:
        st.error(f"Error generating summary table: {str(e)}")

'''

# Find the end of the main function (before if __name__ == "__main__")
main_end = content.rfind('if __name__ == "__main__":')

if main_end != -1:
    # Insert summary table before the if __name__ block
    content = content[:main_end] + summary_table_code + '\n' + content[main_end:]
    print("✅ Added complete summary table with Excel export")
else:
    # If no main block, add at end
    content += '\n' + summary_table_code
    print("✅ Added complete summary table at end of file")

# Write updated file
with open('financial_dashboard_v14.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "="*60)
print("✅ SUMMARY TABLE ADDED SUCCESSFULLY!")
print("="*60)
print("\nFeatures added:")
print("• 📋 Complete metrics summary by Project/Region/FH/PH")
print("• 📊 Variance calculations (vs Budget, vs Forecast)")
print("• 📈 CM% calculation")
print("• 📥 CSV and Excel download buttons")
print("• 🔢 Total project count display")
