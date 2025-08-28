import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns

# 페이지 설정
st.set_page_config(
    page_title="서울교육대학교 Streamlit 데이터 분석 앱",
    page_icon="📊",
    layout="wide"
)

# 메인 타이틀
st.title("📊 Seoul National University of Education App Programming")
st.markdown("---")

# 샘플 데이터 생성
@st.cache_data
def generate_sample_data():
    np.random.seed(42)
    dates = pd.date_range('2025-01-01', periods=100, freq='D')
    data = pd.DataFrame({
        'Date': dates,
        'Score': np.random.normal(80, 10, 100),
        'Students': np.random.poisson(50, 100),
        'Attendance': np.random.uniform(0.9, 1.0, 100),
        'Attendance_Days': np.random.randint(0, 100, 100)
    })
    return data

# 데이터 로드
data = generate_sample_data()

# 사이드바
st.sidebar.header("🎛️ 메인 설정")

# 첫 번째 사이드바 섹션: 차트 설정
st.sidebar.markdown("### 📊 Chart Settings")
chart_type = st.sidebar.selectbox(
    "Select Chart Type",
    ["Line Chart", "Bar Chart", "Scatter Plot", "Histogram", "Box Plot"],
)

# 두 번째 사이드바 섹션: 데이터 필터링
st.sidebar.markdown("### 🔍 Data Filtering")
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(data['Date'].min(), data['Date'].max()),
    min_value=data['Date'].min(),
    max_value=data['Date'].max(),
    key="date_range",
    help="Select date range",
    on_change=lambda: st.session_state.pop("date_range", None)
)

min_score = st.sidebar.slider("Minimum Score", 60, 100, 60, 5)
max_students = st.sidebar.slider("Maximum Students", 0, 100, 100, 5)
min_attendance = st.sidebar.slider("Minimum Attendance Rate", 0.9, 1.0, 0.9, 0.01)

# 세 번째 사이드바 섹션: 차트 스타일링
st.sidebar.markdown("### 🎨 Chart Styling")
chart_theme = st.sidebar.selectbox(
    "Chart Theme",
    ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"]
)

color_scheme = st.sidebar.selectbox(
    "Color",
    ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]
)

# 네 번째 사이드바 섹션: 데이터 처리 옵션
st.sidebar.markdown("### ⚙️ Data Processing")
smoothing = st.sidebar.checkbox("Apply Data Smoothing", value=False)
if smoothing:
    window_size = st.sidebar.slider("Smoothing Window Size", 3, 21, 7, 2)

aggregation = st.sidebar.selectbox(
    "Data Aggregation Method",
    ["Daily", "Weekly", "Monthly"]
)

# 다섯 번째 사이드바 섹션: 내보내기 설정
st.sidebar.markdown("### 💾 Export Settings")
export_format = st.sidebar.selectbox(
    "Export Format",
    ["CSV", "Excel", "JSON"]
)

include_charts = st.sidebar.checkbox("Include Chart Images", value=False)

# 데이터 필터링 적용
filtered_data = data[
    (data['Score'] >= min_score) & 
    (data['Students'] <= max_students) &
    (data['Attendance'] >= min_attendance)
]

# 날짜 범위 필터링
if len(date_range) == 2:
    start_date, end_date = date_range
    filtered_data = filtered_data[
        (filtered_data['Date'] >= pd.Timestamp(start_date)) & 
        (filtered_data['Date'] <= pd.Timestamp(end_date))
    ]

# 데이터 집계
if aggregation == "Weekly":
    filtered_data = filtered_data.set_index('Date').resample('W').mean().reset_index()
elif aggregation == "Monthly":
    filtered_data = filtered_data.set_index('Date').resample('M').mean().reset_index()

# 데이터 스무딩
if smoothing:
    filtered_data['Score_Smoothed'] = filtered_data['Score'].rolling(window=window_size, center=True).mean()
    filtered_data['Students_Smoothed'] = filtered_data['Students'].rolling(window=window_size, center=True).mean()

