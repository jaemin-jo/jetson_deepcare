#!/bin/bash

# 음성 비서 완전 설정 스크립트

echo "================================================================"
echo "🎤 DeepCare AI - 음성 비서 완전 설정"
echo "================================================================"
echo ""

cd /home/jaemin/deepcare_ai
source venv/bin/activate

# 1. ffmpeg 설치
echo "1️⃣  ffmpeg 설치 중..."
sudo apt-get update
sudo apt-get install -y ffmpeg

echo ""
echo "✅ ffmpeg 설치 완료"
echo ""

# 2. 오디오 패키지 확인
echo "2️⃣  오디오 패키지 확인 중..."
sudo apt-get install -y portaudio19-dev python3-pyaudio alsa-utils

echo ""
echo "✅ 오디오 패키지 설치 완료"
echo ""

# 3. 마이크 테스트
echo "3️⃣  마이크 테스트"
echo ""
echo "사용 가능한 마이크:"
arecord -l

echo ""
read -p "마이크 테스트를 진행하시겠습니까? (y/N): " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🎤 5초간 녹음합니다... (말씀해 주세요)"
    arecord -d 5 -f cd test_recording.wav
    
    echo ""
    echo "🔊 녹음된 음성을 재생합니다..."
    aplay test_recording.wav
    
    rm -f test_recording.wav
    echo ""
fi

# 4. OpenAI API 설정
echo "4️⃣  OpenAI API 설정 (선택사항)"
echo ""
echo "더 자연스러운 대화를 위해 OpenAI API를 사용할 수 있습니다."
echo ""
read -p "OpenAI API 키를 설정하시겠습니까? (y/N): " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    if [ ! -f .env ]; then
        cp .env.example .env
    fi
    
    echo ""
    echo "OpenAI API 키를 입력하세요 (sk-로 시작):"
    read -r api_key
    
    if [[ $api_key == sk-* ]]; then
        sed -i "s/your_openai_api_key_here/$api_key/" .env
        echo "✅ API 키가 .env 파일에 저장되었습니다"
    else
        echo "⚠️  올바른 API 키 형식이 아닙니다"
    fi
fi

echo ""
echo "================================================================"
echo "✅ 음성 비서 설정 완료!"
echo "================================================================"
echo ""
echo "🚀 이제 완전 통합 모드를 실행하세요:"
echo ""
echo "   ./run_full_assistant.sh"
echo ""
echo "또는 개별 실행:"
echo ""
echo "   터미널 1: ./start_web_viewer.sh    (화면)"
echo "   터미널 2: ./run_with_whisper.sh    (음성)"
echo ""
echo "================================================================"

