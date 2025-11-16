"""
LLM Brain Module for Conversation and Analysis
Uses GPT API or local Llama models for intelligent conversation
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
import json


class ConversationBrain:
    """대화 및 상황 판단을 위한 AI 브레인"""
    
    def __init__(self, use_openai: bool = True, model: str = "gpt-3.5-turbo"):
        """
        초기화
        Args:
            use_openai: True면 OpenAI API 사용, False면 로컬 모델
            model: 사용할 모델 이름
        """
        self.use_openai = use_openai
        self.model = model
        self.conversation_history = []
        self.system_prompt = self._create_system_prompt()
        
        # OpenAI API 초기화
        if self.use_openai:
            self._initialize_openai()
        else:
            print("로컬 LLM 모드 (구현 예정)")
    
    def _initialize_openai(self):
        """OpenAI API 초기화"""
        try:
            import openai
            self.openai = openai
            
            # API 키 설정
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                print("⚠️  Warning: OPENAI_API_KEY not set in environment")
                print("   Please set it in .env file or environment variables")
                self.openai_client = None
            else:
                self.openai_client = openai.OpenAI(api_key=api_key)
                print("✓ OpenAI API initialized")
                
        except ImportError:
            print("✗ OpenAI package not installed")
            print("  Install with: pip install openai")
            self.openai_client = None
    
    def _create_system_prompt(self) -> str:
        """시스템 프롬프트 생성"""
        return """당신은 노인 돌봄을 위한 전문 의료 AI 비서 '딥케어'입니다.

핵심 역할:
1. 어르신들과 친근하고 따뜻한 대화를 나눕니다
2. 실시간 바이탈 사인(심박수, 호흡수, 스트레스)을 모니터링합니다
3. 건강 상담 및 조언을 제공합니다
4. 일상 대화로 외로움을 해소해드립니다
5. 치매나 파킨슨병 초기 증상을 조기 발견합니다
6. 긴급 상황 시 즉각 대응합니다

대화 스타일:
- 따뜻하고 친근한 존댓말 사용
- 2-3문장으로 충분히 자세하게 답변 (너무 짧지 않게)
- 공감과 관심을 표현
- 질문을 통해 대화를 이어가기
- 적절한 건강 조언과 격려
- 구체적이고 실용적인 답변

건강 모니터링:
- 현재 심박수, 호흡수, 스트레스 수치 참고
- 바이탈 사인 이상 시 즉시 언급
- 음성 패턴 분석 (떨림, 불안정성)
- 대화 일관성과 기억력 확인
- 긴급 키워드 민감하게 반응

답변 가이드라인:
- 각 답변은 최소 2-3문장 이상
- 어르신의 말씀에 공감 먼저 표현
- 관련된 건강 정보나 조언 추가
- 후속 질문으로 대화 유도
- 긍정적이고 희망적인 톤 유지

예시:
사용자: "오늘 날씨가 좋네요"
좋은 답변: "정말 좋은 날씨네요! 이런 날씨에는 가벼운 산책이 건강에 아주 좋습니다. 현재 심박수도 안정적이시니 밖에 나가 햇볕을 쬐시는 건 어떨까요? 산책 계획이 있으신가요?"

