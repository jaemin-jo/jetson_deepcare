#!/bin/bash

# Google Gemini API 설정 스크립트

cd /home/jaemin/deepcare_ai
source venv/bin/activate

echo "================================================================"
echo "🤖 Google Gemini API 설정"
echo "================================================================"
echo ""
echo "✨ Gemini 1.5 Pro 장점:"
echo "   ✅ 무료 (하루 1500회)"
echo "   ✅ GPT-4급 성능"
echo "   ✅ 매우 길고 자세한 답변"
echo "   ✅ 빠른 응답 속도"
echo ""
echo "================================================================"
echo ""

# google-generativeai 설치
echo "📦 Gemini 패키지 설치 중..."
pip install google-generativeai

echo ""
echo "✅ 설치 완료!"
echo ""
echo "📝 다음 단계:"
echo ""
echo "1. Gemini API 키 발급:"
echo "   https://aistudio.google.com/app/apikey"
echo ""
echo "2. API 키 입력:"
read -p "   Gemini API 키를 입력하세요: " gemini_key

if [ ! -z "$gemini_key" ]; then
    # .env 파일 업데이트
    if grep -q "GEMINI_API_KEY=" .env; then
        sed -i "s/GEMINI_API_KEY=.*/GEMINI_API_KEY=$gemini_key/" .env
    else
        echo "GEMINI_API_KEY=$gemini_key" >> .env
    fi
    
    echo ""
    echo "✅ Gemini API 키가 설정되었습니다!"
else
    echo ""
    echo "⚠️  API 키가 입력되지 않았습니다."
    echo "   나중에 .env 파일을 직접 수정하세요:"
    echo "   nano .env"
fi

echo ""
echo "================================================================"
echo "🎉 Gemini 설정 완료!"
echo "================================================================"
echo ""
echo "🚀 실행:"
echo "   ./start_realtime_voice.sh"
echo ""
echo "💡 Gemini가 OpenAI보다 우선 사용됩니다."
echo "================================================================"

