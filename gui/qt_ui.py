"""
PyQt5 GUI for DeepCare AI
Real-time display of video, detection results, and conversation
"""

import sys
import os
from datetime import datetime
from typing import Optional

try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QTextEdit, QGroupBox, QGridLayout, QSplitter
    )
    from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
    from PyQt5.QtGui import QImage, QPixmap, QFont
    PYQT5_AVAILABLE = True
except ImportError:
    PYQT5_AVAILABLE = False
    print("⚠️  PyQt5 not available. GUI will not be functional.")

import numpy as np
import cv2


class DeepCareGUI(QMainWindow):
    """딥케어 AI 메인 GUI 윈도우"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DeepCare AI - 노인 돌봄 AI 비서")
        self.setGeometry(100, 100, 1280, 720)
        
        # 상태 변수
        self.is_running = False
        self.current_frame = None
        self.face_count = 0
        self.risk_level = "normal"
        
        self._init_ui()
        
    def _init_ui(self):
        """UI 초기화"""
        # 메인 위젯
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # 메인 레이아웃
        main_layout = QVBoxLayout()
        main_widget.setLayout(main_layout)
        
        # 상단: 제목
        title_label = QLabel("🏥 DeepCare AI - 실시간 노인 돌봄 시스템")
        title_font = QFont("Arial", 20, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("background-color: #2c3e50; color: white; padding: 15px;")
        main_layout.addWidget(title_label)
        
        # 중앙: 비디오 및 정보
        splitter = QSplitter(Qt.Horizontal)
        
        # 왼쪽: 비디오 디스플레이
        video_group = QGroupBox("📹 실시간 비디오")
        video_layout = QVBoxLayout()
        
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("background-color: black; border: 2px solid #34495e;")
        video_layout.addWidget(self.video_label)
        
        video_group.setLayout(video_layout)
        splitter.addWidget(video_group)
        
        # 오른쪽: 정보 패널
        info_widget = QWidget()
        info_layout = QVBoxLayout()
        
        # 상태 정보
        status_group = QGroupBox("📊 현재 상태")
        status_layout = QGridLayout()
        
        self.person_count_label = QLabel("감지된 사람: 0명")
        self.person_count_label.setFont(QFont("Arial", 12))
        status_layout.addWidget(QLabel("👤"), 0, 0)
        status_layout.addWidget(self.person_count_label, 0, 1)
        
        self.risk_level_label = QLabel("위험도: 정상")
        self.risk_level_label.setFont(QFont("Arial", 12))
        self.risk_level_label.setStyleSheet("color: green;")
        status_layout.addWidget(QLabel("⚠️"), 1, 0)
        status_layout.addWidget(self.risk_level_label, 1, 1)
        
        self.time_label = QLabel(f"시간: {datetime.now().strftime('%H:%M:%S')}")
        self.time_label.setFont(QFont("Arial", 12))
        status_layout.addWidget(QLabel("🕐"), 2, 0)
        status_layout.addWidget(self.time_label, 2, 1)
        
        status_group.setLayout(status_layout)
        info_layout.addWidget(status_group)
        
        # 장면 설명
        scene_group = QGroupBox("🔍 장면 분석")
        scene_layout = QVBoxLayout()
        
        self.scene_text = QTextEdit()
        self.scene_text.setReadOnly(True)
        self.scene_text.setMaximumHeight(120)
        self.scene_text.setPlaceholderText("장면 분석 결과가 여기에 표시됩니다...")
        scene_layout.addWidget(self.scene_text)
        
        scene_group.setLayout(scene_layout)
        info_layout.addWidget(scene_group)
        
        # 대화 기록
        conversation_group = QGroupBox("💬 대화 기록")
        conversation_layout = QVBoxLayout()
        
        self.conversation_text = QTextEdit()
        self.conversation_text.setReadOnly(True)
        self.conversation_text.setPlaceholderText("대화 내용이 여기에 표시됩니다...")
        conversation_layout.addWidget(self.conversation_text)
        
        conversation_group.setLayout(conversation_layout)
        info_layout.addWidget(conversation_group)
        
        info_widget.setLayout(info_layout)
        splitter.addWidget(info_widget)
        
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        # 하단: 컨트롤 버튼
        control_layout = QHBoxLayout()
        
        self.start_button = QPushButton("▶️ 시작")
        self.start_button.setMinimumHeight(50)
        self.start_button.setStyleSheet("background-color: #27ae60; color: white; font-size: 16px;")
        self.start_button.clicked.connect(self.toggle_start_stop)
        control_layout.addWidget(self.start_button)
        
        self.snapshot_button = QPushButton("📸 스냅샷")
        self.snapshot_button.setMinimumHeight(50)
        self.snapshot_button.clicked.connect(self.take_snapshot)
        control_layout.addWidget(self.snapshot_button)
        
        self.voice_button = QPushButton("🎤 음성 입력")
        self.voice_button.setMinimumHeight(50)
        self.voice_button.clicked.connect(self.voice_input)
        control_layout.addWidget(self.voice_button)
        
        self.clear_button = QPushButton("🗑️ 대화 지우기")
        self.clear_button.setMinimumHeight(50)
        self.clear_button.clicked.connect(self.clear_conversation)
        control_layout.addWidget(self.clear_button)
        
        main_layout.addLayout(control_layout)
        
        # 타이머 (UI 업데이트용)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)  # 1초마다 업데이트
    
    def toggle_start_stop(self):
        """시작/정지 토글"""
        self.is_running = not self.is_running
        
        if self.is_running:
            self.start_button.setText("⏸️ 정지")
            self.start_button.setStyleSheet("background-color: #e74c3c; color: white; font-size: 16px;")
            self.add_log("시스템이 시작되었습니다.")
        else:
            self.start_button.setText("▶️ 시작")
            self.start_button.setStyleSheet("background-color: #27ae60; color: white; font-size: 16px;")
            self.add_log("시스템이 정지되었습니다.")
    
    def take_snapshot(self):
        """스냅샷 촬영"""
        if self.current_frame is not None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"snapshot_{timestamp}.jpg"
            
            save_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'images')
            os.makedirs(save_dir, exist_ok=True)
            filepath = os.path.join(save_dir, filename)
            
            cv2.imwrite(filepath, self.current_frame)
            self.add_log(f"스냅샷 저장: {filename}")
        else:
            self.add_log("스냅샷을 촬영할 수 없습니다.")
    
    def voice_input(self):
        """음성 입력"""
        self.add_log("🎤 음성 입력 대기 중...")
        # TODO: 실제 음성 인식 통합
    
    def clear_conversation(self):
        """대화 기록 지우기"""
        self.conversation_text.clear()
        self.add_log("대화 기록이 지워졌습니다.")
    
    def update_frame(self, frame: np.ndarray):
        """비디오 프레임 업데이트"""
        self.current_frame = frame.copy()
        
        # OpenCV BGR -> RGB 변환
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        
        # QImage 생성
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # QLabel에 표시
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(
            self.video_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)
    
    def update_status(self, person_count: int, risk_level: str):
        """상태 정보 업데이트"""
        self.face_count = person_count
        self.risk_level = risk_level
        
        # 사람 수 업데이트
        self.person_count_label.setText(f"감지된 사람: {person_count}명")
        
        # 위험도 업데이트
        risk_map = {
            'normal': ('정상', 'green'),
            'caution': ('주의', 'orange'),
            'danger': ('위험', 'red')
        }
        risk_text, risk_color = risk_map.get(risk_level, ('알 수 없음', 'gray'))
        self.risk_level_label.setText(f"위험도: {risk_text}")
        self.risk_level_label.setStyleSheet(f"color: {risk_color}; font-weight: bold;")
    
    def update_scene_description(self, description: str):
        """장면 설명 업데이트"""
        self.scene_text.setText(description)
    
    def add_conversation(self, speaker: str, message: str):
        """대화 추가"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        if speaker == "user":
            text = f"[{timestamp}] 👤 사용자: {message}"
        else:
            text = f"[{timestamp}] 🤖 딥케어: {message}"
        
        self.conversation_text.append(text)
        self.conversation_text.append("")  # 빈 줄 추가
    
    def add_log(self, message: str):
        """로그 메시지 추가 (시스템 메시지)"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        text = f"[{timestamp}] ℹ️  {message}"
        self.conversation_text.append(text)
        self.conversation_text.append("")
    
    def update_time(self):
        """시간 업데이트"""
        current_time = datetime.now().strftime('%H:%M:%S')
        self.time_label.setText(f"시간: {current_time}")


def create_gui_app():
    """GUI 애플리케이션 생성"""
    if not PYQT5_AVAILABLE:
        print("PyQt5가 설치되지 않았습니다.")
        print("설치: pip install PyQt5")
        return None
    
    app = QApplication(sys.argv)
    window = DeepCareGUI()
    window.show()
    
    return app, window


def test_gui():
    """GUI 테스트"""
    if not PYQT5_AVAILABLE:
        return
    
    app, window = create_gui_app()
    
    # 테스트 데이터
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(
        test_frame, "DeepCare AI Test", (150, 240),
        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2
    )
    
    # 프레임 업데이트
    window.update_frame(test_frame)
    
    # 상태 업데이트
    window.update_status(1, 'normal')
    window.update_scene_description("테스트 장면: 1명의 사람이 화면 중앙에 있습니다.")
    
    # 대화 추가
    window.add_conversation("user", "안녕하세요")
    window.add_conversation("assistant", "안녕하세요! 오늘 기분은 어떠세요?")
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    test_gui()