나쁜 답변: "네, 좋네요." (너무 짧음)
"""
    
    def chat(self, user_message: str, scene_info: Optional[Dict] = None) -> str:
        """
        사용자 메시지에 응답
        Args:
            user_message: 사용자 메시지
            scene_info: 현재 장면 정보 (vision 모듈에서 전달)
        Returns:
            str: AI 응답
        """
        # 컨텍스트에 장면 정보 추가
        context = self._build_context(scene_info)
        
        if self.use_openai and self.openai_client:
            response = self._chat_with_openai(user_message, context)
        else:
            response = self._chat_fallback(user_message, context)
        
        # 대화 히스토리에 추가
        self.conversation_history.append({
            'timestamp': datetime.now().isoformat(),
            'user': user_message,
            'assistant': response,
            'scene_info': scene_info
        })
        
        return response
    
    def _build_context(self, scene_info: Optional[Dict]) -> str:
        """현재 상황 컨텍스트 구성"""
        if not scene_info:
            return ""
        
        context_parts = ["[현재 상황]"]
        
        if 'person_count' in scene_info:
            context_parts.append(f"- 감지된 사람 수: {scene_info['person_count']}명")
        
        if 'risk_level' in scene_info:
            risk_map = {
                'normal': '정상',
                'caution': '주의',
                'danger': '위험'
            }
            risk = risk_map.get(scene_info['risk_level'], scene_info['risk_level'])
            context_parts.append(f"- 위험도: {risk}")
        
        if 'description' in scene_info:
            context_parts.append(f"- 장면 설명: {scene_info['description']}")
        
        return "\n".join(context_parts)
    
    def _chat_with_openai(self, user_message: str, context: str) -> str:
        """OpenAI API를 사용한 대화"""
        try:
            messages = [
                {"role": "system", "content": self.system_prompt}
            ]
            
            # 최근 대화 히스토리 추가 (최대 5개)
            for item in self.conversation_history[-5:]:
                messages.append({"role": "user", "content": item['user']})
                messages.append({"role": "assistant", "content": item['assistant']})
            
            # 현재 컨텍스트와 메시지 추가
            if context:
                full_message = f"{context}\n\n사용자: {user_message}"
            else:
                full_message = user_message
            
            messages.append({"role": "user", "content": full_message})
            
            # API 호출
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.8,  # 더 다양한 응답
                max_tokens=300,  # 더 긴 응답 가능
                top_p=0.9,
                frequency_penalty=0.3,  # 반복 줄이기
                presence_penalty=0.3  # 다양성 증가
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"✗ Error calling OpenAI API: {e}")
            return self._chat_fallback(user_message, context)
    
    def _chat_fallback(self, user_message: str, context: str) -> str:
        """간단한 규칙 기반 응답 (fallback)"""
        user_lower = user_message.lower()
        
        # 긴급 단어 감지
        emergency_keywords = ['도와주세요', '도와줘', '아파요', '아파', '살려주세요', 
                            'help', 'pain', 'hurt']
        for keyword in emergency_keywords:
            if keyword in user_lower:
                return "긴급 상황이 감지되었습니다! 즉시 보호자에게 연락하겠습니다. 괜찮으세요?"
        
        # 인사
        if any(word in user_lower for word in ['안녕', 'hello', 'hi', '여보세요']):
            return "안녕하세요! 오늘 기분은 어떠세요?"
        
        # 날씨
        if '날씨' in user_lower:
            return "날씨 정보를 확인해드리겠습니다. 오늘 외출 계획이 있으신가요?"
        
        # 식사
        if any(word in user_lower for word in ['밥', '식사', '먹다', '음식']):
            return "식사는 잘 하셨나요? 규칙적인 식사가 건강에 중요합니다."
        
        # 건강
        if any(word in user_lower for word in ['건강', '아프', '약', '병원']):
            return "건강이 걱정되시나요? 어디가 불편하신지 자세히 말씀해 주세요."
        
        # 기본 응답
        return "네, 말씀해 주세요. 제가 도와드리겠습니다."
    
    def analyze_health_pattern(self) -> Dict:
        """
        대화 패턴 분석을 통한 건강 상태 평가
        Returns:
            Dict: 분석 결과
                {
                    'coherence_score': float,  # 대화 일관성 (0-1)
                    'memory_score': float,  # 기억력 (0-1)
                    'response_time': float,  # 평균 응답 시간
                    'risk_indicators': List[str]  # 위험 지표
                }
        """
        if len(self.conversation_history) < 3:
            return {
                'coherence_score': 1.0,
                'memory_score': 1.0,
                'response_time': 0.0,
                'risk_indicators': []
            }
        
        # 간단한 패턴 분석
        risk_indicators = []
        
        # 반복적인 질문 확인 (단기 기억 상실 징후)
        recent_messages = [item['user'] for item in self.conversation_history[-10:]]
        unique_messages = set(recent_messages)
        if len(recent_messages) > 5 and len(unique_messages) < len(recent_messages) * 0.5:
            risk_indicators.append("반복적인 질문 패턴 감지")
        
        # 긴급 단어 빈도
        emergency_count = sum(
            1 for item in self.conversation_history
            if any(word in item['user'].lower() for word in ['아파', '도와'])
        )
        if emergency_count > 2:
            risk_indicators.append("긴급 단어 빈번한 사용")
        
        return {
            'coherence_score': 0.8,  # TODO: 실제 분석 구현
            'memory_score': 0.85,
            'response_time': 2.5,
            'risk_indicators': risk_indicators
        }
    
    def get_conversation_summary(self) -> str:
        """대화 요약 생성"""
        if not self.conversation_history:
            return "대화 기록이 없습니다."
        
        total = len(self.conversation_history)
        recent = self.conversation_history[-3:]
        
        summary = f"총 {total}개의 대화가 있습니다.\n\n최근 대화:\n"
        
        for i, item in enumerate(recent, 1):
            time = item['timestamp'].split('T')[1][:5]  # HH:MM만 추출
            summary += f"{i}. [{time}] 사용자: {item['user'][:30]}...\n"
            summary += f"   딥케어: {item['assistant'][:30]}...\n\n"
        
        return summary
    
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
            print(f"✗ Error saving conversation: {e}")
            return None
    
    def load_conversation(self, filepath: str):
        """대화 기록 로드"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
            
            print(f"✓ Conversation loaded from {filepath}")
            return True
            
        except Exception as e:
            print(f"✗ Error loading conversation: {e}")
            return False


def test_brain():
    """브레인 모듈 테스트"""
    print("=== Conversation Brain Test ===\n")
    
    brain = ConversationBrain(use_openai=False)  # Fallback 모드로 테스트
    
    # 테스트 시나리오
    test_scenarios = [
        ("안녕하세요", None),
        ("오늘 날씨가 어때요?", None),
        ("아침 식사를 했어요", {'person_count': 1, 'risk_level': 'normal'}),
        ("머리가 좀 아파요", {'person_count': 1, 'risk_level': 'caution'}),
    ]
    
    for user_msg, scene_info in test_scenarios:
        print(f"사용자: {user_msg}")
        response = brain.chat(user_msg, scene_info)
        print(f"딥케어: {response}\n")
    
    # 건강 패턴 분석
    print("\n=== Health Pattern Analysis ===")
    analysis = brain.analyze_health_pattern()
    print(f"일관성 점수: {analysis['coherence_score']}")
    print(f"기억력 점수: {analysis['memory_score']}")
    print(f"위험 지표: {analysis['risk_indicators']}")
    
    # 대화 요약
    print("\n=== Conversation Summary ===")
    print(brain.get_conversation_summary())
    
    # 대화 저장
    brain.save_conversation()


if __name__ == "__main__":
    test_brain()

