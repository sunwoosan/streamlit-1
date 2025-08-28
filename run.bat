@echo off
echo 🚀 Streamlit 애플리케이션을 시작합니다...

REM 가상환경이 있는지 확인하고 활성화
if exist "venv" (
    echo 📦 가상환경을 활성화합니다...
    call venv\Scripts\activate.bat
) else (
    echo 📦 가상환경을 생성합니다...
    python -m venv venv
    call venv\Scripts\activate.bat
    
    echo 📦 필요한 패키지를 설치합니다...
    pip install -r requirements.txt
)

echo 🌐 Streamlit 앱을 실행합니다...
echo 📱 브라우저에서 http://localhost:8501 으로 접속하세요
echo ⏹️  종료하려면 Ctrl+C를 누르세요

streamlit run app.py
pause
