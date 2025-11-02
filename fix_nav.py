# Read and fix the navigation
with open('simple_excel_viewer.py', 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Replace the problematic navigation line
old_line = '    ["📊 Data View", "📈 Billable/Non-Billable Analysis", "💳 Billing Type Analysis", "� Billable Type", "�📂 Category Analysis", "👨‍💼 Manager Analysis"]'
new_line = '    ["📊 Data View", "📈 Billable/Non-Billable Analysis", "💳 Billing Type Analysis", "🔖 Billable Type", "📂 Category Analysis", "👨‍💼 Manager Analysis"]'

content = content.replace(old_line, new_line)

# Also try alternative patterns that might be there
content = content.replace('"� Billable Type"', '"🔖 Billable Type"')
content = content.replace('"�📂 Category Analysis"', '"📂 Category Analysis"')

with open('simple_excel_viewer.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Navigation fixed!")