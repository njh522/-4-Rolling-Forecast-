import data_processor as dp
import pandas as pd
import os
import sys
import datetime
import time

def main():
    base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"
    cache_path = os.path.join(base_dir, "rolling_forecast_cache.csv")
    
    print("==================================================")
    print(" PowerNet AI Rolling Forecast Batch Processor")
    print("==================================================")
    print(f"매출 실적 경로: {base_dir}")
    print(f"예측 캐시 경로: {cache_path}\n")
    
    start_time = time.time()
    
    # 1. 매출 데이터 로드 및 머지
    print(">>> [1/3] 매출 실적 데이터를 로드하고 병합하는 중...")
    sales_df = dp.load_and_merge_data(base_dir)
    if sales_df.empty:
        print("Error: 매출 실적 데이터가 존재하지 않거나 비어 있습니다.")
        sys.exit(1)
    print(f"로드 완료! 전체 매출 데이터 수: {len(sales_df):,}건\n")
    
    # 2. AI 예측 롤링 연산 실행 (Prophet 포함)
    print(">>> [2/3] M~M+3 4개월 Rolling Forecast 연산을 시작합니다...")
    print("※ 활성 모델만 엄선하여 Prophet 예측을 가동하므로 속도가 대폭 향상되었습니다.")
    print("※ 연산 중 모델에 따라 다소 시간이 걸릴 수 있습니다 (CmdStanPy 피팅 수행).")
    
    pred_df, target_months = dp.generate_rolling_4m_forecast(sales_df)
    
    # Target month 컬럼명 확인
    month_cols = [f"{mon.year}년 {mon.month}월" for mon in target_months]
    print(f"예측 대상 월: {', '.join(month_cols)}")
    print(f"예측 연산 완료! 대상 조합 수: {len(pred_df):,}건\n")
    
    # 3. 캐시 파일로 저장
    print(">>> [3/3] 연산 결과를 캐시 파일(CSV)로 저장하는 중...")
    pred_df.to_csv(cache_path, index=False, encoding='utf-8-sig')
    
    elapsed = time.time() - start_time
    print("\n==================================================")
    print(f" SUCCESS: AI 예측 캐시 빌드 완료! ({int(elapsed // 60)}분 {int(elapsed % 60)}초 소요)")
    print(f" 저장된 파일: {cache_path}")
    print(" 대시보드에서 0.1초 만에 즉시 조회가 가능해집니다.")
    print("==================================================")

if __name__ == "__main__":
    main()
