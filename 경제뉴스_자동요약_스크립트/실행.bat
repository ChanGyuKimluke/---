@echo off
chcp 65001 > nul
cd /d "%~dp0"

echo [%date% %time%] 경제뉴스 수집 시작
python 경제뉴스_수집.py

if %errorlevel% neq 0 (
    echo 오류 발생. requirements.txt 패키지를 설치했는지 확인하세요.
    echo pip install -r requirements.txt
    pause
)
