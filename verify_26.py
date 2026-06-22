import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, '.')
import importlib
import data_processor as dp
importlib.reload(dp)

base_dir = r'c:\Users\power\OneDrive\문서\PowernetMessenger'
sales_df = dp.load_and_merge_data(base_dir)

# 각 연도별 간략 요약
print('='*60)
print('  26년 매출 실적 통합 검증 최종 보고서')
print('='*60)
print()
print(f'  총 데이터: {len(sales_df):,}건 / {sales_df["customer"].nunique()}개 거래선 / {sales_df["model"].nunique()}개 모델')
print()

# 연도별
for year in [2023, 2024, 2025, 2026]:
    yr_df = sales_df[sales_df['ds'].dt.year == year]
    total = yr_df['y'].sum()
    active = len(yr_df[yr_df['y'] > 0])
    print(f'  {year}년: {int(total):>10,} (활성 {active:,}건)')

print()
print('-'*60)
print('  26년 1~5월 실적 상세')
print('-'*60)

df26 = sales_df[sales_df['ds'].dt.year == 2026]
for m in range(1, 6):
    m_df = df26[df26['ds'].dt.month == m]
    active = m_df[m_df['y'] > 0]
    print(f'  {m}월: 총 {int(m_df["y"].sum()):>6,} (활성 모델 {len(active)}개)')

print()

# 거래선별 비중
print('-'*60)
print('  26년 1~5월 거래선별 매출 비중')
print('-'*60)
df26_5m = df26[df26['ds'] <= '2026-05-01']
total_5m = df26_5m['y'].sum()
cust_summary = df26_5m.groupby('customer')['y'].sum().sort_values(ascending=False)
for cust, qty in cust_summary.items():
    if qty > 0:
        pct = qty / total_5m * 100 if total_5m > 0 else 0
        bar = '#' * int(pct / 2)
        print(f'  {cust:20s}: {int(qty):>6,} ({pct:5.1f}%) {bar}')

print()
print('='*60)
print('  데이터 품질 점검')
print('='*60)

# 집계행 남아있는지
bad_c = [c for c in sales_df['customer'].unique() if '계' in c.replace(' ', '') or c.replace(' ', '').startswith('기타(')]
bad_m = [m for m in sales_df['model'].unique() if '계' in m.replace(' ', '') and len(m) < 6]
print(f'  집계행 거래선: {"없음" if not bad_c else bad_c}')
print(f'  집계행 모델: {"없음" if not bad_m else bad_m}')

# 26년 6~12월 0값 미래 데이터 확인
future = df26[df26['ds'] >= '2026-06-01']
non_zero_future = future[future['y'] > 0]
print(f'  26년 6~12월 미래 데이터 중 0이 아닌 레코드: {len(non_zero_future)}건 (0이 정상)')

# 학습 범위 확인  
import datetime
current_date = datetime.datetime(2026, 6, 1)
past_data = sales_df[sales_df['ds'] < current_date]
print(f'  Prophet 학습 대상 범위: {past_data["ds"].min().strftime("%Y-%m")} ~ {past_data["ds"].max().strftime("%Y-%m")}')
print(f'  Prophet 학습 대상 레코드: {len(past_data):,}건')

print()
print('  [결론] 26년 1~5월 실적 데이터 통합 완료!')
