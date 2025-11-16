#!/bin/bash

# ffmpeg 설치 스크립트 (Whisper 음성 인식용)

echo "🎬 ffmpeg 설치 중..."
echo ""

sudo apt-get update
sudo apt-get install -y ffmpeg

echo ""
echo "✅ ffmpeg 설치 완료!"
echo ""

# 버전 확인
ffmpeg -version | head -1

echo ""
echo "🎤 이제 Whisper 음성 인식을 사용할 수 있습니다!"
echo ""
echo "실행: ./run_with_whisper.sh"

