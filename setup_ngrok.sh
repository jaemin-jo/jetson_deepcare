#!/bin/bash
# ngrok 설치 및 설정 스크립트

echo "🚀 ngrok 설치 중..."
echo ""

# ngrok이 이미 설치되어 있는지 확인
if command -v ngrok &> /dev/null; then
    echo "✅ ngrok이 이미 설치되어 있습니다!"
    ngrok version
    echo ""
    echo "💡 사용 방법:"
    echo "   1. 터미널에서 실행: ngrok http 5000"
    echo "   2. 나오는 링크 (예: https://xxxx.ngrok.io)를 복사"
    echo "   3. 다른 사람에게 공유!"
    exit 0
fi

# ngrok 설치
echo "📦 ngrok 설치 중..."
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update
sudo apt install -y ngrok

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ ngrok 설치 완료!"
    echo ""
    echo "🔑 ngrok 인증 필요 (무료 계정):"
    echo "   1. https://dashboard.ngrok.com/signup 에서 가입"
    echo "   2. 인증 토큰 복사"
    echo "   3. 실행: ngrok config add-authtoken YOUR_TOKEN"
    echo ""
    echo "💡 사용 방법:"
    echo "   1. DeepCare AI 실행: ./start_realtime_voice.sh"
    echo "   2. 새 터미널에서: ngrok http 5000"
    echo "   3. 나오는 링크 (예: https://xxxx.ngrok.io)를 복사"
    echo "   4. 다른 사람에게 공유!"
else
    echo "❌ ngrok 설치 실패"
    exit 1
fi

