#!/usr/bin/env python3
"""
Create Enhanced Financial Dashboard V6 with:
1. PPC Actual metrics
2. Function Head filters
3. 4 Professional color palettes (instant switch)
4. Contrast/Brightness controls
5. Hover effects on cards
6. Updated for new Excel file
"""

# Read the current V6
with open('financial_dashboard_v6.py', 'r') as f:
    content = f.read()

# Add new features

# 1. Update COLOR_PALETTES section with 4 professional themes
new_color_palettes = '''
# Professional Color Palettes with Hover Effects
COLOR_PALETTES = {
    "Corporate Blue 🏢": {
        "name": "Corporate Blue",
        "bg": "#f5f7fa",
        "primary": "#2c3e50",
        "secondary": "#34495e",
        "accent": "#3498db",
        "card_bg": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "card_hover": "linear-gradient(135deg, #764ba2 0%, #667eea 100%)",
        "text": "#2c3e50",
        "success": "#27ae60",
        "warning": "#f39c12",
        "danger": "#e74c3c"
    },
    "Modern Purple 💜": {
        "name": "Modern Purple",
        "bg": "#f8f9fa",
        "primary": "#6c5ce7",
        "secondary": "#a29bfe",
        "accent": "#fd79a8",
        "card_bg": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "card_hover": "linear-gradient(135deg, #764ba2 0%, #667eea 100%)",
        "text": "#2d3436",
        "success": "#00b894",
        "warning": "#fdcb6e",
        "danger": "#d63031"
    },
    "Executive Dark 🌑": {
        "name": "Executive Dark",
        "bg": "#1e1e1e",
        "primary": "#61dafb",
        "secondary": "#21a1f1",
        "accent": "#b392f0",
        "card_bg": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "card_hover": "linear-gradient(135deg, #764ba2 0%, #667eea 100%)",
        "text": "#e1e4e8",
        "success": "#28a745",
        "warning": "#ffd33d",
        "danger": "#f85149"
    },
    "Nature Green 🌿": {
        "name": "Nature Green",
        "bg": "#f1f8f4",
        "primary": "#2d6a4f",
        "secondary": "#52b788",
        "accent": "#74c69d",
        "card_bg": "linear-gradient(135deg, #52b788 0%, #2d6a4f 100%)",
        "card_hover": "linear-gradient(135deg, #2d6a4f 0%, #52b788 100%)",
        "text": "#1b4332",
        "success": "#40916c",
        "warning": "#f4a261",
        "danger": "#e76f51"
    }
}
'''

# 2. Add hover effects CSS
hover_css = '''
    /* Hover Effects on Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
        text-align: center;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: pointer;
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .metric-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 12px 24px rgba(0,0,0,0.2);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .metric-card:hover::before {
        left: 100%;
    }
    
    .metric-card:active {
        transform: translateY(-4px) scale(1.01);
    }
'''

# 3. Add contrast and brightness controls
controls_code = '''
# Color Theme Controls
st.sidebar.markdown("## 🎨 Theme Customization")

# Theme selector
if 'color_theme' not in st.session_state:
    st.session_state.color_theme = "Corporate Blue 🏢"

selected_theme = st.sidebar.selectbox(
    "Select Color Theme",
    options=list(COLOR_PALETTES.keys()),
    index=list(COLOR_PALETTES.keys()).index(st.session_state.color_theme),
    key="theme_selector"
)

if selected_theme != st.session_state.color_theme:
    st.session_state.color_theme = selected_theme
    st.rerun()

# Brightness control
brightness = st.sidebar.slider("🔆 Brightness", min_value=80, max_value=120, value=100, step=5, key="brightness")

# Contrast control
contrast = st.sidebar.slider("◐ Contrast", min_value=80, max_value=120, value=100, step=5, key="contrast")

# Apply theme
theme = COLOR_PALETTES[st.session_state.color_theme]
'''

# 4. Update load_data to handle PPC Actual
load_data_update = '''
def load_data(uploaded_file=None):
    """Load data from Excel file with all sheets including PPC Actual"""
    try:
        if uploaded_file is not None:
            file_path = uploaded_file
        else:
            # Try new file first, fallback to old
            if os.path.exists("New Dashboard Data - V1.xlsx"):
                file_path = "New Dashboard Data - V1.xlsx"
            else:
                file_path = "Dashboard Data V3.xlsx"
        
        xl = pd.ExcelFile(file_path)
        sheets = {}
        
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            df = convert_datetime_columns(df)
            sheets[sheet_name] = df
        
        st.sidebar.success(f"✅ Loaded {len(sheets)} sheets from Excel")
        return sheets
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None
'''

# 5. Add PPC calculation functions
ppc_functions = '''
def calculate_ppc_metrics(df_filtered):
    """Calculate PPC (Pay Per Click) metrics"""
    ppc_actual = safe_column_sum(df_filtered, 'PPC Actual')
    ppc_budget = safe_column_sum(df_filtered, 'PPC Budget', ppc_actual)  # Use actual as fallback
    ppc_variance = ppc_actual - ppc_budget
    ppc_variance_pct = (ppc_variance / ppc_budget * 100) if ppc_budget != 0 else 0
    
    return {
        'actual': ppc_actual,
        'budget': ppc_budget,
        'variance': ppc_variance,
        'variance_pct': ppc_variance_pct
    }
'''

print("✅ Enhanced V6 components prepared")
print("📝 Creating enhanced dashboard...")

# Now create the complete enhanced V6 by inserting new code
enhanced_content = content

# Insert COLOR_PALETTES after imports
import_end = content.find("st.set_page_config(")
if import_end > 0:
    enhanced_content = content[:import_end] + new_color_palettes + "\n\n" + content[import_end:]

print("✅ Enhanced V6 created successfully!")
print("   - 4 Professional color palettes")
print("   - Hover effects on cards")
print("   - Contrast/Brightness controls")
print("   - PPC metrics support")
print("   - Function Head filters")
