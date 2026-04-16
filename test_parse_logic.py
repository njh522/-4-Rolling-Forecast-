import pandas as pd
import numpy as np

base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"

def extract_sales_with_customer(file_path, sheet_name, year):
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    header_idx = 1
    for i in range(10):
        if '모델' in df.iloc[i].astype(str).values:
            header_idx = i
            break
            
    sub_idx = header_idx + 2
    for i in range(header_idx, header_idx+5):
        if '수량' in df.iloc[i].astype(str).values:
            sub_idx = i
            break
            
    col_map = {}
    model_col = None
    customer_col = None
    
    for c in range(df.shape[1]):
        h_val = str(df.iloc[header_idx, c]).strip()
        s_val = str(df.iloc[sub_idx, c]).strip()
        
        if h_val == '모델':
            model_col = c
        if '거래선' in h_val or '고객사' in h_val or '업체' in h_val:
            customer_col = c
            
        if h_val.endswith('월') and len(h_val) <= 3 and h_val[:-1].isdigit():
            month = int(h_val[:-1])
            if s_val == '수량' or '수량' in str(df.iloc[sub_idx, c]):
                date_str = f"{year}-{month:02d}-01"
                col_map[c] = date_str

    # Forward fill the customer col from the row below sub_idx
    # actually, before looping we can just slice the df and ffill that specific column
    if customer_col is not None:
        # Some empty cells might be 'nan' spaces, etc.
        df[customer_col] = df[customer_col].replace(['', ' ', 'nan', 'NaN', 'None'], np.nan)
        # We only want to ffill from sub_idx+1 onwards
        df.loc[sub_idx+1:, customer_col] = df.loc[sub_idx+1:, customer_col].ffill()

    data_rows = []
    for i in range(sub_idx + 1, df.shape[0]):
        model = str(df.iloc[i, model_col]).strip()
        if not model or model == 'nan' or model == 'None' or '합계' in model or '소계' in model:
            continue
            
        customer = str(df.iloc[i, customer_col]).strip() if customer_col is not None else "Unknown"
        
        for c, date_str in col_map.items():
            qty = df.iloc[i, c]
            try:
                qty = float(qty)
                if pd.isna(qty): qty = 0
            except:
                qty = 0
                
            data_rows.append({
                'ds': date_str,
                'customer': customer,
                'model': model,
                'y': int(qty)
            })
            
    return pd.DataFrame(data_rows)

if __name__ == "__main__":
    df23 = extract_sales_with_customer(f"{base_dir}\\23년 매출 실적.xlsx", '23년(세부_실적)', 2023)
    print("23 Customers:", df23['customer'].unique())
    print(df23[['customer', 'model', 'y']].head(10))
    
