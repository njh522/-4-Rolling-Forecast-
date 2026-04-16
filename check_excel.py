import pandas as pd

file_path = r"c:\Users\power\OneDrive\문서\PowernetMessenger\23년 매출 실적.xlsx"

try:
    xls = pd.ExcelFile(file_path)
    print(f"Sheet names: {xls.sheet_names}")
    for sheet in xls.sheet_names:
        print(f"\n--- Sheet: {sheet} ---")
        df = pd.read_excel(xls, sheet_name=sheet)
        print(f"Shape: {df.shape}")
        print("Columns:", list(df.columns))
        print("First 3 rows:")
        print(df.head(3).to_string())
except Exception as e:
    print(f"Error: {e}")
