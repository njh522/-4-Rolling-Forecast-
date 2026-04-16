import pandas as pd
import numpy as np
import datetime
from prophet import Prophet
import os
import warnings

# Prophet warning 무시
warnings.filterwarnings("ignore", category=FutureWarning)

def extract_sales(file_path, sheet_name, year):
    if not os.path.exists(file_path):
        return pd.DataFrame()
        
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

    if model_col is None:
        return pd.DataFrame()
        
    if customer_col is not None:
        df[customer_col] = df[customer_col].replace(['', ' ', 'nan', 'NaN', 'None'], np.nan)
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


def load_and_merge_data(base_dir):
    df23 = extract_sales(f"{base_dir}\\23년 매출 실적.xlsx", '23년(세부_실적)', 2023)
    df24 = extract_sales(f"{base_dir}\\24년 매출 실적.xlsx", '24년(세부_실적)', 2024)
    df25 = extract_sales(f"{base_dir}\\25년 매출 실적.xlsx", '25년(세부_실적)', 2025)
    
    sales_df = pd.concat([df23, df24, df25], ignore_index=True)
    if sales_df.empty:
        return pd.DataFrame()
        
    sales_df['ds'] = pd.to_datetime(sales_df['ds'])
    sales_df = sales_df.sort_values(by=['customer', 'model', 'ds']).reset_index(drop=True)
    
    return sales_df

def check_volatility(recent_12m_df):
    if len(recent_12m_df) < 3:
        return "데이터부족", 0, "판단불가"
    
    mean_qty = recent_12m_df['y'].mean()
    std_qty = recent_12m_df['y'].std()
    
    if mean_qty == 0:
        return "출하중단(0)", 0, "휴면"
        
    cv = std_qty / mean_qty
    
    if cv > 1.2:
        return f"🚨 극심 (오차율 {int(cv*100)}%)", cv, "사전 긴급 물량(버퍼 30%) 확보 필수. FCST 무시 오더 잦음"
    elif cv > 0.6:
        return f"⚠️ 불안정 (오차율 {int(cv*100)}%)", cv, "정기적 모니터링 및 버퍼 10% 운용 권장"
    else:
        return f"✅ 안정 (오차율 {int(cv*100)}%)", cv, "생판 정규 리드타임 맞춰 안전 가동 가능"


def detect_seasonality(m_df):
    if len(m_df) < 12:
        return "데이터부족"
    
    # 23, 24년 기반 계절성 도출
    past_years = m_df[m_df['ds'].dt.year.isin([2023, 2024])]
    if past_years.empty:
        return "데이터부족"
        
    past_years['month'] = past_years['ds'].dt.month
    monthly_sums = past_years.groupby('month')['y'].sum()
    
    if monthly_sums.sum() == 0:
        return "수요없음"
        
    # 평균 대비 특정 월 비중이 1.5배 높으면 성수기
    avg_per_month = monthly_sums.mean()
    peak_months = monthly_sums[monthly_sums > avg_per_month * 1.5].index.tolist()
    
    if peak_months:
        return f"{', '.join(map(str, peak_months))}월 폭발"
    else:
        return "사계절 균등(무계절성)"


def analyze_models(sales_df, current_date=datetime.datetime(2025, 8, 1)):
    # 생판회의를 위한 고객사-모델 심층 분석
    sales_grouped = sales_df.groupby(['customer', 'model', 'ds'])['y'].sum().reset_index()
    
    results = []
    pairs = sales_grouped[['customer', 'model']].drop_duplicates()
    
    for _, row in pairs.iterrows():
        customer = row['customer']
        model = row['model']
        m_df = sales_grouped[(sales_grouped['customer'] == customer) & (sales_grouped['model'] == model)].sort_values(by='ds')
        past_m_df = m_df[m_df['ds'] < current_date].copy()
        
        if past_m_df.empty:
            continue
            
        last_12_months = past_m_df.tail(12)
        
        # Volatility (긴급 오더 오차)
        vol_grade, cv, vol_action = check_volatility(last_12_months)
        
        # Seasonality (성수기 파악)
        peak_season = detect_seasonality(past_m_df)
        
        results.append({
            '업체(거래선)': customer,
            'model': model,
            '12개월 평점(CV)': cv,
            '불규칙오더(변동성) 등급': vol_grade,
            '가이던스(액션플랜)': vol_action,
            '역대 데이터 성수기 패턴': peak_season
        })
        
    return pd.DataFrame(results)

def generate_rolling_4m_forecast(sales_df, current_date=datetime.datetime(2025, 8, 1)):
    sales_grouped = sales_df.groupby(['customer', 'model', 'ds'])['y'].sum().reset_index()
    pairs = sales_grouped[['customer', 'model']].drop_duplicates()
    
    results = []
    target_months = [current_date, 
                     current_date + pd.DateOffset(months=1),
                     current_date + pd.DateOffset(months=2),
                     current_date + pd.DateOffset(months=3)]
                     
    for _, row in pairs.iterrows():
        customer = row['customer']
        model = row['model']
        m_df = sales_grouped[(sales_grouped['customer'] == customer) & (sales_grouped['model'] == model)].sort_values(by='ds')
        past_m_df = m_df[m_df['ds'] < current_date]
        
        # We need actual values if valid, else 0
        if len(past_m_df) < 5 or past_m_df['y'].sum() == 0:
            row_res = {'업체(거래선)': customer, 'model': model}
            for mon in target_months:
                row_res[f"{mon.year}년 {mon.month}월"] = 0
            row_res['4개월 합계'] = 0
            results.append(row_res)
            continue
            
        m = Prophet(yearly_seasonality=True, daily_seasonality=False, weekly_seasonality=False)
        m.add_country_holidays(country_name='KR') # 한국 공휴일/연휴 변수 추가
        m.fit(past_m_df)
        
        future = m.make_future_dataframe(periods=4, freq='MS')
        forecast = m.predict(future)
        
        # Filter for target_months
        recent_pred = forecast[forecast['ds'].isin(target_months)]
        
        row_res = {'업체(거래선)': customer, 'model': model}
        tot = 0
        for mon in target_months:
            val = recent_pred[recent_pred['ds'] == mon]['yhat']
            clean_val = max(0, int(val.values[0])) if not val.empty else 0
            row_res[f"{mon.year}년 {mon.month}월"] = clean_val
            tot += clean_val
            
        row_res['4개월 총합계(자재준비)'] = tot
        results.append(row_res)
        
    return pd.DataFrame(results), target_months
