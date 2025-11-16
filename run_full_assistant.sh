#!/bin/bash

# DeepCare AI - 완전 통합 음성 대화형 비서
# 웹 화면 + 음성 대화 + AI 통합

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "================================================================"
echo "🏥 DeepCare AI - 완전 통합 음성 비서 모드"
echo "================================================================"
echo ""
echo "✅ 포함된 기능:"
echo "   1. 실시간 얼굴 인식 (웹 브라우저)"
echo "   2. 음성 인식 (Whisper STT)"
echo "   3. AI 대화 (GPT 또는 로컬)"
echo "   4. 음성 출력 (TTS)"
echo "   5. 건강 모니터링"
echo ""
echo "⚠️  사전 준비:"
echo "   - ffmpeg 설치됨"
echo "   - 마이크 연결됨"
echo "   - OpenAI API 키 설정 (선택사항)"
echo ""
echo "================================================================"
echo ""

# ffmpeg 확인
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ ffmpeg가 설치되지 않았습니다!"
    echo "   설치: sudo apt-get install -y ffmpeg"
    echo ""
    read -p "지금 설치하시겠습니까? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sudo apt-get install -y ffmpeg
    else
        exit 1
    fi
fi

# OpenAI API 확인
if [ -f .env ]; then
    if grep -q "OPENAI_API_KEY=sk-" .env; then
        echo "✅ OpenAI API 키 발견 - GPT 모드로 실행"
        USE_OPENAI="--openai"
    else
        echo "ℹ️  OpenAI API 키 없음 - 로컬 모드로 실행"
        USE_OPENAI=""
    fi
else
    echo "ℹ️  .env 파일 없음 - 로컬 모드로 실행"
    USE_OPENAI=""
fi

echo ""
echo "🚀 완전 통합 모드 시작..."
echo ""
echo "📱 웹 화면: http://localhost:5000"
echo "🎤 음성 대화: 'talk' 명령어 입력"
echo ""

# 통합 모드 실행
python3 app.py --no-gui --whisper $USE_OPENAI

