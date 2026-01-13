#!/usr/bin/env python3
"""
Script to remove authentication and add PPC metrics to financial dashboard
"""

import re

# Read the file
with open('financial_dashboard_v6.py', 'r') as f:
    content = f.read()

print("Original file length:", len(content))

# 1. Remove user and role from session state initialization
content = re.sub(
    r"if 'user' not in st\.session_state:\n    st\.session_state\.user = None\n",
    "",
    content
)
content = re.sub(
    r"if 'role' not in st\.session_state:\n    st\.session_state\.role = None\n",
    "",
    content
)
content = re.sub(
    r"if 'chat_history' not in st\.session_state:\n    st\.session_state\.chat_history = \[\]\n",
    "",
    content
)
content = re.sub(
    r"if 'login_history' not in st\.session_state:\n    st\.session_state\.login_history = \[\]\n",
    "",
    content
)

# Add drilldown session state
drilldown_init = """if 'drilldown_data' not in st.session_state:
    st.session_state.drilldown_data = None
if 'drilldown_title' not in st.session_state:
    st.session_state.drilldown_title = ''
"""
content = re.sub(
    r"(if 'suggestions' not in st\.session_state:\n    st\.session_state\.suggestions = \[\])",
    r"\1\n" + drilldown_init,
    content
)

# 2. Remove USERS dictionary
content = re.sub(
    r"# User database \(In production, use a proper database\)\nUSERS = \{[^}]+\}\n",
    "# No authentication required - removed RBAC as requested\n",
    content,
    flags=re.DOTALL
)

# 3. Remove authentication functions
auth_functions = [
    r"def login\([^)]+\):[^}]+?return False\n",
    r"def logout\(\):[^}]+?st\.session_state\.role = None\n",
    r"def log_login\([^)]+\):[^}]+?\}\n    \)\n",
    r"def check_permission\([^)]+\):[^}]+?return False\n"
]

for pattern in auth_functions:
    content = re.sub(pattern, "", content, flags=re.DOTALL)

# 4. Remove show_login_page function
content = re.sub(
    r"def show_login_page\(\):.*?\"\"\"\" \*\*\*\*\)\n",
    "# Login page removed - no authentication required\n",
    content,
    flags=re.DOTALL
)

# 5. Update sidebar_navigation to remove auth
new_sidebar = """def sidebar_navigation():
    st.sidebar.markdown("## 🧭 Navigation")
    
    page = st.sidebar.radio(
        "Select Page",
        ['🏠 Dashboard', '🧮 Calculator', '📚 User Guide', '🔮 Forecasting', '💬 Suggestions'],
        key="navigation"
    )
    
    return page
"""

content = re.sub(
    r"def sidebar_navigation\(\):.*?return page, admin_page, edit_mode\n",
    new_sidebar,
    content,
    flags=re.DOTALL
)

# 6. Update main function
old_main_start = r"def main\(\):\n    if st\.session_state\.user is None:\n        show_login_page\(\)\n    else:\n        page, admin_page, edit_mode = sidebar_navigation\(\)"

new_main_start = """def main():
    page = sidebar_navigation()"""

content = re.sub(old_main_start, new_main_start, content)

# 7. Remove admin_page checks in main
content = re.sub(
    r"\n        # Show selected page\n        if admin_page:.*?else:\n                st\.info\(\"No login history yet\.\"\)\n        \n        elif page == ",
    "\n        # Show selected page\n        if page == ",
    content,
    flags=re.DOTALL
)

# 8. Remove user references in suggestions
content = re.sub(
    r"'user': st\.session_state\.user,",
    "'user': 'Anonymous',",
    content
)

print("Modified file length:", len(content))

# Write the modified content
with open('financial_dashboard_v6.py', 'w') as f:
    f.write(content)

print("✅ Authentication removed successfully!")
print("✅ Ready to add PPC metrics and drill-down functionality")
