# 🚀 Taggd Dashboard - Quick Reference Guide

## 🌐 Access Dashboard

**URL**: https://8501-ii2avrlynfzqodo7joavp-2e1b9533.sandbox.novita.ai

**First Time**: Hard refresh required
- Windows/Linux: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`

---

## 📊 Dashboard Overview

### **9 KPI Cards**
1. **Revenue (Actual)** - ₹21.37 Cr vs Budget ₹21.15 Cr (+1.04%)
2. **CM% (Actual)** - 52.7% vs Forecast 52.6%
3. **Revenue Productivity** - ₹224,209 per person
4. **Taggd Productivity** - 2.62 efficiency ratio
5. **Taggd Source %** - 29.5% distribution
6. **Unbilled Amount** - ₹0.00 L
7. **Pending Payment** - ₹17.78 L
8. **DSO Collection** - 143 days
9. **CM Forecast** - 52.6%

### **6 Charts**
1. Revenue: Budget vs Actual (Monthly bars + Forecast line)
2. CM%: Forecast vs Actual (Line comparison)
3. Revenue Productivity Trend (Monthly line)
4. Taggd Productivity & Source (Dual-axis)
5. Financial Health: Unbilled, Pending, DSO (Multi-metric)
6. Correlation Matrix (8x8 heatmap)

---

## 🎯 Filters

### **Period View** (Required)
- **Monthly**: Select specific month (Apr'25 - Mar'26)
- **Quarterly**: Select quarter (Q1, Q2, Q3, Q4)
- **YTD**: Year-to-Date (Apr'25 to latest)

### **Dimension Filters** (Optional - "All" = No filter)
- **Region**: 6 options (Ashish, HPE, Honeywell, North, South, West)
- **PH**: 16 Practice Heads
- **FH**: 5 Function Heads
- **Project**: 49 Projects

---

## 📥 Data Export

**CSV Export**: Click "Export to CSV" button at bottom of page
- Downloads filtered data with all columns
- Filename: `taggd_dashboard_export_YYYYMMDD_HHMMSS.csv`

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Dashboard not loading | Hard refresh: `Ctrl+Shift+R` or `Cmd+Shift+R` |
| Filters showing "All" only | Data file missing or corrupted |
| Charts not rendering | Change filter selection to trigger re-render |
| CSV export fails | Ensure at least one filter is applied |
| YTD shows error | Clear browser cache and hard refresh |

---

## 📁 Technical Details

| Item | Value |
|------|-------|
| **Dashboard Version** | V3 (Final) |
| **Data Source** | /home/user/uploaded_files/New Dashboard Data.xlsx |
| **Sheets Loaded** | 12 sheets |
| **Data Points** | ~11,000 records |
| **Projects** | 49 |
| **Regions** | 6 |
| **FH** | 5 |
| **PH** | 16 |
| **Months** | 12 (Apr'25 - Mar'26) |
| **Tech Stack** | Python 3.12, Streamlit 1.29, Pandas 2.1.4, Plotly 5.18 |

---

## ⚡ Quick Actions

### **Restart Dashboard**
```bash
cd /home/user/webapp-streamlit
pkill -f streamlit
streamlit run dashboard_v3.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
```

### **Check Status**
```bash
ps aux | grep streamlit | grep -v grep
curl -s http://localhost:8501 | grep -o '<title>[^<]*</title>'
```

### **View Logs**
```bash
tail -f /tmp/streamlit_v3_new.log
```

---

## 📞 Support

**Documentation**: See `/home/user/webapp-streamlit/FINAL_STATUS_REPORT.md` for complete details

**Status**: ✅ **100% OPERATIONAL**

---

*Last Updated*: January 4, 2026  
*Version*: V3 Final
