import pandas as pd
import json

base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"
files = [
    f"{base_dir}\\23년 매출 실적.xlsx",
    f"{base_dir}\\24년 매출 실적.xlsx",
    f"{base_dir}\\25년 매출 실적.xlsx",
    f"{base_dir}\\재고_25년 08월 마감 -5차_V1.5.xlsx"
]

results = []
for f in files:
    try:
        xls = pd.ExcelFile(f)
        results.append(f"\n--- FILE: {f.split(r'\\')[-1]} ---")
        results.append(f"Sheets: {xls.sheet_names}")
        
        # Read the first sheet or relevant sheet
        sheet_name = xls.sheet_names[0]
        for name in xls.sheet_names:
            if "세부_실적" in name or "실적" in name or "재고" in name:
                sheet_name = name
                break
                
        df = pd.read_excel(xls, sheet_name=sheet_name)
        results.append(f"Using sheet: {sheet_name}")
        results.append(f"Shape: {df.shape}")
        
        # We need to map models, so print more detailed rows, maybe head(5) to md
        results.append(df.head(5).fillna('').astype(str).to_markdown())
        
    except Exception as e:
        results.append(f"Error reading {f}: {e}")

with open('data_research.md', 'w', encoding='utf-8') as out:
    out.write("\n".join(results))
