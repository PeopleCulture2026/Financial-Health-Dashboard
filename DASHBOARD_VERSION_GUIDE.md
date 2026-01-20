# 🚨 IMPORTANT: Dashboard Version Guide

## Current Status

### ✅ V14 Dashboard (RECOMMENDED)
- **URL**: https://8502-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai
- **Status**: ✅ **WORKING PERFECTLY**
- **Excel File**: New Dashboard Data - V1.xlsx (18 sheets)
- **Features**: 
  - ✅ Excel export (sidebar, drill-down, summary)
  - ✅ Clickable drill-down on all KPI cards
  - ✅ Complete metrics summary table
  - ✅ All 15 metrics calculated correctly
  - ✅ Proper handling of Project_Code sheet

### ⚠️ V9 Dashboard (OLD - Partial Compatibility)
- **URL**: https://8501-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai
- **Status**: ⚠️ **PARTIALLY UPDATED**
- **Issue**: V9 was built for old Excel structure with different sheet names
- **Sheet Name Fix**: ✅ Applied (202 changes)
- **Remaining Issue**: Project_Code sheet merge error (missing Region column)
- **Recommendation**: **Use V14 instead**

---

## 🎯 Which Dashboard Should You Use?

### Use V14 If You Need:
✅ **Excel export functionality** (download as .xlsx)  
✅ **New Excel structure** (Revenue_Budget, CM_Budget, etc.)  
✅ **Project_Code sheet** with Vertical filter  
✅ **Latest features** and bug fixes  
✅ **Complete metrics summary** with all exports  
✅ **Drill-down with Excel export**  

**👉 RECOMMENDED: Use V14**

### Use V9 If You Need:
- Legacy features from older versions
- Old Excel file structure compatibility
- **Note**: V9 has limited support for new Excel file

---

## 📋 Sheet Name Changes

V9 was updated with these mappings:

| Old Name (V9) | New Name (New Excel) |
|---------------|----------------------|
| Taggd Rev Budget | Revenue_Budget |
| Taggd CM Budget | CM_Budget |
| Target Rev Productivity | Rev_Productivity |
| Taggd Rev Forecast | Rev_Forecast |
| Taggd Forecast CM | CM_Forecast |
| Taggd Rev Actual | Revenue_Actual |
| Taggd CM Actual | CM_Actual |
| Actual Rev Productivity | Rev_Productivity_Actual |
| Taggd-Joiner Per Recruiter | Joiner_Per_Recruiter_Taggd |
| Taggd Source | Taggd_Source |
| Taggg RPH | RPH |
| Taggd Unbilled | Unbilled |
| Actual Headcount | Actual_Headcount |
| Approved Headcount | Approved_Headcount |
| PPC Actual | Actual_PPC |
| Taggd Pending Payment | Payment_Pending_Monthly |
| Taggd Collection Rev | Revenue_Collection |

**Total Changes Applied**: 202

---

## 🔧 V9 Known Issues

### Issue 1: Project_Code Sheet Merge Error
**Error**: `KeyError: 'Region'`

**Cause**: V9 tries to merge all sheets on columns `['Project', 'Region', 'FH', 'PH', 'Month']`, but Project_Code sheet only has `['Project', 'Project Code', 'Vertical']`

**Solution**: V14 handles this correctly by:
1. Loading Project_Code separately
2. Not merging it with other sheets
3. Using it only for Vertical filter

**Workaround for V9**: Manually skip Project_Code sheet in merge logic (requires code modification)

---

## 📊 Feature Comparison

| Feature | V9 | V14 |
|---------|----|----|
| New Excel Structure | ⚠️ Partial | ✅ Full |
| Excel Export | ❌ No | ✅ Yes (3 locations) |
| Drill-Down | ✅ Yes | ✅ Enhanced |
| Summary Table | ✅ CSV only | ✅ CSV + Excel |
| Project_Code Support | ❌ Merge error | ✅ Proper handling |
| Vertical Filter | ❌ Not available | ✅ Available |
| Filter Sorting | ⚠️ May error | ✅ Fixed |
| 15 Metrics | ✅ Yes | ✅ Yes |
| Session State | ✅ Working | ✅ Optimized |

---

## 🚀 Migration Guide: V9 → V14

If you're currently using V9, here's how to migrate to V14:

### Step 1: Switch URL
- **Old (V9)**: https://8501-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai
- **New (V14)**: https://8502-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai

### Step 2: Verify Features
All V9 features are available in V14, plus:
- ✅ Excel export (3 types)
- ✅ Vertical filter (Lateral/Leadership/Platform)
- ✅ Better error handling
- ✅ Faster loading

### Step 3: Test Filters
V14 has same filters as V9:
- Period (Monthly, Quarterly, YTD, Annually)
- **NEW**: Vertical (All, Lateral, Leadership, Platform)
- Region
- FH (Regional Head)
- PH (Practice Head)
- Project

### Step 4: Export Data
Use new Excel export features:
1. **Sidebar**: Download current view as Excel
2. **Drill-Down**: Click card → export breakdown
3. **Summary Table**: Export complete metrics

---

## ✅ Recommendations

### For Production Use
**👉 Use V14**: https://8502-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai

### Reasons to Choose V14
1. Built specifically for new Excel structure
2. No merge errors with Project_Code
3. Excel export functionality
4. Better performance
5. Latest bug fixes
6. Full feature set

---

## 📞 Quick Reference

### V14 Dashboard
- **URL**: https://8502-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai
- **Port**: 8502
- **Status**: ✅ ONLINE
- **File**: financial_dashboard_v14.py
- **Excel**: New Dashboard Data - V1.xlsx (18 sheets)

### V9 Dashboard
- **URL**: https://8501-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai
- **Port**: 8501
- **Status**: ⚠️ ONLINE (with limitations)
- **File**: financial_dashboard_v9.py
- **Note**: Sheet names updated, but Project_Code merge issue remains

---

## 🎉 Final Recommendation

**Use V14 Dashboard** for best experience with new Excel file structure.

V14 is production-ready, fully tested, and has all features working perfectly!

---

**Last Updated**: 2026-01-19  
**Current Status**: V14 ✅ RECOMMENDED | V9 ⚠️ USE V14 INSTEAD
