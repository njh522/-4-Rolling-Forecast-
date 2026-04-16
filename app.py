import streamlit as st
import pandas as pd
from prophet import Prophet
import plotly.express as px
import plotly.graph_objects as go
import datetime
import data_processor as dp
import importlib
importlib.reload(dp)
import sys

# 1. 앱 제목 및 페이지 설정
st.set_page_config(page_title="생산판매회의 AI 롤링 대시보드", layout="wide", page_icon="🏭", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Noto+Sans+KR:wght@300;400;500;700&display=swap');
html, body, [class*="css"]  { font-family: 'Inter', 'Noto Sans KR', sans-serif; }
div[data-testid="metric-container"] {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 20px;
    transition: transform 0.2s;
}
div[data-testid="metric-container"]:hover { transform: translateY(-5px); border: 1px solid rgba(255, 255, 255, 0.3); }
.stTabs [data-baseweb="tab-list"] { gap: 15px; }
.stTabs [data-baseweb="tab"] { border-radius: 5px 5px 0px 0px; padding: 10px 20px; background-color: transparent; border-bottom: 2px solid transparent; }
.stTabs [aria-selected="true"] { border-bottom: 2px solid #FF3366; color: #FF3366 !important; font-weight:bold; }
h1, h2, h3 { color: #F8F9FA; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

st.title("🏭 생산판매회의 전용 4개월 Rolling Forecast 시스템 (V5.0)")
st.markdown("<p style='color:#A0AEC0; font-size:1.1rem;'>고객사 FCST에 의존하던 방식을 탈피하여, <strong>과거 3년치 출하 데이터와 우리나라 명절(휴일), 고객사 고유의 긴급 오더/성수기 기질율</strong>을 토대로 다음 달부터 4개월치 필요 자재/물량을 AI가 독립적으로 산출합니다.</p>", unsafe_allow_html=True)

base_dir = r"c:\Users\power\OneDrive\문서\PowernetMessenger"

@st.cache_data
def load_dashboard_v5():
    sales_df = dp.load_and_merge_data(base_dir)
    if sales_df is None or sales_df.empty:
        return None, None
    analysis_df = dp.analyze_models(sales_df)
    return sales_df, analysis_df

sales_df, analysis_df = load_dashboard_v5()

if sales_df is None:
    st.error(f"데이터를 불러오지 못했습니다. 경로 확인: {base_dir}")
    st.stop()

st.markdown("### 📊 전사 고객사 기질 요약")
col1, col2, col3 = st.columns(3)
with col1:
    total_customers = sales_df['customer'].nunique()
    st.metric("총 등록 고객사 / 모델 수", f"{total_customers} 사 / {len(analysis_df)} 종")
with col2:
    vol_cnt = len(analysis_df[analysis_df['불규칙오더(변동성) 등급'].str.contains('극심')])
    st.metric("🚨 긴급 오더 잦은 요주의 모델 (버퍼필수)", f"{vol_cnt:,} 종")
with col3:
    season_cnt = len(analysis_df[~analysis_df['역대 데이터 성수기 패턴'].str.contains('부족|균등|없음')])
    st.metric("⏰ 계절성(시즈널리티) 보유 모델", f"{season_cnt:,} 종")

st.markdown("---")

tab1, tab2, tab3 = st.tabs([
    "🎯 [메인] 영업/생판회의 4개월치 확정 롤링 플랜", 
    "🏢 고객사/제품별 오더 습성 전체 목록", 
    "🔍 단일 품목 딥-시계열 및 외부/명절요인 차트"
])

# 1. 생판회의용
with tab1:
    st.subheader("🎯 영업사원 맞춤형 M~M+3 롤링 Forecast")
    st.markdown("당월 1일부터 +3개월까지 총 4개월간의 예상 물량을 보여줍니다. 담당자는 모델 옆에 표기된 **[성수기/변동성 알람]**을 참고하여 FCST가 없더라도 자재 발주량(안전 버퍼 포함)을 즉각 타결할 수 있습니다.")
    
    if st.button("🚀 전체 모델 4개월물량 AI 계산 추출", type="primary"):
        with st.spinner("한국 공휴일 반영 및 4개월치 Forecast Rolling 연산 중입니다..."):
            pred_df, tgt_months = dp.generate_rolling_4m_forecast(sales_df)
            
            # Merge with analysis profile
            final_df = pred_df.merge(analysis_df, how='left', on=['업체(거래선)', 'model'])
            
            # Reorder nicely
            month_cols = [f"{mon.year}년 {mon.month}월" for mon in tgt_months]
            cols = ['업체(거래선)', 'model', '불규칙오더(변동성) 등급', '가이던스(액션플랜)', '역대 데이터 성수기 패턴'] + month_cols + ['4개월 총합계(자재준비)']
            show_final = final_df[cols].sort_values(by='4개월 총합계(자재준비)', ascending=False).reset_index(drop=True)
            
            st.dataframe(show_final, use_container_width=True, height=600)
            
            csv = show_final.to_csv(index=False).encode('utf-8-sig')
            st.download_button("생판회의 결과 엑셀 반출 (CSV)", data=csv, file_name="영업회의_4m_Rolling_Forecast_kr.csv")

# 2. 고객사 분석
with tab2:
    st.subheader("🏢 업체별 오더 습성 및 기질 파노라마")
    st.markdown("특정 업체가 FCST 관리를 잘 안 하고 갑자기 들이닥치는지(극심), 혹은 매달 꼬박꼬박 가져가는 안정형 효자(안정)인지 3년 치 표준편차를 기반으로 점수화(CV 등급)한 표입니다.")
    st.dataframe(analysis_df[['업체(거래선)', 'model', '불규칙오더(변동성) 등급', '가이던스(액션플랜)', '역대 데이터 성수기 패턴']], use_container_width=True, height=500)

# 3. 차트
with tab3:
    st.subheader("🔍 담당자 눈으로 확인하는 딥-시계열 & 사이클 증명 차트")
    st.markdown("AI 알고리즘이 도대체 무슨 근거로 특정 달에 발주가 찍힌다고 보았는지 시계열 분리도(Trend vs Seasonality)를 확인하세요.")
    
    colA, colB = st.columns(2)
    with colA:
        cust_list = sorted(sales_df['customer'].unique())
        selected_cust = st.selectbox("1. 업체(거래선) 선택", cust_list)
    with colB:
        model_list = sorted(sales_df[sales_df['customer'] == selected_cust]['model'].unique())
        selected_model = st.selectbox("2. 분석할 모델 선택", model_list) if model_list else None
            
    if selected_model:
        model_df = sales_df[(sales_df['customer'] == selected_cust) & (sales_df['model'] == selected_model)].sort_values(by='ds')
        
        # 합계 처리
        m_df_run = model_df.groupby('ds')['y'].sum().reset_index()
        
        st.write(f"과거 총 {len(m_df_run)}개월 차의 데이터가 학습되었습니다.")
        fig = px.line(m_df_run, x="ds", y="y", title="📊 과거 물동량 스파이크 차트", markers=True, template="plotly_dark")
        fig.update_traces(line_color='#FF3366')
        st.plotly_chart(fig, use_container_width=True)
        
        if len(m_df_run) >= 12:
            m = Prophet(yearly_seasonality=True, daily_seasonality=False, weekly_seasonality=False)
            m.add_country_holidays(country_name='KR')
            m.fit(m_df_run)
            
            future = m.make_future_dataframe(periods=12, freq='MS')
            forecast = m.predict(future)
            
            st.markdown("#### ⏳ AI 계절성(매년 고정되는 성수기 사이클) 성분 추출결과")
            fig_comp = m.plot_components(forecast)
            st.pyplot(fig_comp)
            st.info("※ 위 차트의 두 번째 패널(yearly)을 보시면 1월부터 12월까지 매해 평균적으로 어느 달에 오르막길을 타는지(초과 시즈널리티) 바로 확인할 수 있습니다.")
        else:
            st.warning("데이터가 12개월(1년) 어치 이상 확보되어야 연별 계절성 사이클을 추적할 수 있습니다.")
