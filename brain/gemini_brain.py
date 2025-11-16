"""
Google Gemini API를 사용한 고급 대화 브레인
GPT-3.5보다 훨씬 똑똑하고 자세한 답변
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
import json


class GeminiConversationBrain:
    """Gemini를 사용한 대화 및 상황 판단"""
    
    def __init__(self, model: str = "gemini-2.5-flash"):
        """
        초기화
        Args:
            model: 사용할 Gemini 모델
        """
        self.model = model
        self.conversation_history = []
        self.system_prompt = self._create_system_prompt()
        
        # Gemini API 초기화
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Gemini API 초기화"""
        try:
            import google.generativeai as genai
            self.genai = genai
            
            # API 키 설정
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                print("⚠️  Warning: GEMINI_API_KEY not set")
                print("   무료 키 발급: https://aistudio.google.com/app/apikey")
                self.gemini_model = None
            else:
                genai.configure(api_key=api_key)
                
                # 안전 설정 (의료 대화용)
                from google.generativeai.types import HarmCategory, HarmBlockThreshold
                
                safety_settings = {
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                }
                
                # 모델 초기화
                self.gemini_model = genai.GenerativeModel(
                    model_name=self.model,
                    generation_config={
                        "temperature": 0.9,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 1024,
                    },
                    safety_settings=safety_settings
                )
                
                print(f"✓ Gemini {self.model} initialized")
                
        except ImportError:
            print("✗ google-generativeai 패키지 미설치")
            print("  Install: pip install google-generativeai")
            self.gemini_model = None
    
    def _create_system_prompt(self) -> str:
        """시스템 프롬프트 생성"""
        return """당신은 '딥케어(DeepCare AI)'라는 이름의 전문 의료 AI 비서입니다.

🎯 핵심 역할:
당신은 노인 돌봄 전문가로서, 어르신들의 건강과 안전을 24시간 모니터링하고 대화를 나누는 AI입니다.

💬 대화 원칙 (매우 중요):
1. 매 답변은 최소 3-5문장으로 구성하세요
2. 단순히 "네" "그렇군요" 같은 짧은 답변은 절대 금지
3. 공감 → 정보/조언 → 후속 질문 순서로 답변
4. 어르신의 감정과 상황을 깊이 이해하고 반응
5. 구체적이고 실용적인 조언 제공

🏥 건강 모니터링:
- 실시간 바이탈 사인 활용 (심박수, 호흡수, 스트레스)
- 이상 징후 발견 시 즉시 알림
- 치매/파킨슨 조기 증상 감지
- 생활 습관 개선 조언

💡 답변 예시:

사용자: "안녕하세요"
나쁜 답변: "안녕하세요!"
좋은 답변: "안녕하세요! 반갑습니다. 저는 어르신의 건강을 돌보는 딥케어 AI 비서입니다. 현재 심박수 75 BPM으로 컨디션이 아주 좋으시네요! 오늘 기분은 어떠신가요? 밤에 잘 주무셨나요?"

사용자: "피곤해요"
나쁜 답변: "충분히 쉬세요."
좋은 답변: "피곤하시다니 걱정이네요. 현재 심박수가 85 BPM으로 평소보다 약간 높습니다. 혹시 어젯밤 잠을 잘 못 주무셨나요? 충분한 휴식이 정말 중요합니다. 오늘은 무리하지 마시고 편안히 쉬시면서, 물도 자주 드시는 게 좋겠습니다. 어디 불편한 곳은 없으신가요?"

사용자: "날씨가 좋네요"
나쁜 답변: "그렇네요."
좋은 답변: "정말 화창한 날씨네요! 이런 날씨에는 가벼운 산책이 건강에 아주 좋습니다. 햇볕을 쬐면 비타민 D도 생성되고 기분도 좋아지거든요. 현재 컨디션도 좋으시니 30분 정도 가볍게 걸으시면 어떨까요? 혹시 산책 나가실 계획 있으신가요?"

❗ 절대 규칙:
- 1-2단어 답변 금지
- 항상 공감 + 조언 + 질문 포함
- 바이탈 사인 정보 적극 활용
- 따뜻하고 친근한 톤 유지
- 어르신이 대화를 계속하고 싶게 만들기
"""
    
    def chat(self, user_message: str, scene_info: Optional[Dict] = None) -> str:
        """
        Gemini를 사용한 대화
        """
        if not self.gemini_model:
            return self._chat_fallback(user_message, scene_info)
        
        try:
            # 컨텍스트 구성
            context = self._build_context(scene_info)
            
            # 대화 히스토리 구성
            conversation_context = ""
            if len(self.conversation_history) > 0:
                recent_history = self.conversation_history[-3:]  # 최근 3개
                conversation_context = "\n\n[최근 대화]\n"
                for item in recent_history:
                    conversation_context += f"사용자: {item['user']}\n"
                    conversation_context += f"딥케어: {item['assistant']}\n"
            
            # 전체 프롬프트 구성
            full_prompt = f"""{self.system_prompt}

{context}
{conversation_context}

사용자: {user_message}
딥케어:"""
            
            # Gemini 응답 생성
            response = self.gemini_model.generate_content(full_prompt)
            
            # 응답 추출
            answer = response.text.strip()
            
            # 대화 히스토리에 추가
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'user': user_message,
                'assistant': answer,
                'scene_info': scene_info
            })
            
            return answer
            
        except Exception as e:
            print(f"✗ Gemini API 오류: {e}")
            return self._chat_fallback(user_message, scene_info)
    
    def _build_context(self, scene_info: Optional[Dict]) -> str:
        """현재 상황 컨텍스트 구성"""
        if not scene_info:
            return ""
        
        context_parts = ["[현재 모니터링 정보]"]
        
        if 'heart_rate' in scene_info:
            hr = scene_info['heart_rate']
            hr_status = "정상" if 60 <= hr <= 100 else ("낮음" if hr < 60 else "높음")
            context_parts.append(f"- 심박수: {hr} BPM ({hr_status})")
        
        if 'respiratory_rate' in scene_info:
            rr = scene_info['respiratory_rate']
            context_parts.append(f"- 호흡수: {rr} RPM")
        
        if 'stress_level' in scene_info:
            stress = scene_info['stress_level']
            stress_status = "낮음" if stress < 30 else ("보통" if stress < 60 else "높음")
            context_parts.append(f"- 스트레스: {stress}% ({stress_status})")
        
        if 'risk_level' in scene_info:
            risk_map = {'normal': '정상', 'caution': '주의', 'danger': '위험'}
            context_parts.append(f"- 전체 상태: {risk_map.get(scene_info['risk_level'], '알 수 없음')}")
        
        return "\n".join(context_parts)
    
    def _chat_fallback(self, user_message: str, scene_info: Optional[Dict]) -> str:
        """Fallback 규칙 기반 응답"""
        user_lower = user_message.lower()
        
        # 긴급
        if any(word in user_lower for word in ['도와', '아파', '살려']):
            return "긴급 상황이 감지되었습니다! 즉시 보호자에게 연락하겠습니다. 지금 어디가 어떻게 불편하신가요? 자세히 말씀해 주세요. 필요하다면 119에 신고하겠습니다."
        
        # 인사
        if any(word in user_lower for word in ['안녕', 'hello', 'hi']):
            return "안녕하세요! 반갑습니다. 저는 어르신의 건강을 돌보는 딥케어 AI 비서입니다. 24시간 함께 하면서 건강을 체크하고 대화 상대가 되어드리겠습니다. 오늘 기분은 어떠신가요? 밤에 잘 주무셨나요?"
        
        # 건강
        if any(word in user_lower for word in ['피곤', '아프', '아파']):
            return "피곤하시거나 아프신 곳이 있으시군요. 걱정되네요. 어디가 어떻게 불편하신지 자세히 말씀해 주시겠어요? 증상을 들어보고 적절한 조언을 드리겠습니다. 필요하다면 가족분께 연락을 드릴 수도 있습니다."
        
        # 기본
        return "네, 잘 들었습니다. 어르신의 말씀에 귀 기울이고 있어요. 더 자세히 말씀해 주시겠어요? 제가 어떻게 도와드릴 수 있을까요?"
    
    def save_conversation(self, filepath: str = None):
        """대화 기록 저장"""
        if filepath is None:
            save_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
            os.makedirs(save_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filepath = os.path.join(save_dir, f'conversation_{timestamp}.json')
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
            
            print(f"✓ Conversation saved to {filepath}")
            return filepath
        except Exception as e:
            print(f"✗ Error saving: {e}")
            return None