# 메인 컨텐츠
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📈 데이터 시각화")
    
    # 차트 테마 설정
    if chart_theme != "plotly":
        px.defaults.template = chart_theme
    
    if chart_type == "Line Chart":
        if smoothing and 'Score_Smoothed' in filtered_data.columns:
            fig = px.line(filtered_data, x='Date', y=['Score', 'Score_Smoothed'], 
                         title='Score Trend (Original + Smoothed)', color_discrete_sequence=[color_scheme])
        else:
            fig = px.line(filtered_data, x='Date', y='Score', title='Score Trend', 
                         color_discrete_sequence=[color_scheme])
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "Bar Chart":
        if smoothing and 'Students_Smoothed' in filtered_data.columns:
            fig = px.bar(filtered_data, x='Date', y=['Students', 'Students_Smoothed'], 
                         title='Daily Student Count (Original + Smoothed)', color_discrete_sequence=[color_scheme])
        else:
            fig = px.bar(filtered_data, x='Date', y='Students', title='Daily Student Count', 
                         color_discrete_sequence=[color_scheme])
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "Scatter Plot":
        fig = px.scatter(filtered_data, x='Students', y='Score', color='Attendance', 
                        title='Students vs Score (Color: Attendance Rate)', color_continuous_scale='viridis')
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "Histogram":
        fig = px.histogram(filtered_data, x='Score', title='Score Distribution', 
                          color_discrete_sequence=[color_scheme])
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "Box Plot":
        fig = px.box(filtered_data, y='Score', title='Score Distribution', 
                     color_discrete_sequence=[color_scheme])
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("📊 Data Statistics")
    st.metric("Highest Score", f"{filtered_data['Score'].max():.1f} points")
    st.metric("Average Score", f"{filtered_data['Score'].mean():.1f} points")
    st.metric("Average Students", f"{filtered_data['Students'].mean():.1f} students")
    st.metric("Average Attendance", f"{filtered_data['Attendance'].mean():.1%}")
    st.metric("Data Points", f"{len(filtered_data)} items")
    
    st.subheader("🔍 Data Preview")
    st.dataframe(filtered_data.tail(), use_container_width=True)
    
    # 필터링 정보 표시
    st.subheader("⚙️ Current Filter Settings")
    st.write(f"**Score Range:** {min_score} ~ 100 points")
    st.write(f"**Student Count Range:** 0 ~ {max_students} students")
    st.write(f"**Attendance Rate Range:** {min_attendance:.1%} ~ 100%")
    if len(date_range) == 2:
        st.write(f"**Date Range:** {date_range[0]} ~ {date_range[1]}")
    st.write(f"**Aggregation Method:** {aggregation}")
    if smoothing:
        st.write(f"**Smoothing:** Applied (Window Size: {window_size})")

# 데이터 다운로드
st.markdown("---")
st.subheader("💾 Data Download")

# 내보내기 형식에 따른 파일 생성
if export_format == "CSV":
    export_data = filtered_data.to_csv(index=False)
    file_extension = "csv"
    mime_type = "text/csv"
elif export_format == "Excel":
    # Excel 내보내기를 위한 임시 파일 생성
    import io
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        filtered_data.to_excel(writer, sheet_name='Data', index=False)
    export_data = buffer.getvalue()
    file_extension = "xlsx"
    mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
elif export_format == "JSON":
    export_data = filtered_data.to_json(orient='records', force_ascii=False, indent=2)
    file_extension = "json"
    mime_type = "application/json"

# 파일명 생성
filename = f"filtered_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"

st.download_button(
    label=f"{export_format} 다운로드",
    data=export_data,
    file_name=filename,
    mime=mime_type
)

# 차트 이미지 포함 옵션
if include_charts and chart_type in ["Line Chart", "Bar Chart", "Scatter Plot"]:
    st.write("📊 Chart images will also be downloaded.")

# 추가 기능
st.markdown("---")
st.subheader("🎯 Additional Features")

# 데이터 요약 정보
st.write("**📊 Data Summary**")
st.write(f"Filtered Data: {len(filtered_data)} items (Total: {len(data)} items)")

# 상관관계 분석
st.write("**🔗 Correlation Analysis**")
correlation = filtered_data[['Score', 'Students', 'Attendance']].corr()
fig, ax = plt.subplots(figsize=(6, 4))
sns.heatmap(correlation, annot=True, cmap='coolwarm', center=0, ax=ax)
st.pyplot(fig)

# 시계열 분석
st.write("**📈 Time Series Analysis**")
if len(filtered_data) > 1:
    # 이동평균 계산
    window_sizes = [3, 7, 14]
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for window in window_sizes:
        if len(filtered_data) >= window:
            ma = filtered_data['Score'].rolling(window=window).mean()
            ax.plot(filtered_data['Date'], ma, label=f'{window}-day Moving Average')
    
    ax.plot(filtered_data['Date'], filtered_data['Score'], label='Original Data', alpha=0.7)
    ax.set_title('Score Time Series Analysis (Moving Average)')
    ax.set_xlabel('Date')
    ax.set_ylabel('Score')
    ax.legend()
    ax.tick_params(axis='x', rotation=45)
    st.pyplot(fig)

# 푸터
st.markdown("---")
st.markdown("🎉 한 학기 동안 의미있는 시간 보내요!")

