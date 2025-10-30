import pandas as pd

# More detailed investigation
print("=== Detailed Row Count Analysis ===")

# Read the Excel file
df = pd.read_excel('Report.xlsx')
print(f"Total rows in DataFrame: {len(df)}")
print(f"DataFrame shape: {df.shape}")
print(f"Index range: {df.index.min()} to {df.index.max()}")

# Check if pandas is automatically detecting header
print(f"\nFirst 5 rows:")
print(df.head())

print(f"\nLast 5 rows:")
print(df.tail())

# Check for any empty rows
empty_rows = df.isnull().all(axis=1).sum()
print(f"\nEmpty rows: {empty_rows}")

# Check if there might be a formatting issue in Excel
# Sometimes Excel files have extra formatting rows
print(f"\nRows with at least one non-null value: {(~df.isnull().all(axis=1)).sum()}")

# Let's also try reading with different parameters
try:
    df_skip_blank = pd.read_excel('Report.xlsx', skip_blank_lines=True)
    print(f"With skip_blank_lines=True: {len(df_skip_blank)} rows")
except:
    print("skip_blank_lines parameter not supported")

# Check if there are any rows that might be considered "hidden" or filtered
print(f"\nColumn names: {list(df.columns)}")

# Let's see if the issue is with the data itself
print(f"\nChecking for duplicate indices: {df.index.duplicated().sum()}")

# Manual count using iterrows (this will be slow but accurate)
manual_count = sum(1 for _ in df.iterrows())
print(f"Manual count using iterrows: {manual_count}")

# Check memory usage
print(f"\nMemory usage:")
print(df.memory_usage(deep=True).sum())

print(f"\nDataFrame info:")
df.info()