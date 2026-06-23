import data_processor as dp
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"

if __name__ == '__main__':
    print("1. Extract inventory test...")
    inv_df = dp.extract_inventory(base_dir)
    print("Inventory DF shape:", inv_df.shape)
    print(inv_df.head(5))

    print("\n2. Load and merge sales test...")
    sales_df = dp.load_and_merge_data(base_dir)
    print("Sales DF shape:", sales_df.shape)
    print(sales_df.head(5))

    print("\n3. Analyze models test...")
    analysis_df = dp.analyze_models(sales_df)
    print("Analysis DF shape:", analysis_df.shape)
    print(analysis_df.head(5))

    print("\n4. Generate rolling forecast test (Prophet)...")
    # 최적화된 로직 검증을 위해 전체 모델에 대해 롤링 예측을 실행합니다.
    pred_df, tgt_months = dp.generate_rolling_4m_forecast(sales_df)
    print("Forecast DF shape:", pred_df.shape)

    print("\n5. Join and calculate Net Requirements...")
    final_df = pred_df.merge(analysis_df, how='left', on=['업체(거래선)', 'model'])
    final_df = final_df.merge(inv_df, how='left', on='model')
    final_df = dp.calculate_net_requirements(final_df)

    cols = ['업체(거래선)', 'model', '불규칙오더(변동성) 등급', '현재 실재고량', '4개월 총합계(자재준비)', '순소요량', '최종 추천 조달량']
    final_df[cols].head(10).to_csv('test_result.csv', index=False, encoding='utf-8-sig')
    print("Successfully generated test_result.csv without console encoding issues!")
