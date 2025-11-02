#!/usr/bin/env python3
# Fix navigation encoding issues in simple_excel_viewer.py

import re

# Read the file
with open('simple_excel_viewer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the navigation selectbox with proper emojis
old_navigation = '''page = st.sidebar.selectbox(
    "Select Page:",
    ["📊 Data View", "📈 Billable/Non-Billable Analysis", "💳 Billing Type Analysis", "� Billable Type", "�📂 Category Analysis", "👨‍💼 Manager Analysis"]
)'''

new_navigation = '''page = st.sidebar.selectbox(
    "Select Page:",
    ["📊 Data View", "📈 Billable/Non-Billable Analysis", "💳 Billing Type Analysis", "🔖 Billable Type", "📂 Category Analysis", "👨‍💼 Manager Analysis"]
)'''

# Replace the navigation
content = content.replace(old_navigation, new_navigation)

# Write back to file
with open('simple_excel_viewer.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Navigation fixed successfully!")