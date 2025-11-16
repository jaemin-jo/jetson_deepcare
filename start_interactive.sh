#!/bin/bash

# DeepCare AI - 완전 인터랙티브 대시보드

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🚀 DeepCare AI - 인터랙티브 대화형 대시보드 시작..."
echo ""

# 필요한 패키지 확인 및 설치
echo "📦 패키지 확인 중..."

# Flask-CORS
pip list | grep -i flask-cors > /dev/null
if [ $? -ne 0 ]; then
    echo "   Flask-CORS 설치 중..."
    pip install flask-cors
fi

# MediaPipe
pip list | grep -i mediapipe > /dev/null
if [ $? -ne 0 ]; then
    echo "   MediaPipe 설치 중..."
    pip install mediapipe
fi

# SciPy
pip list | grep -i scipy > /dev/null
if [ $? -ne 0 ]; then
    echo "   SciPy 설치 중..."
    pip install scipy
fi

echo ""
echo "✅ 모든 패키지 준비 완료!"
echo ""
echo "✨ 활성화된 기능:"
echo "   ✅ 3열 레이아웃 (대화 | 비디오 | 바이탈)"
echo "   ✅ 실시간 AI 대화 (OpenAI GPT)"
echo "   ✅ 음성 입력/출력"
echo "   ✅ 468 Face Mesh"
echo "   ✅ rPPG 심박수 측정"
echo ""

python3 run_interactive_dashboard.py

