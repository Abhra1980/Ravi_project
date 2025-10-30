import pandas as pd

# Check the actual row count in different ways
print("=== Row Count Investigation ===")

# Method 1: Read with pandas default settings
df1 = pd.read_excel('Report.xlsx')
print(f"Method 1 - Default pandas read: {len(df1)} rows")

# Method 2: Read without any filtering
df2 = pd.read_excel('Report.xlsx', header=0)
print(f"Method 2 - With explicit header: {len(df2)} rows")

# Method 3: Check for null rows
print(f"Completely empty rows: {df1.isnull().all(axis=1).sum()}")
print(f"Rows with any data: {(~df1.isnull().all(axis=1)).sum()}")

# Method 4: Check the raw file info
with pd.ExcelFile('Report.xlsx') as xls:
    for sheet_name in xls.sheet_names:
        df_sheet = pd.read_excel(xls, sheet_name=sheet_name)
        print(f"Sheet '{sheet_name}': {len(df_sheet)} rows")

# Method 5: Read all data including potential header issues
try:
    df3 = pd.read_excel('Report.xlsx', header=None)
    print(f"Method 5 - No header specified: {len(df3)} rows")
    print(f"First few rows of raw data:")
    print(df3.head(3))
except Exception as e:
    print(f"Error reading without header: {e}")

# Check if there are any hidden or filtered rows
print(f"\n=== Data Analysis ===")
print(f"Column names: {list(df1.columns)}")
print(f"Data types: {df1.dtypes.to_dict()}")

# Check for duplicate rows
duplicates = df1.duplicated().sum()
print(f"Duplicate rows: {duplicates}")

# Check for rows with all NaN values except maybe one column
mostly_null_rows = (df1.isnull().sum(axis=1) >= len(df1.columns) - 1).sum()
print(f"Rows that are mostly null: {mostly_null_rows}")