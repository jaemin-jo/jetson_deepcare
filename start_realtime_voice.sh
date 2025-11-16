#!/bin/bash

# DeepCare AI - 실시간 연속 음성 대화 시스템

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🎙️ DeepCare AI - 실시간 연속 음성 대화 모드"
echo ""
echo "✨ 특징:"
echo "   ✅ 버튼 없이 자동 음성 인식"
echo "   ✅ 연속 대화 가능"
echo "   ✅ Web Speech API (브라우저 내장)"
echo "   ✅ OpenAI GPT 자연스러운 응답"
echo "   ✅ 자동 TTS 음성 출력"
echo ""

# Flask-SocketIO 확인
pip list | grep -i flask-socketio > /dev/null
if [ $? -ne 0 ]; then
    echo "📦 Flask-SocketIO 설치 중..."
    pip install flask-socketio
fi

echo ""
echo "🚀 시스템 시작..."
echo ""

python3 run_realtime_voice.py

