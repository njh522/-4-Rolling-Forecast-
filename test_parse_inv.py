import pandas as pd
import numpy as np

base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"

def extract_inventory(file_path, sheet_name):
    # Read without header
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    # We know row 0 or 1 might have "행 레이블" and "합계 : 실재고수량"
    model_col = -1
    qty_col = -1
    start_row = 0
    
    for i in range(5):
        vals = df.iloc[i].astype(str).tolist()
        for j, v in enumerate(vals):
            v_str = str(v)
            if '행 레이블' in v_str or '모델' in v_str:
                model_col = j
            if '실재고수량' in v_str:
                qty_col = j
                
        if model_col != -1 and qty_col != -1:
            start_row = i + 1
            break
            
    if model_col == -1 or qty_col == -1:
        # Fallback to col 0 and 1
        model_col = 0
        qty_col = 1
        start_row = 2
        
    inv_data = []
    for i in range(start_row, df.shape[0]):
        model = str(df.iloc[i, model_col]).strip()
        # Clean " v" from model
        if model.endswith(' v'):
            model = model[:-2].strip()
            
        if not model or model == 'nan' or '총합계' in model:
            continue
            
        qty = df.iloc[i, qty_col]
        try:
            qty = int(float(qty))
        except:
            qty = 0
            
        inv_data.append({'model': model, 'inventory': qty})
        
    return pd.DataFrame(inv_data)

if __name__ == "__main__":
    df_inv = extract_inventory(f"{base_dir}\\재고_25년 08월 마감 -5차_V1.5.xlsx", '25.08 마감(08.29)_최종')
    print(df_inv.head(10))
    print(f"Total inventory: {df_inv['inventory'].sum()}")
