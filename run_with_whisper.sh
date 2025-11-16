#!/bin/bash

# DeepCare AI - Whisper 음성 인식 모드 실행

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🎤 DeepCare AI - Whisper 음성 인식 모드"
echo ""
echo "⚠️  주의: Whisper 모델 로드에 시간이 걸릴 수 있습니다."
echo ""
echo "사용 가능한 명령어:"
echo "  start - 시스템 시작"
echo "  stop  - 시스템 정지"
echo "  talk  - 음성 입력 모드 (5초간 녹음)"
echo "  exit  - 종료"
echo ""

# Whisper 활성화
python3 app.py --no-gui --whisper

