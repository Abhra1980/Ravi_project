#!/usr/bin/env python3
# Fix corrupted emoji characters in navigation

# Read the file
with open('simple_excel_viewer.py', 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Fix the corrupted navigation options
content = content.replace('"� Billable Type"', '"🔖 Billable Type"')
content = content.replace('"�📂 Category Analysis"', '"📂 Category Analysis"')

# Write back
with open('simple_excel_viewer.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed corrupted navigation options!')