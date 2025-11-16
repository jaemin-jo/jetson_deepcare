#!/usr/bin/env python3
"""
DeepCare AI - Real-time Elderly Care AI Assistant
Main Application Entry Point

Author: DeepCare AI Team
Date: 2025-11-16
"""

import os
import sys
import argparse
import time
from datetime import datetime
from typing import Optional

# 환경 변수 로드
from dotenv import load_dotenv
load_dotenv()

# 프로젝트 모듈 임포트
from vision.deepstream_face import FaceDetector
from vision.llava_infer import SceneAnalyzer
from speech.stt_whisper import SpeechRecognizer
from speech.tts_speak import TextToSpeech, ConversationManager
from brain.llm_brain import ConversationBrain


class DeepCareApp:
    """딥케어 AI 메인 애플리케이션"""
    
    def __init__(self, 
                 use_gui: bool = True,
                 use_whisper: bool = False,
                 use_openai: bool = False,
                 camera_id: int = 0):
        """
        초기화
        Args:
            use_gui: GUI 사용 여부
            use_whisper: Whisper STT 사용 여부 (False면 키보드 입력)
            use_openai: OpenAI API 사용 여부 (False면 규칙 기반)
            camera_id: 카메라 장치 ID
        """
        print("=" * 60)
        print("🏥 DeepCare AI - 노인 돌봄 AI 비서")
        print("=" * 60)
        
        self.use_gui = use_gui
        self.use_whisper = use_whisper
        self.use_openai = use_openai
        self.camera_id = camera_id
        
        # 모듈 초기화
        self._init_modules()
        
        # 실행 상태
        self.is_running = False
        self.frame_count = 0
        self.fps = 0
        self.last_analysis_time = 0
        self.analysis_interval = 3.0  # 3초마다 장면 분석
        
    def _init_modules(self):
        """모든 모듈 초기화"""
        print("\n📦 모듈 초기화 중...")
        
        # 1. Vision 모듈
        print("  1/5 Vision 모듈 초기화...")
        self.face_detector = FaceDetector(camera_id=self.camera_id)
        self.scene_analyzer = SceneAnalyzer(use_llava=False)  # LLaVA는 추후 통합
        
        # 2. Speech 모듈
        print("  2/5 Speech 모듈 초기화...")
        if self.use_whisper:
            try:
                self.speech_recognizer = SpeechRecognizer(model_name="base", language="ko")
            except Exception as e:
                print(f"    ⚠️  Whisper 초기화 실패: {e}")
                print("    키보드 입력 모드로 대체합니다.")
                self.use_whisper = False
                self.speech_recognizer = None
        else:
            self.speech_recognizer = None
        
        self.tts = ConversationManager()
        
        # 3. Brain 모듈
        print("  3/5 Brain 모듈 초기화...")
        self.brain = ConversationBrain(use_openai=self.use_openai)
        
        # 4. GUI 모듈 (선택적)
        print("  4/5 GUI 모듈 초기화...")
        self.gui_window = None
        self.gui_app = None
        
        if self.use_gui:
            try:
                from gui.qt_ui import create_gui_app
                from PyQt5.QtCore import QTimer
                
                self.gui_app, self.gui_window = create_gui_app()
                
                # GUI 버튼 연결
                self.gui_window.start_button.clicked.disconnect()
                self.gui_window.start_button.clicked.connect(self.toggle_running)
                
                self.gui_window.voice_button.clicked.disconnect()
                self.gui_window.voice_button.clicked.connect(self.handle_voice_input)
                
                print("    ✓ GUI 초기화 완료")
            except ImportError:
                print("    ⚠️  PyQt5를 사용할 수 없습니다. 콘솔 모드로 실행합니다.")
                self.use_gui = False
        
        # 5. 카메라 초기화
        print("  5/5 카메라 초기화...")
        if not self.face_detector.initialize_camera():
            print("    ✗ 카메라 초기화 실패!")
            sys.exit(1)
        
        print("\n✓ 모든 모듈 초기화 완료!\n")
    
    def toggle_running(self):
        """실행 상태 토글"""
        self.is_running = not self.is_running
        
        if self.is_running:
            print("▶️  시스템 시작")
            self.tts.greet()
        else:
            print("⏸️  시스템 정지")
    
    def handle_voice_input(self):
        """음성 입력 처리"""
        if self.use_whisper and self.speech_recognizer:
            # Whisper STT 사용
            if self.gui_window:
                self.gui_window.add_log("🎤 음성 입력 대기 중 (5초)...")
            
            text = self.speech_recognizer.listen_and_transcribe(duration=5.0)
            
            if text:
                self.process_user_input(text)
            else:
                if self.gui_window:
                    self.gui_window.add_log("음성 인식 실패")
        else:
            # 키보드 입력
            if self.gui_window:
                self.gui_window.add_log("콘솔에서 텍스트를 입력하세요...")
            
            print("\n💬 사용자 입력 (콘솔): ", end="")
            user_input = input().strip()
            
            if user_input:
                self.process_user_input(user_input)
    
    def process_user_input(self, user_text: str):
        """사용자 입력 처리"""
        print(f"👤 사용자: {user_text}")
        
        if self.gui_window:
            self.gui_window.add_conversation("user", user_text)
        
        # 종료 명령 확인
        if user_text.lower() in ['종료', 'exit', 'quit', '끝']:
            print("👋 프로그램을 종료합니다.")
            if self.gui_window:
                self.gui_window.add_log("프로그램을 종료합니다.")
            self.shutdown()
            return
        
        # AI 응답 생성
        scene_info = self._get_current_scene_info()
        response = self.brain.chat(user_text, scene_info)
        
        print(f"🤖 딥케어: {response}")
        
        if self.gui_window:
            self.gui_window.add_conversation("assistant", response)
        
        # 음성으로 응답
        self.tts.respond(response, blocking=False)
    
    def _get_current_scene_info(self) -> Optional[dict]:
        """현재 장면 정보 가져오기"""
        # 최근 프레임과 분석 결과 반환
        # TODO: 실제 구현
        return {
            'person_count': 1,
            'risk_level': 'normal',
            'description': '정상 상태'
        }
    
    def run_console_mode(self):
        """콘솔 모드 실행"""
        print("\n🖥️  콘솔 모드로 실행합니다.")
        print("명령어: 'start' (시작), 'stop' (정지), 'talk' (대화), 'exit' (종료)\n")
        
        try:
            import cv2
            
            while True:
                # 명령 입력
                command = input("\n> ").strip().lower()
                
                if command == 'exit':
                    break
                elif command == 'start':
                    self.is_running = True
                    print("▶️  시스템 시작")
                    self.tts.greet()
                elif command == 'stop':
                    self.is_running = False
                    print("⏸️  시스템 정지")
                elif command == 'talk':
                    self.handle_voice_input()
                elif command == 'test':
                    self._test_camera()
                else:
                    print("알 수 없는 명령어입니다.")
                
                # 시스템이 실행 중이면 프레임 처리
                if self.is_running:
                    for _ in range(10):  # 10프레임 처리
                        self._process_frame()
                        time.sleep(0.033)  # ~30 FPS
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Ctrl+C 감지")
        
        finally:
            self.shutdown()
    
    def run_gui_mode(self):
        """GUI 모드 실행"""
        print("\n🖼️  GUI 모드로 실행합니다.")
        
        from PyQt5.QtCore import QTimer
        
        # 프레임 처리 타이머
        self.frame_timer = QTimer()
        self.frame_timer.timeout.connect(self._process_frame)
        self.frame_timer.start(33)  # ~30 FPS
        
        # GUI 실행
        sys.exit(self.gui_app.exec_())
    
    def _process_frame(self):
        """단일 프레임 처리"""
        if not self.is_running:
            return
        
        # 프레임 캡처
        frame = self.face_detector.capture_frame()
        if frame is None:
            return
        
        self.frame_count += 1
        
        # 얼굴 감지
        faces = self.face_detector.detect_faces(frame)
        
        # 감지 결과 그리기
        result_frame = self.face_detector.draw_detections(frame, faces)
        
        # GUI 업데이트
        if self.gui_window:
            self.gui_window.update_frame(result_frame)
            self.gui_window.update_status(len(faces), 'normal')
        
        # 주기적으로 장면 분석
        current_time = time.time()
        if current_time - self.last_analysis_time > self.analysis_interval:
            self._analyze_scene(frame, faces)
            self.last_analysis_time = current_time
    
    def _analyze_scene(self, frame, faces):
        """장면 분석"""
        analysis = self.scene_analyzer.analyze_scene(frame, faces)
        
        if self.gui_window:
            self.gui_window.update_scene_description(analysis['description'])
            self.gui_window.update_status(
                analysis['person_count'],
                analysis['risk_level']
            )
        
        # 위험 상황 감지 시 알림
        if analysis['risk_level'] == 'danger':
            alert_msg = "긴급 상황이 감지되었습니다!"
            print(f"⚠️  {alert_msg}")
            
            if self.gui_window:
                self.gui_window.add_log(alert_msg)
            
            self.tts.alert(alert_msg)
    
    def _test_camera(self):
        """카메라 테스트"""
        print("\n📹 카메라 테스트 (10초간)...")
        
        import cv2
        
        for i in range(300):  # 10초 * 30 fps
            frame = self.face_detector.capture_frame()
            if frame is None:
                break
            
            faces = self.face_detector.detect_faces(frame)
            result = self.face_detector.draw_detections(frame, faces)
            
            cv2.imshow('Camera Test', result)
            
            if cv2.waitKey(33) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
        print("✓ 카메라 테스트 완료")
    
    def shutdown(self):
        """애플리케이션 종료"""
        print("\n🛑 시스템 종료 중...")
        
        # 작별 인사
        self.tts.farewell()
        
        # 대화 기록 저장
        save_path = self.brain.save_conversation()
        print(f"💾 대화 기록 저장: {save_path}")
        
        # 카메라 해제
        self.face_detector.release()
        
        print("✓ 시스템 종료 완료")
        
        # GUI 종료
        if self.gui_app:
            self.gui_app.quit()
        
        sys.exit(0)


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='DeepCare AI - 실시간 노인 돌봄 AI 비서'
    )
    
    parser.add_argument(
        '--no-gui',
        action='store_true',
        help='GUI 없이 콘솔 모드로 실행'
    )
    
    parser.add_argument(
        '--whisper',
        action='store_true',
        help='Whisper STT 사용 (기본: 키보드 입력)'
    )
    
    parser.add_argument(
        '--openai',
        action='store_true',
        help='OpenAI API 사용 (기본: 규칙 기반)'
    )
    
    parser.add_argument(
        '--camera',
        type=int,
        default=0,
        help='카메라 장치 ID (기본: 0)'
    )
    
    args = parser.parse_args()
    
    # 애플리케이션 생성
    app = DeepCareApp(
        use_gui=not args.no_gui,
        use_whisper=args.whisper,
        use_openai=args.openai,
        camera_id=args.camera
    )
    
    # 실행 모드에 따라 실행
    if app.use_gui:
        app.run_gui_mode()
    else:
        app.run_console_mode()


if __name__ == "__main__":
    main()

