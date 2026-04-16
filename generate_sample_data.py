import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_data():
    print("샘플 데이터를 생성합니다...")
    
    # 2021년 1월부터 시작하여 3년치(36개월) 데이터 생성
    start_date = datetime(2021, 1, 1)
    dates = [start_date + pd.DateOffset(months=i) for i in range(36)]
    
    models = ['COWAY-CHPI-6500L', 'COWAY-AP-1018F', 'COWAY-BA20-B']
    
    records = []
    for model in models:
        # 모델별 기본 판매량 (Base volume)
        base_vol = np.random.randint(500, 2000)
        
        for idx, d in enumerate(dates):
            # 계절성 추가 요소 (예: 여름(7,8)에 피크, 겨울에 드랍 등 모델별로 다르게)
            season = 0
            if 'CHPI' in model: # 정수기: 여름 성수기
                if d.month in [6, 7, 8]:
                    season = base_vol * 0.5
            elif 'AP' in model: # 공청기: 봄, 가을 미세먼지 성수기
                if d.month in [3, 4, 5, 10, 11]:
                    season = base_vol * 0.6
            elif 'BA' in model: # 비데: 겨울 성수기
                if d.month in [11, 12, 1, 2]:
                    season = base_vol * 0.4
                    
            # 트렌드 (점진적 증가)
            trend = idx * 15
            
            # 노이즈 (무작위 변동)
            noise = np.random.normal(0, base_vol * 0.1)
            
            # 최종 수량 계산
            y = int(max(0, base_vol + season + trend + noise))
            
            records.append({
                'ds': d.strftime('%Y-%m-%d'),
                'model': model,
                'y': y
            })
            
    df = pd.DataFrame(records)
    
    # 파일 저장
    df.to_csv('coway_sample_data.csv', index=False)
    print("완료! 'coway_sample_data.csv' 파일이 생성되었습니다.")

if __name__ == "__main__":
    create_sample_data()
