"""
Text-to-Speech Module using pyttsx3
Converts text to speech for conversation output
"""

import pyttsx3
from typing import Optional
import threading
import queue


class TextToSpeech:
    """pyttsx3를 사용한 음성 합성 클래스"""
    
    def __init__(self, rate: int = 150, volume: float = 0.9, voice_gender: str = "female"):
        """
        초기화
        Args:
            rate: 말하기 속도 (단어/분)
            volume: 볼륨 (0.0 ~ 1.0)
            voice_gender: 음성 성별 ('male' 또는 'female')
        """
        self.rate = rate
        self.volume = volume
        self.voice_gender = voice_gender
        self.engine = None
        self.is_speaking = False
        
        # 음성 큐 (비동기 처리용)
        self.speech_queue = queue.Queue()
        self.speech_thread = None
        
        self._initialize_engine()
    
    def _initialize_engine(self):
        """TTS 엔진 초기화"""
        try:
            self.engine = pyttsx3.init()
            
            # 속도 설정
            self.engine.setProperty('rate', self.rate)
            
            # 볼륨 설정
            self.engine.setProperty('volume', self.volume)
            
            # 음성 선택
            self._set_voice()
            
            print("✓ TTS engine initialized successfully")
            
        except Exception as e:
            print(f"✗ Error initializing TTS engine: {e}")
            self.engine = None
    
    def _set_voice(self):
        """음성 설정"""
        if self.engine is None:
            return
        
        voices = self.engine.getProperty('voices')
        
        # 사용 가능한 음성 출력
        print(f"Available voices: {len(voices)}")
        
        # 선호하는 음성 찾기
        selected_voice = None
        
        for voice in voices:
            # 한국어 음성 우선 선택
            if 'korean' in voice.name.lower() or 'ko' in voice.id.lower():
                selected_voice = voice.id
                print(f"✓ Selected Korean voice: {voice.name}")
                break
            
            # 성별에 따라 선택
            if self.voice_gender == 'female' and 'female' in voice.name.lower():
                selected_voice = voice.id
            elif self.voice_gender == 'male' and 'male' in voice.name.lower():
                selected_voice = voice.id
        
        # 음성 설정
        if selected_voice:
            self.engine.setProperty('voice', selected_voice)
        else:
            # 기본 음성 사용
            if len(voices) > 0:
                self.engine.setProperty('voice', voices[0].id)
                print(f"Using default voice: {voices[0].name}")
    
    def speak(self, text: str, blocking: bool = True):
        """
        텍스트를 음성으로 출력
        Args:
            text: 말할 텍스트
            blocking: True면 말하기가 끝날 때까지 대기
        """
        if self.engine is None:
            print("✗ TTS engine not initialized")
            return
        
        if not text or text.strip() == "":
            print("✗ Empty text, nothing to speak")
            return
        
        try:
            print(f"🔊 Speaking: {text}")
            self.is_speaking = True
            
            if blocking:
                self.engine.say(text)
                self.engine.runAndWait()
                self.is_speaking = False
            else:
                # 비동기로 실행
                self.speech_queue.put(text)
                if self.speech_thread is None or not self.speech_thread.is_alive():
                    self.speech_thread = threading.Thread(target=self._speech_worker)
                    self.speech_thread.daemon = True
                    self.speech_thread.start()
            
            print("✓ Speech completed")
            
        except Exception as e:
            print(f"✗ Error during speech: {e}")
            self.is_speaking = False
    
    def _speech_worker(self):
        """백그라운드 음성 출력 워커"""
        while not self.speech_queue.empty():
            try:
                text = self.speech_queue.get(timeout=1)
                self.engine.say(text)
                self.engine.runAndWait()
                self.speech_queue.task_done()
            except queue.Empty:
                break
            except Exception as e:
                print(f"✗ Error in speech worker: {e}")
        
        self.is_speaking = False
    
    def stop(self):
        """음성 출력 중지"""
        if self.engine:
            try:
                self.engine.stop()
                self.is_speaking = False
                print("✓ Speech stopped")
            except Exception as e:
                print(f"✗ Error stopping speech: {e}")
    
    def set_rate(self, rate: int):
        """
        말하기 속도 변경
        Args:
            rate: 새로운 속도 (단어/분)
        """
        self.rate = rate
        if self.engine:
            self.engine.setProperty('rate', rate)
            print(f"✓ Speech rate set to {rate}")
    
    def set_volume(self, volume: float):
        """
        볼륨 변경
        Args:
            volume: 새로운 볼륨 (0.0 ~ 1.0)
        """
        self.volume = max(0.0, min(1.0, volume))
        if self.engine:
            self.engine.setProperty('volume', self.volume)
            print(f"✓ Volume set to {self.volume}")
    
    def save_to_file(self, text: str, filename: str):
        """
        음성을 파일로 저장
        Args:
            text: 저장할 텍스트
            filename: 출력 파일 경로 (.wav, .mp3 등)
        """
        if self.engine is None:
            print("✗ TTS engine not initialized")
            return
        
        try:
            self.engine.save_to_file(text, filename)
            self.engine.runAndWait()
            print(f"✓ Speech saved to {filename}")
        except Exception as e:
            print(f"✗ Error saving speech: {e}")


class ConversationManager:
    """대화 관리 클래스 (STT + TTS 통합)"""
    
    def __init__(self):
        self.tts = TextToSpeech()
    
    def greet(self):
        """인사말"""
        greeting = "안녕하세요. 저는 딥케어 AI 비서입니다. 무엇을 도와드릴까요?"
        self.tts.speak(greeting)
    
    def respond(self, text: str, blocking: bool = True):
        """응답하기"""
        self.tts.speak(text, blocking)
    
    def alert(self, message: str):
        """경고 메시지"""
        alert_text = f"경고! {message}"
        self.tts.speak(alert_text, blocking=True)
    
    def farewell(self):
        """작별 인사"""
        farewell = "안녕히 계세요. 좋은 하루 되세요."
        self.tts.speak(farewell)


def test_tts():
    """TTS 테스트"""
    print("=== Text-to-Speech Test ===\n")
    
    tts = TextToSpeech(rate=150, volume=0.9)
    
    if tts.engine is None:
        print("TTS 엔진을 초기화할 수 없습니다.")
        return
    
    # 테스트 문장들
    test_sentences = [
        "안녕하세요. 딥케어 AI 비서입니다.",
        "현재 1명의 사람이 감지되었습니다.",
        "어르신의 건강 상태를 확인하고 있습니다.",
        "도움이 필요하시면 말씀해 주세요."
    ]
    
    for i, sentence in enumerate(test_sentences, 1):
        print(f"\n{i}. Testing: {sentence}")
        tts.speak(sentence, blocking=True)
    
    # 대화 관리자 테스트
    print("\n=== Conversation Manager Test ===\n")
    manager = ConversationManager()
    manager.greet()
    manager.respond("테스트가 성공적으로 완료되었습니다.")


if __name__ == "__main__":
    test_tts()

