# Fresh Dashboard V14 Specification

## Data Source
File: `/home/user/uploaded_files/New Dashboard Data - V1.xlsx`
Total Sheets: 18

## Sheet Mapping (15 Metrics)

1. **Revenue_Budget** (in lacs) – SUM
2. **CM_Budget** (in lacs) – SUM  
3. **Rev_Productivity** (in lacs) – AVERAGE (exclude 0/blank)
4. **Rev_Forecast** (in lacs) – SUM
5. **CM_Forecast** (in lacs) – SUM
6. **Revenue_Actual** (in lacs) – SUM
7. **CM_Actual** (in lacs) – SUM
8. **Rev_Productivity_Actual** (in lacs) – AVERAGE (exclude 0/blank, 2 decimals)
9. **Joiner_Per_Recruiter_Taggd** (count) – AVERAGE (exclude 0/blank, 1 decimal)
10. **Taggd_Source** (%) – AVERAGE (exclude 0/blank, 1 decimal)
11. **Actual_Headcount** (count) – SUM for Monthly, AVERAGE for YTD
12. **Approved_Headcount** (count) – SUM for Monthly, AVERAGE for YTD
13. **Actual_PPC** (INR) – AVERAGE (exclude 0/blank)
14. **Payment_Pending_Monthly** (in lacs) – SUM for Monthly, Last Month for YTD
15. **Revenue_Collection** (in lacs) – SUM

## Additional Sheet
**Project_Code**: Maps Project → Project Code → Vertical (Lateral/Leadership/Platform)

## Calculated Metrics
- **CM%** = CM / Revenue * 100
- **Forecast Accuracy** = If Actual > Forecast, then Actual/Forecast * 100

## Variance Table

| Metric | Actual | Budget | Forecast | Var vs Budget | Var % | Var vs Forecast | Var % |
|--------|--------|--------|----------|---------------|-------|-----------------|-------|
| Revenue | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| CM | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Rev Productivity | ✓ | ✓ | NA | ✓ | ✓ | NA | NA |
| Headcount | ✓ | ✓ | NA | ✓ | ✓ | NA | NA |
| PPC | ✓ | ✓ | NA | ✓ | ✓ | NA | NA |

## Filters

### Period View
- Monthly
- Quarterly (Q1, Q2, Q3, Q4)
- QTD (Quarter-to-Date)
- YTD (Year-to-Date)
- Annually

### Dimension Filters
- **Vertical**: All | Lateral | Leadership | Platform (from Project_Code sheet)
- **Region**: All | List from data
- **Regional Head (FH)**: All | List from data
- **Practice Head (PH)**: All | List from data
- **Project**: All | List from data

### Trend Views
- Monthly Trends (line chart)
- Quarterly Trends (bar chart)

## Features

1. **KPI Cards** with variance indicators (RAG status)
2. **Drill-down** on click for each KPI card
3. **Summary Table** at bottom with all metrics
4. **Speed for Achieving Target** indicator
5. **Export** functionality for all views

## Display Rules
- Show values exactly as in Excel input
- Use consistent decimal places as specified
- Color coding: Green (positive), Red (negative), Amber (threshold)

