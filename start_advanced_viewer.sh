#!/bin/bash

# DeepCare AI - 고급 헬스케어 대시보드 시작

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🚀 고급 헬스케어 대시보드 초기화 중..."
echo ""

# MediaPipe 설치 확인
pip list | grep -i mediapipe > /dev/null
if [ $? -ne 0 ]; then
    echo "📦 MediaPipe 설치 중..."
    pip install mediapipe
fi

# Flask 확인
pip list | grep -i flask > /dev/null
if [ $? -ne 0 ]; then
    echo "📦 Flask 설치 중..."
    pip install flask
fi

echo ""
echo "✨ 고급 기능 활성화:"
echo "   ✅ 얼굴 메쉬 (468 포인트)"
echo "   ✅ rPPG 심박수 측정"
echo "   ✅ 실시간 바이탈 사인"
echo "   ✅ 인터랙티브 차트"
echo ""

python3 run_advanced_display.py

