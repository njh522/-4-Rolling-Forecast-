# 🏭 PowerNet 생판회의 지능형 수요 예측 시스템 (V5.0)

본 프로젝트는 과거 3개년의 판매 실적 데이터를 딥러닝(Prophet) 기반으로 분석하여, 차기 생산판매회의에서 요구되는 **4개월 Rolling Forecast(당월 포함 4개월 물량)**를 자동으로 산출해 내는 영업사원 및 자재 조달 맞춤형 대시보드입니다.

## 🌟 핵심 기능 (Key Features)

### 1. 🎯 4개월 Rolling Forecast (생판 룰 매칭)
*   일반적인 연말 종가 예측이 아닌, 제조업 자재/생산 리드타임 마지노선에 맞춘 **M ~ M+3개월 (총 4개월)** 단위의 정밀 타겟 예측 모델.
*   담당자(영업사원)는 FCST(고객사 예상 물량)가 없는 고객이더라도, AI가 역연산한 4개월 치 수량을 표 형식으로 즉시 다운받아 자재 발주용 데이터로 활용 가능합니다.

### 2. 🚨 불규칙 오더 변동성(Volatility) 경보 시스템
*   FCST 제출 없이 갑작스럽게 긴급 오더를 요청하여 결품을 유발하는 악성 패턴을 추적합니다.
*   과거 3년간 실적의 산포도(표준편차, CV 계수)를 연산하여 변동성 등급을 도출.
*   `[🚨 극심 (오차율 N%)]`: "FCST를 무시한 오더가 잦으므로 버퍼(Buffer) 물량 강제 확보 요망"과 같은 [가이던스/액션 플랜]을 시스템이 직접 지시합니다.

### 3. ⏰ 고객사/품목별 성수기 자동 인지
*   특정 고객사의 제품군이 연중 어느 계절에 발주가 폭발하는지를 시계열 분석을 통해 역추적합니다.
*   `[데이터 성수기 패턴: 9~10월 폭발]`과 같이 레이블(Label)화 하여, 담당자가 향후 생산 캐파(Capa) 증진의 객관적 근거 자료로 제시할 수 있습니다.

### 4. 🇰🇷 한국 시장 외부 환경 변수 인지
*   물동량 변동폭에 영향을 미치는 외부 요인(예: 한국 명절 및 공휴일로 인한 영업일 축소)을 Facebook Prophet 코어 알고리즘의 훈련 파라미터(`add_country_holidays`)로 주입하여, 오차율을 최소화시킨 한국 실정화 버전을 탑재했습니다.

---

## 💻 구현 기술스택 (Tech Stack)
*   **Backend & Data Processing**: Python 3, Pandas, Numpy
*   **AI Forecasting Engine**: Facebook Prophet (시계열 예측 및 Seasonality 분해)
*   **Frontend Dashboard UI**: Streamlit (Glassmorphism & Dark mode 커스텀 CSS 적용)
*   **Interactive Data Visualization**: Plotly Express & Graph_objects

---

## 🛠️ 설치 및 실행 방법 (How to Run)

### 1. 필요 라이브러리 설치
이 프로젝트를 구동하기 위해 아래 패키지들을 설치해야 합니다.
```bash
pip install pandas numpy streamlit prophet plotly openpyxl
```

### 2. 앱 구동 (Localhost)
터미널(또는 CMD)에서 프로젝트 최상위 폴더(`powernet_forecasting`)로 이동한 후, 다음 명령어를 실행하면 웹 대시보드가 열립니다.
```bash
streamlit run app.py
```

### 3. 데이터 로딩 위치
*   코드 상 `base_dir`에 원천 엑셀 파일(23년, 24년, 25년 매출 실적.xlsx)이 위치해야 정상적으로 자동 병합(Merge) 및 분석 파이프라인이 가동됩니다.

---

## 📁 주요 파일 설명 (Structure)
*   `app.py`: Streamlit 대시보드 구조 및 프리미엄 웹 UI 렌더링을 담당하는 메인 프론트엔드 파일.
*   `data_processor.py`: 엑셀 파일(다중 헤더) 스크래핑 구조체, 수식 연산(변동성/CV), 그리고 Prophet 엔진 훈련 등 시스템의 백엔드 신경망 역할을 수행.
*   `test_parse_logic.py` (옵션): 엑셀 전처리(Forward Fill) 로직 테스트 모듈.
