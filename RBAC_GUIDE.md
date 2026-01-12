# Role-Based Access Control (RBAC) Guide

## Financial Health Dashboard V6 - User Roles & Permissions

### Overview
The Financial Health Dashboard V6 implements a comprehensive Role-Based Access Control (RBAC) system with three distinct user roles, each with specific permissions and access levels.

---

## User Roles

### 1. Admin (admin/admin123)
**Full System Access** - Complete administrative privileges

#### Dashboard Permissions:
- ✅ View all 16 KPI cards with RAG indicators
- ✅ Access all 7 interactive charts
- ✅ Use all filters (Period, Region, PH, FH, Project, Months)
- ✅ Export data to CSV
- ✅ Upload new Excel files
- ✅ View Top N Projects selector

#### Exclusive Admin Features:
- 🔐 **Login History** - View all user login activities
- 🔐 **User Management** - Manage system users (future feature)
- 🔐 **Edit Mode** - Modify dashboard settings (future feature)
- 🔐 **System Configuration** - Access to advanced settings

#### Navigation Access:
- 🏠 Dashboard
- 🧮 Calculator
- 📚 User Guide
- 🔮 Forecasting
- 💬 Suggestions
- 📊 Login History (Admin-only)

---

### 2. Editor (user2/user123)
**Read-Write Access** - Can view and contribute feedback

#### Dashboard Permissions:
- ✅ View all 16 KPI cards with RAG indicators
- ✅ Access all 7 interactive charts
- ✅ Use all filters (Period, Region, PH, FH, Project, Months)
- ✅ Export data to CSV
- ✅ Upload new Excel files
- ✅ View Top N Projects selector

#### Editor Features:
- ✏️ **Submit Suggestions** - Provide feedback and suggestions
- ✏️ **Use Calculator** - Perform KPI calculations
- ✏️ **View Forecasting** - Access FY'27 predictions
- ✏️ **Access User Guide** - Read documentation

#### Navigation Access:
- 🏠 Dashboard
- 🧮 Calculator
- 📚 User Guide
- 🔮 Forecasting
- 💬 Suggestions

---

### 3. Viewer (user1/user123)
**Read-Only Access** - View dashboard data only

#### Dashboard Permissions:
- ✅ View all 16 KPI cards with RAG indicators
- ✅ Access all 7 interactive charts
- ✅ Use all filters (Period, Region, PH, FH, Project, Months)
- ✅ Export data to CSV
- ✅ View Top N Projects selector

#### Viewer Features:
- 👁️ **Read-Only Dashboard** - View all KPIs and charts
- 👁️ **Use Calculator** - Perform read-only KPI calculations
- 👁️ **View Forecasting** - Access FY'27 predictions
- 👁️ **Access User Guide** - Read documentation

#### Navigation Access:
- 🏠 Dashboard
- 🧮 Calculator
- 📚 User Guide
- 🔮 Forecasting
- 💬 Suggestions (read-only, can submit)

---

## Dashboard Features by Role

### Main Dashboard Section
**Shows complete dashboard content with:**

#### 16 KPI Cards (All Roles):
1. 💰 Revenue (Actual) - with RAG indicator
2. 📊 CM% (Actual) - with RAG indicator
3. 🎯 Forecast Accuracy (Rev)
4. 📈 Forecast Accuracy (CM)
5. ⚡ Revenue Productivity - with RAG indicator
6. 👥 Taggd Productivity
7. 📌 Taggd Source - with RAG indicator
8. 👷 Headcount - with RAG indicator
9. 📋 Unbilled - with RAG indicator
10. 💵 Pending Payment
11. 💰 Revenue Collection
12. 📊 Avg Monthly Unbilled
13. *Additional metrics as configured*

#### 7 Interactive Charts (All Roles):
1. 💰 Revenue: Budget vs Forecast vs Actual (Bar chart)
2. 📊 CM%: Budget vs Forecast vs Actual (Line chart)
3. ⚡ Revenue Productivity Trend (Line chart)
4. 👥 Headcount: Approved vs Actual (Bar chart)
5. 📋 Unbilled Trend (Area chart)
6. 💵 Pending Payment & Collection (Line chart)
7. 🏆 Top N Projects by Revenue (Bar chart)

