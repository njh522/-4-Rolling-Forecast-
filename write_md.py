import pandas as pd
import json

file_path = r"c:\Users\power\OneDrive\문서\PowernetMessenger\23년 매출 실적.xlsx"

try:
    xls = pd.ExcelFile(file_path)
    with open('excel_info.md', 'w', encoding='utf-8') as f:
        f.write("# Excel File Inspection\n\n")
        f.write(f"**Sheet Names**: {xls.sheet_names}\n\n")
        
        for sheet in xls.sheet_names:
            f.write(f"## Sheet: {sheet}\n")
            df = pd.read_excel(xls, sheet_name=sheet)
            f.write(f"- Shape: {df.shape}\n")
            
            # Print first 10 rows safely
            f.write("### First 10 Rows\n")
            # Convert to markdown table, replacing nan with empty string
            f.write(df.head(10).fillna('').astype(str).to_markdown())
            f.write("\n\n")
            
except Exception as e:
    with open('excel_info.md', 'w', encoding='utf-8') as f:
        f.write(f"Error: {e}")
