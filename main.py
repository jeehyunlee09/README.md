import streamlit as st
import pandas as pd
import datetime

# 페이지 설정
st.set_page_config(page_title="기온 비교 분석기", layout="wide")

st.title("🌡️ 기온 비교 분석 대시보드")
st.markdown("과거 데이터와 현재 데이터를 비교하여 기온 변화를 분석합니다.")

# 1. 데이터 로드 함수
@st.cache_data
def load_data(uploaded_file=None):
    # 기본 데이터 로드 (파일 경로를 적절히 수정하세요)
    try:
        base_df = pd.read_csv('base_data.csv')
        base_df['날짜'] = pd.to_datetime(base_df['날짜'])
    except FileNotFoundError:
        base_df = pd.DataFrame()

    if uploaded_file is not None:
        new_df = pd.read_csv(uploaded_file)
        new_df['날짜'] = pd.to_datetime(new_df['날짜'])
        # 데이터 통합 및 중복 제거
        combined_df = pd.concat([base_df, new_df]).drop_duplicates(subset=['날짜'], keep='last')
        return combined_df.sort_values('날짜')
    
    return base_df

# 2. 사이드바: 파일 업로드
st.sidebar.header("데이터 설정")
uploaded_file = st.sidebar.file_uploader("추가 데이터 업로드 (CSV)", type=['csv'])
df = load_data(uploaded_file)

if not df.empty:
    # 3. 날짜 선택 UI
    st.sidebar.subheader("비교 기준 설정")
    latest_date = df['날짜'].max()
    selected_date = st.sidebar.date_input("조회할 날짜를 선택하세요", latest_date)
    selected_date = pd.to_datetime(selected_date)

    # 4. 데이터 분석 (동일 날짜 비교)
    # 선택한 날짜의 데이터
    target_data = df[df['날짜'] == selected_date]

    if not target_data.empty:
        current_temp = target_data['기온'].values[0]
        
        # 과거 동일 날짜(월-일이 같은) 데이터 추출
        past_years_data = df[(df['날짜'].dt.month == selected_date.month) & 
                             (df['날짜'].dt.day == selected_date.day) &
                             (df['날짜'].dt.year < selected_date.year)]
        
        st.subheader(f"📅 {selected_date.strftime('%Y년 %m월 %d일')} 분석 결과")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("선택일 기온", f"{current_temp}°C")
            
        if not past_years_data.empty:
            avg_past_temp = past_years_data['기온'].mean()
            diff = current_temp - avg_past_temp
            
            with col2:
                st.metric("과거 평균 대비", f"{diff:.2f}°C", delta=f"{diff:.2f}°C")
            
            st.write(f"ℹ️ 과거 동일 날짜({selected_date.strftime('%m월 %d일')}) 평균 기온인 {avg_past_temp:.2f}°C와 비교한 수치입니다.")
            
            # 시각화: 연도별 해당 날짜 기온 추이
            st.line_chart(past_years_data.set_index(past_years_data['날짜'].dt.year)['기온'])
        else:
            st.warning("비교할 과거 동일 날짜 데이터가 없습니다.")
            
    else:
        st.error("해당 날짜에 대한 데이터가 존재하지 않습니다.")
else:
    st.info("데이터를 업로드하거나 base_data.csv 파일이 필요합니다.")