---

## Role Management

### How to Select Dashboard Content Display

**For All Users:**
1. **Login** with your credentials
2. **Navigate** to 🏠 Dashboard from sidebar
3. **Dashboard Auto-Displays:**
   - All 16 KPI cards immediately visible
   - All 7 charts render below KPIs
   - Filters available in sidebar
   - Top N Projects at bottom

**Dashboard Display Logic:**
```
When page == '🏠 Dashboard':
  ✅ Show complete main dashboard content
  ✅ Display 16 KPI cards with RAG indicators
  ✅ Render all 7 interactive charts
  ✅ Enable filters and exports
  ✅ Show Top N Projects section
```

### Navigation Pattern:
```
Login → Sidebar Navigation → Select "🏠 Dashboard" → 
Auto-display all 16 KPIs + 7 Charts + Filters + Top N Projects
```

---

## Security Features

### Authentication:
- ✅ SHA-256 password hashing
- ✅ Session-based authentication
- ✅ Automatic logout on browser close
- ✅ Login history tracking (Admin only)

### Data Protection:
- ✅ Role-based feature access
- ✅ Secure file upload validation
- ✅ CSV export with permissions check
- ✅ Session state management

---

## Usage Examples

### Admin Workflow:
```
1. Login as admin/admin123
2. Select "🏠 Dashboard" from sidebar
3. View complete dashboard (16 KPIs + 7 charts)
4. Check "📊 Login History" for user activity
5. Use all filters and export features
6. Submit suggestions if needed
```

### Editor Workflow:
```
1. Login as user2/user123
2. Select "🏠 Dashboard" from sidebar
3. View complete dashboard (16 KPIs + 7 charts)
4. Use "🧮 Calculator" for custom KPIs
5. Check "🔮 Forecasting" for FY'27 predictions
6. Submit feedback via "💬 Suggestions"
```

### Viewer Workflow:
```
1. Login as user1/user123
2. Select "🏠 Dashboard" from sidebar
3. View read-only dashboard (16 KPIs + 7 charts)
4. Use filters to explore data
5. Export data to CSV if needed
6. Access "📚 User Guide" for help
```

---

## Future Enhancements

### Planned Features (V7+):
- 🔄 Dynamic role assignment
- 🔐 Two-factor authentication (2FA)
- 📧 Email-based user invites
- 🔒 Granular permissions (column-level access)
- 📱 Mobile app with role sync
- 🔔 Role-based notifications
- 📊 Custom dashboards per role
- 🔍 Audit logs for all actions

---

## Troubleshooting

### Dashboard Not Showing:
1. **Verify login** - Ensure you're logged in
2. **Select Dashboard** - Click "🏠 Dashboard" in sidebar
3. **Check filters** - Ensure at least one month selected
4. **Refresh page** - Hard refresh (Ctrl+Shift+R)
5. **Check data** - Verify Excel file uploaded

### Role-Specific Issues:
- **Admin:** If Login History not visible, check admin checkbox in sidebar
- **Editor:** If cannot submit suggestions, ensure you're in "💬 Suggestions" page
- **Viewer:** If features missing, verify you're logged in as viewer role

---

## Technical Implementation

### Role Definition:
```python
USERS = {
    'admin': {'password': hash('admin123'), 'role': 'admin'},
    'user1': {'password': hash('user123'), 'role': 'viewer'},
    'user2': {'password': hash('user123'), 'role': 'editor'}
}
```

### Permission Check:
```python
def check_permission(required_role):
    role_hierarchy = {'admin': 3, 'editor': 2, 'viewer': 1}
    return role_hierarchy.get(st.session_state.role, 0) >= role_hierarchy.get(required_role, 0)
```

### Dashboard Display:
```python
if page == '🏠 Dashboard':
    show_main_dashboard()  # Displays complete 16 KPI cards + 7 charts
```

---

## Contact & Support

For role-related queries or access issues:
- **Admin:** Contact system administrator
- **Technical Support:** Check DEPLOYMENT_GUIDE.md
- **Documentation:** Refer to README.md and User Guide

---

**Last Updated:** January 12, 2026  
**Version:** V6 Enhanced with Complete Dashboard  
**Status:** Production Ready
