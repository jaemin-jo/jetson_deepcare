#!/bin/bash

# DeepCare AI 콘솔 모드 실행 스크립트

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "🏥 DeepCare AI 시작 중..."
echo ""
echo "사용 가능한 명령어:"
echo "  start - 시스템 시작"
echo "  stop  - 시스템 정지"
echo "  talk  - 대화 모드"
echo "  test  - 카메라 테스트"
echo "  exit  - 종료"
echo ""

python3 app.py --no-gui
