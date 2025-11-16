#!/bin/bash

# DeepCare AI - 로깅 활성화 실행

cd /home/jaemin/deepcare_ai
source venv/bin/activate

# 기존 로그 백업
if [ -f deepcare.log ]; then
    mv deepcare.log deepcare.log.old
fi

echo "================================================================"
echo "🚀 DeepCare AI - 로깅 모드"
echo "================================================================"
echo ""
echo "✅ 활성화된 기능:"
echo "   📝 모든 오류 자동 기록"
echo "   ⏰ 30초마다 상태 리포트"
echo "   📊 종료 시 오류 요약"
echo "   💾 로그 파일: deepcare.log"
echo ""
echo "================================================================"
echo ""

# 실행
python3 run_realtime_voice.py 2>&1 | tee -a deepcare_terminal.log

echo ""
echo "================================================================"
echo "📋 실행 완료!"
echo "================================================================"
echo ""
echo "📂 생성된 로그:"
echo "   - deepcare.log (애플리케이션 로그)"
echo "   - deepcare_terminal.log (전체 터미널 출력)"
echo ""
echo "🔍 로그 확인:"
echo "   tail -50 deepcare.log"
echo "   grep ERROR deepcare.log"
echo ""
echo "================================================================"

