#!/bin/bash

# 웹 기반 실시간 얼굴 인식 뷰어

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🌐 Flask 설치 확인 중..."
pip list | grep -i flask > /dev/null

if [ $? -ne 0 ]; then
    echo "📦 Flask 설치 중..."
    pip install flask
fi

echo ""
echo "🎥 웹 기반 얼굴 인식 뷰어 시작..."
echo ""

python3 run_with_display.py

