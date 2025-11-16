"""
Speech-to-Text Module using OpenAI Whisper
Converts speech from microphone to text for conversation
"""

import os
import numpy as np
import sounddevice as sd
import soundfile as sf
from typing import Optional
import tempfile
import time


class SpeechRecognizer:
    """Whisper를 사용한 음성 인식 클래스"""
    
    def __init__(self, model_name: str = "base", language: str = "ko"):
        """
        초기화
        Args:
            model_name: Whisper 모델 크기 (tiny, base, small, medium, large)
            language: 인식 언어 (ko: 한국어, en: 영어)
        """
        self.model_name = model_name
        self.language = language
        self.model = None
        self.sample_rate = 16000  # Whisper 권장 샘플레이트
        self.is_recording = False
        
        print(f"Initializing Whisper model: {model_name}")
        self._load_model()
    
    def _load_model(self):
        """Whisper 모델 로드"""
        try:
            import whisper
            self.model = whisper.load_model(self.model_name)
            print(f"✓ Whisper model '{self.model_name}' loaded successfully")
        except Exception as e:
            print(f"✗ Error loading Whisper model: {e}")
            print("  Whisper를 설치하려면: pip install openai-whisper")
            self.model = None
    
    def record_audio(self, duration: float = 5.0) -> Optional[np.ndarray]:
        """
        마이크로부터 오디오 녹음
        Args:
            duration: 녹음 시간 (초)
        Returns:
            Optional[np.ndarray]: 녹음된 오디오 데이터 또는 None
        """
        try:
            print(f"🎤 Recording for {duration} seconds...")
            self.is_recording = True
            
            # 오디오 녹음
            audio = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()  # 녹음 완료 대기
            
            self.is_recording = False
            print("✓ Recording completed")
            
            return audio.flatten()
            
        except Exception as e:
            print(f"✗ Error recording audio: {e}")
            self.is_recording = False
            return None
    
    def transcribe(self, audio: np.ndarray) -> Optional[str]:
        """
        오디오를 텍스트로 변환
        Args:
            audio: 오디오 데이터 (numpy array)
        Returns:
            Optional[str]: 변환된 텍스트 또는 None
        """
        if self.model is None:
            print("✗ Whisper model not loaded")
            return None
        
        if audio is None or len(audio) == 0:
            print("✗ No audio data to transcribe")
            return None
        
        try:
            # 임시 파일에 오디오 저장
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_filename = tmp_file.name
                sf.write(tmp_filename, audio, self.sample_rate)
            
            print("🔄 Transcribing audio...")
            
            # Whisper로 변환
            result = self.model.transcribe(
                tmp_filename,
                language=self.language,
                fp16=False  # Jetson에서는 FP16 사용 가능
            )
            
            # 임시 파일 삭제
            os.unlink(tmp_filename)
            
            text = result['text'].strip()
            print(f"✓ Transcription: {text}")
            
            return text
            
        except Exception as e:
            print(f"✗ Error transcribing audio: {e}")
            return None
    
    def listen_and_transcribe(self, duration: float = 5.0) -> Optional[str]:
        """
        음성 녹음 및 텍스트 변환을 한 번에 수행
        Args:
            duration: 녹음 시간 (초)
        Returns:
            Optional[str]: 변환된 텍스트 또는 None
        """
        audio = self.record_audio(duration)
        if audio is None:
            return None
        
        return self.transcribe(audio)
    
    def listen_with_vad(self, max_duration: float = 10.0, 
                        silence_threshold: float = 0.01,
                        silence_duration: float = 2.0) -> Optional[str]:
        """
        음성 활동 감지(VAD)를 사용한 스마트 녹음
        Args:
            max_duration: 최대 녹음 시간 (초)
            silence_threshold: 무음 감지 임계값
            silence_duration: 무음으로 간주할 시간 (초)
        Returns:
            Optional[str]: 변환된 텍스트 또는 None
        """
        print("🎤 Listening... (speak now, will auto-stop after silence)")
        
        try:
            chunks = []
            silence_start = None
            start_time = time.time()
            
            def audio_callback(indata, frames, time_info, status):
                nonlocal silence_start
                
                if status:
                    print(f"Audio callback status: {status}")
                
                # 오디오 레벨 계산
                volume = np.abs(indata).mean()
                
                # 청크 저장
                chunks.append(indata.copy())
                
                # 무음 감지
                if volume < silence_threshold:
                    if silence_start is None:
                        silence_start = time.time()
                else:
                    silence_start = None
            
            # 스트림 시작
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32',
                callback=audio_callback
            ):
                while True:
                    sd.sleep(100)  # 100ms 대기
                    
                    # 최대 시간 초과
                    if time.time() - start_time > max_duration:
                        print("⏰ Max duration reached")
                        break
                    
                    # 무음이 지속되면 종료
                    if silence_start and (time.time() - silence_start) > silence_duration:
                        print("🔇 Silence detected, stopping")
                        break
            
            if not chunks:
                print("✗ No audio captured")
                return None
            
            # 모든 청크 결합
            audio = np.concatenate(chunks, axis=0).flatten()
            print("✓ Recording completed")
            
            return self.transcribe(audio)
            
        except Exception as e:
            print(f"✗ Error in VAD recording: {e}")
            return None


def test_stt():
    """음성 인식 테스트"""
    print("=== Speech Recognition Test ===")
    
    recognizer = SpeechRecognizer(model_name="base", language="ko")
    
    if recognizer.model is None:
        print("Whisper 모델을 로드할 수 없습니다.")
        print("Fallback: 간단한 오디오 녹음만 테스트합니다.")
        
        # 간단한 녹음 테스트
        audio = recognizer.record_audio(duration=3.0)
        if audio is not None:
            print(f"✓ Audio recorded: {len(audio)} samples")
        return
    
    print("\n1. 5초간 음성을 녹음합니다...")
    text = recognizer.listen_and_transcribe(duration=5.0)
    
    if text:
        print(f"\n인식된 텍스트: {text}")
    else:
        print("\n음성 인식 실패")
    
    print("\n2. VAD 모드로 녹음합니다 (말을 시작하세요)...")
    text = recognizer.listen_with_vad(max_duration=10.0)
    
    if text:
        print(f"\n인식된 텍스트: {text}")
    else:
        print("\n음성 인식 실패")


if __name__ == "__main__":
    test_stt()

