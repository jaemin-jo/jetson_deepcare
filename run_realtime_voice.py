#!/usr/bin/env python3
"""
DeepCare AI - 실시간 연속 음성 대화 시스템
버튼 없이 자동으로 음성 감지 및 대화
"""

import cv2
import sys
import os
import numpy as np
from datetime import datetime
from collections import deque
import time
import json
from threading import Lock, Thread
import queue

sys.path.insert(0, os.path.dirname(__file__))

# 환경 변수 로드 (중요!)
from dotenv import load_dotenv
load_dotenv()

# 오류 로깅 시스템
import logging
from collections import deque as error_deque

# 오류 버퍼
error_messages = error_deque(maxlen=50)
last_error_time = time.time()

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/jaemin/deepcare_ai/deepcare.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('DeepCare')

def log_error(message: str, exception: Exception = None):
    """오류 로깅"""
    global last_error_time
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    error_msg = f"[{timestamp}] {message}"
    if exception:
        error_msg += f" - {str(exception)}"
    
    error_messages.append(error_msg)
    logger.error(error_msg)
    last_error_time = time.time()
    
    # 10개 이상 쌓이면 요약 출력
    if len(error_messages) >= 10:
        print("\n" + "="*80)
        print("⚠️  최근 오류 요약 (최근 10개)")
        print("="*80)
        for err in list(error_messages)[-10:]:
            print(f"  {err}")
        print("="*80 + "\n")

def print_error_summary():
    """종료 시 오류 요약"""
    if len(error_messages) > 0:
        print("\n" + "="*80)
        print("📋 전체 오류 요약")
        print("="*80)
        print(f"총 {len(error_messages)}개의 오류가 발생했습니다:\n")
        for err in error_messages:
            print(f"  {err}")
        print("="*80)
        print(f"\n💾 상세 로그: /home/jaemin/deepcare_ai/deepcare.log")
        print("="*80 + "\n")
    else:
        print("\n✅ 오류 없이 정상 종료되었습니다.\n")

try:
    from flask import Flask, Response, render_template_string, jsonify, request
    from flask_socketio import SocketIO, emit
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("⚠️  Flask, flask-socketio 설치 필요")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

from vision.deepstream_face import FaceDetector

# Gemini 우선, 없으면 OpenAI
try:
    from brain.gemini_brain import GeminiConversationBrain
    USE_GEMINI = True
except:
    from brain.llm_brain import ConversationBrain
    USE_GEMINI = False

from speech.tts_speak import TextToSpeech

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

detector = FaceDetector(camera_id=0)

# Gemini 또는 OpenAI 사용
if USE_GEMINI:
    brain = GeminiConversationBrain(model="gemini-2.5-flash")
    print("✓ Gemini 2.5 Flash 사용 중 (빠르고 똑똑함)")
else:
    brain = ConversationBrain(use_openai=True)
    print("✓ OpenAI GPT 사용 중")

tts = TextToSpeech()

# 대화 관련
conversation_history = []
conversation_lock = Lock()
message_queue = queue.Queue()

# 음성 인식 상태
is_listening = False
listening_enabled = True

# MediaPipe
if MEDIAPIPE_AVAILABLE:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

# rPPG
ppg_buffer = deque(maxlen=150)
heart_rate = 75

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>DeepCare AI - Realtime Voice</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #0a0e27 0%, #1a1d3a 100%);
            color: #ffffff;
            overflow: hidden;
            height: 100vh;
        }
        
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(circle at 20% 50%, rgba(120, 119, 198, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(88, 166, 255, 0.1) 0%, transparent 50%);
            animation: pulse 8s ease-in-out infinite;
            pointer-events: none;
            z-index: 0;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 0.5; }
            50% { opacity: 0.8; }
        }
        
        .container {
            position: relative;
            z-index: 1;
            height: 100vh;
            display: flex;
            flex-direction: column;
            padding: 15px;
        }
        
        .header {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 12px 25px;
            margin-bottom: 15px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .header-left {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .header h1 {
            font-size: 24px;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .header h1::before {
            content: '🏥';
            font-size: 28px;
            animation: heartbeat 1.5s ease-in-out infinite;
        }
        
        @keyframes heartbeat {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        
        .subtitle {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.6);
        }
        
        .header-right {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .developer-tag {
            font-size: 15px;
            color: rgba(255, 255, 255, 0.7);
            background: rgba(102, 126, 234, 0.2);
            padding: 6px 18px;
            border-radius: 15px;
            border: 1px solid rgba(102, 126, 234, 0.4);
            font-weight: 600;
        }
        
        .tech-badge {
            font-size: 14px;
            color: rgba(78, 204, 163, 1);
            background: rgba(78, 204, 163, 0.15);
            padding: 5px 14px;
            border-radius: 12px;
            border: 1px solid rgba(78, 204, 163, 0.3);
            font-weight: 600;
        }
        
        /* 음성 상태 표시 */
        .voice-status {
            font-size: 13px;
            padding: 6px 16px;
            border-radius: 12px;
            border: 1px solid;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .voice-status.listening {
            background: rgba(239, 71, 111, 0.2);
            color: #ef476f;
            border-color: rgba(239, 71, 111, 0.4);
            animation: listenPulse 1.5s ease-in-out infinite;
        }
        
        .voice-status.idle {
            background: rgba(78, 204, 163, 0.2);
            color: #4ecca3;
            border-color: rgba(78, 204, 163, 0.4);
        }
        
        @keyframes listenPulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 2fr 0.8fr;
            gap: 15px;
            flex: 1;
            min-height: 0;
        }
        
        /* 모바일 레이아웃 */
        body.mobile-layout .main-grid {
            grid-template-columns: 1fr;
            grid-template-rows: auto 1fr auto;
        }
        
        body.mobile-layout .chat-panel {
            order: 2;
            max-height: 40vh;
        }
        
        body.mobile-layout .video-container {
            order: 1;
            max-height: 50vh;
        }
        
        body.mobile-layout .vitals-panel {
            order: 3;
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            max-height: 30vh;
        }
        
        body.mobile-layout .chart-card,
        body.mobile-layout .chart-card-small {
            display: none;
        }
        
        /* 모바일 토글 스위치 */
        .mobile-toggle {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(255, 255, 255, 0.05);
            padding: 6px 12px;
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .mobile-toggle:hover {
            background: rgba(255, 255, 255, 0.1);
        }
        
        .mobile-toggle-label {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.7);
            font-weight: 600;
        }
        
        .toggle-switch {
            position: relative;
            width: 44px;
            height: 24px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 12px;
            transition: all 0.3s ease;
        }
        
        .toggle-switch.active {
            background: linear-gradient(135deg, #4ecca3 0%, #3ab795 100%);
        }
        
        .toggle-switch::after {
            content: '';
            position: absolute;
            width: 18px;
            height: 18px;
            background: white;
            border-radius: 50%;
            top: 3px;
            left: 3px;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
        }
        
        .toggle-switch.active::after {
            left: 23px;
        }
        
        /* 모바일 반응형 */
        @media (max-width: 768px) {
            .main-grid {
                grid-template-columns: 1fr;
                grid-template-rows: auto 1fr auto;
            }
            
            .chat-panel {
                max-height: 40vh;
            }
            
            .video-container {
                max-height: 50vh;
            }
            
            .vitals-panel {
                grid-template-columns: repeat(3, 1fr);
                max-height: 30vh;
            }
            
            .chart-card,
            .chart-card-small {
                display: none;
            }
        }
        
        /* 대화 패널 */
        .chat-panel {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }
        
        .chat-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .chat-header h3 {
            font-size: 16px;
            font-weight: 600;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .voice-toggle-btn {
            background: linear-gradient(135deg, #4ecca3 0%, #3ab795 100%);
            border: none;
            padding: 6px 16px;
            border-radius: 10px;
            color: white;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .voice-toggle-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(78, 204, 163, 0.5);
        }
        
        .voice-toggle-btn.active {
            background: linear-gradient(135deg, #ef476f 0%, #d63a5f 100%);
            animation: recordPulse 1.5s ease-in-out infinite;
        }
        
        @keyframes recordPulse {
            0%, 100% { box-shadow: 0 0 0 0 rgba(239, 71, 111, 0.7); }
            50% { box-shadow: 0 0 0 10px rgba(239, 71, 111, 0); }
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
            gap: 12px;
            padding-right: 8px;
            scroll-behavior: smooth;
        }
        
        .chat-messages::-webkit-scrollbar {
            width: 6px;
        }
        
        .chat-messages::-webkit-scrollbar-track {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 3px;
        }
        
        .chat-messages::-webkit-scrollbar-thumb {
            background: rgba(102, 126, 234, 0.5);
            border-radius: 3px;
        }
        
        .chat-messages::-webkit-scrollbar-thumb:hover {
            background: rgba(102, 126, 234, 0.7);
        }
        
        .message {
            padding: 12px 16px;
            border-radius: 12px;
            max-width: 85%;
            animation: slideIn 0.3s ease;
            word-wrap: break-word;
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .message-user {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            align-self: flex-end;
            color: white;
        }
        
        .message-ai {
            background: rgba(78, 204, 163, 0.2);
            border: 1px solid rgba(78, 204, 163, 0.3);
            align-self: flex-start;
            color: rgba(255, 255, 255, 0.9);
        }
        
        .message-time {
            font-size: 10px;
            opacity: 0.6;
            margin-top: 4px;
        }
        
        .typing-indicator {
            display: none;
            padding: 12px 16px;
            background: rgba(78, 204, 163, 0.1);
            border: 1px solid rgba(78, 204, 163, 0.2);
            border-radius: 12px;
            align-self: flex-start;
        }
        
        .typing-indicator.active {
            display: block;
        }
        
        .typing-dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #4ecca3;
            margin: 0 3px;
            animation: typing 1.4s infinite;
        }
        
        .typing-dot:nth-child(2) {
            animation-delay: 0.2s;
        }
        
        .typing-dot:nth-child(3) {
            animation-delay: 0.4s;
        }
        
        @keyframes typing {
            0%, 60%, 100% { opacity: 0.3; }
            30% { opacity: 1; }
        }
        
        /* 비디오 */
        .video-container {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }
        
        .video-wrapper {
            width: 100%;
            height: 100%;
            border-radius: 12px;
            overflow: hidden;
        }
        
        .video-wrapper img {
            width: 100%;
            height: 100%;
            object-fit: contain;
            border: 2px solid rgba(102, 126, 234, 0.3);
            border-radius: 12px;
        }
        
        .video-overlay {
            position: absolute;
            top: 25px;
            left: 25px;
            background: rgba(0, 0, 0, 0.7);
            backdrop-filter: blur(10px);
            padding: 6px 14px;
            border-radius: 8px;
            border: 1px solid rgba(102, 126, 234, 0.5);
            font-size: 11px;
            font-weight: 600;
        }
        
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #4ecca3;
            display: inline-block;
            margin-right: 6px;
            animation: blink 2s ease-in-out infinite;
            box-shadow: 0 0 10px #4ecca3;
        }
        
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        
        /* 바이탈 (작게) */
        .vitals-panel {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        
        .vital-card-small {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 12px;
            text-align: center;
        }
        
        .vital-icon-small {
            font-size: 24px;
            margin-bottom: 6px;
        }
        
        .vital-title-small {
            font-size: 9px;
            color: rgba(255, 255, 255, 0.5);
            text-transform: uppercase;
            margin-bottom: 6px;
        }
        
        .vital-value-small {
            font-size: 24px;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .vital-unit-small {
            font-size: 11px;
            color: rgba(255, 255, 255, 0.4);
            display: block;
            margin-top: 2px;
        }
        
        .vital-status-small {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 8px;
            font-size: 9px;
            font-weight: 600;
            margin-top: 4px;
        }
        
        .status-normal {
            background: rgba(78, 204, 163, 0.2);
            color: #4ecca3;
            border: 1px solid rgba(78, 204, 163, 0.3);
        }
        
        .status-warning {
            background: rgba(255, 193, 7, 0.2);
            color: #ffc107;
            border: 1px solid rgba(255, 193, 7, 0.3);
        }
        
        .chart-card-small {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 10px;
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        
        .chart-title-small {
            font-size: 10px;
            font-weight: 600;
            margin-bottom: 6px;
            color: rgba(255, 255, 255, 0.6);
        }
        
        .chart-wrapper-small {
            flex: 1;
            position: relative;
            min-height: 80px;
        }
        
        canvas {
            position: absolute;
            width: 100% !important;
            height: 100% !important;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-left">
                <h1>DeepCare AI</h1>
                <div class="subtitle">실시간 의료 AI 비서 • 노인 돌봄 전문</div>
            </div>
            <div class="header-right">
                <div class="mobile-toggle" onclick="toggleMobileLayout()">
                    <span class="mobile-toggle-label">📱 모바일</span>
                    <div class="toggle-switch" id="mobileToggle"></div>
                </div>
                <div class="developer-tag">👨‍💻 개발: 조재민</div>
                <div class="tech-badge">rPPG 심박수 측정</div>
                <div class="voice-status idle" id="voiceStatus">
                    <span>🎤</span>
                    <span id="voiceStatusText">대기 중</span>
                </div>
            </div>
        </div>
        
        <div class="main-grid">
            <!-- 대화 패널 -->
            <div class="chat-panel">
                <div class="chat-header">
                    <h3><span>💬</span> AI 실시간 대화</h3>
                    <button class="voice-toggle-btn" id="voiceToggleBtn" onclick="toggleVoiceRecognition()">
                        🎙️ 음성 시작
                    </button>
                </div>
                
                <div class="chat-messages" id="chatMessages">
                    <div class="message message-ai">
                        <div>안녕하세요! 저는 딥케어 AI 비서입니다. 편하게 말씀해 주세요.</div>
                        <div class="message-time">시작</div>
                    </div>
                </div>
                
                <div class="typing-indicator" id="typingIndicator">
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
            </div>
            
            <!-- 비디오 -->
            <div class="video-container">
                <div class="video-wrapper">
                    <img src="{{ url_for('video_feed') }}" alt="Live">
                    <div class="video-overlay">
                        <span class="status-dot"></span>LIVE
                    </div>
                </div>
            </div>
            
            <!-- 바이탈 -->
            <div class="vitals-panel">
                <div class="vital-card-small">
                    <div class="vital-icon-small">❤️</div>
                    <div class="vital-title-small">Heart Rate</div>
                    <div class="vital-value-small" id="heartRate">75</div>
                    <span class="vital-unit-small">BPM</span>
                    <div class="vital-status-small status-normal" id="hrStatus">정상</div>
                </div>
                
                <div class="vital-card-small">
                    <div class="vital-icon-small">🫁</div>
                    <div class="vital-title-small">Respiratory</div>
                    <div class="vital-value-small" id="respRate">16</div>
                    <span class="vital-unit-small">RPM</span>
                    <div class="vital-status-small status-normal">정상</div>
                </div>
                
                <div class="vital-card-small">
                    <div class="vital-icon-small">😊</div>
                    <div class="vital-title-small">Stress</div>
                    <div class="vital-value-small" id="stressLevel">25</div>
                    <span class="vital-unit-small">%</span>
                    <div class="vital-status-small status-normal">낮음</div>
                </div>
                
                <div class="chart-card-small">
                    <div class="chart-title-small">📈 심박수</div>
                    <div class="chart-wrapper-small">
                        <canvas id="heartRateChart"></canvas>
                    </div>
                </div>
                
                <div class="chart-card-small">
                    <div class="chart-title-small">🌊 rPPG</div>
                    <div class="chart-wrapper-small">
                        <canvas id="ppgChart"></canvas>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // 모바일 레이아웃 토글
        function toggleMobileLayout() {
            const body = document.body;
            const toggle = document.getElementById('mobileToggle');
            const isMobile = body.classList.contains('mobile-layout');
            
            if (isMobile) {
                body.classList.remove('mobile-layout');
                toggle.classList.remove('active');
                localStorage.setItem('mobileLayout', 'false');
            } else {
                body.classList.add('mobile-layout');
                toggle.classList.add('active');
                localStorage.setItem('mobileLayout', 'true');
            }
        }
        
        // 페이지 로드 시 모바일 레이아웃 설정 복원
        window.addEventListener('DOMContentLoaded', function() {
            const savedLayout = localStorage.getItem('mobileLayout');
            if (savedLayout === 'true') {
                document.body.classList.add('mobile-layout');
                document.getElementById('mobileToggle').classList.add('active');
            }
        });
        
        // Web Speech API (브라우저 내장 음성 인식)
        let recognition = null;
        let isRecognitionActive = false;
        
        // 브라우저 음성 인식 초기화
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.lang = 'ko-KR';
            recognition.continuous = true;
            recognition.interimResults = false;
            
            recognition.onresult = function(event) {
                const result = event.results[event.results.length - 1];
                if (result.isFinal) {
                    const transcript = result[0].transcript.trim();
                    if (transcript) {
                        handleUserSpeech(transcript);
                    }
                }
            };
            
            recognition.onerror = function(event) {
                console.error('음성 인식 오류:', event.error);
                if (event.error === 'no-speech') {
                    // 무음은 오류가 아님
                    return;
                }
                updateVoiceStatus('idle', '대기 중');
            };
            
            recognition.onend = function() {
                // 자동 재시작
                if (isRecognitionActive) {
                    setTimeout(() => {
                        try {
                            recognition.start();
                        } catch (e) {
                            // 이미 실행 중인 경우 무시
                        }
                    }, 100);
                }
            };
        }
        
        function toggleVoiceRecognition() {
            const btn = document.getElementById('voiceToggleBtn');
            
            if (!recognition) {
                alert('이 브라우저는 음성 인식을 지원하지 않습니다. Chrome을 사용하세요.');
                return;
            }
            
            if (isRecognitionActive) {
                // 중지
                isRecognitionActive = false;
                recognition.stop();
                btn.classList.remove('active');
                btn.textContent = '🎙️ 음성 시작';
                updateVoiceStatus('idle', '대기 중');
            } else {
                // 시작
                isRecognitionActive = true;
                recognition.start();
                btn.classList.add('active');
                btn.textContent = '🔴 음성 중지';
                updateVoiceStatus('listening', '듣는 중...');
            }
        }
        
        function handleUserSpeech(text) {
            console.log('인식됨:', text);
            
            // 사용자 메시지 표시
            addMessage(text, true);
            
            // AI 응답 요청
            showTypingIndicator();
            updateVoiceStatus('listening', 'AI 응답 중...');
            
            fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text })
            })
            .then(response => response.json())
            .then(data => {
                hideTypingIndicator();
                addMessage(data.response, false);
                updateVoiceStatus('listening', '듣는 중...');
            })
            .catch(error => {
                hideTypingIndicator();
                addMessage('오류가 발생했습니다.', false);
                updateVoiceStatus('listening', '듣는 중...');
            });
        }
        
        function updateVoiceStatus(status, text) {
            const elem = document.getElementById('voiceStatus');
            const textElem = document.getElementById('voiceStatusText');
            
            elem.className = 'voice-status ' + status;
            textElem.textContent = text;
        }
        
        function addMessage(text, isUser) {
            const messagesDiv = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + (isUser ? 'message-user' : 'message-ai');
            
            const now = new Date();
            const timeStr = now.getHours().toString().padStart(2, '0') + ':' + 
                           now.getMinutes().toString().padStart(2, '0');
            
            messageDiv.innerHTML = `
                <div>${text}</div>
                <div class="message-time">${timeStr}</div>
            `;
            
            messagesDiv.appendChild(messageDiv);
            
            // 부드러운 자동 스크롤
            setTimeout(() => {
                messagesDiv.scrollTo({
                    top: messagesDiv.scrollHeight,
                    behavior: 'smooth'
                });
            }, 100);
        }
        
        function showTypingIndicator() {
            document.getElementById('typingIndicator').classList.add('active');
        }
        
        function hideTypingIndicator() {
            document.getElementById('typingIndicator').classList.remove('active');
        }
        
        // 차트
        const heartRateCtx = document.getElementById('heartRateChart').getContext('2d');
        const ppgCtx = document.getElementById('ppgChart').getContext('2d');
        
        const heartRateChart = new Chart(heartRateCtx, {
            type: 'line',
            data: {
                labels: Array(15).fill(''),
                datasets: [{
                    data: Array(15).fill(75),
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        min: 50,
                        max: 120,
                        ticks: { 
                            color: 'rgba(255, 255, 255, 0.4)',
                            font: { size: 8 }
                        },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    x: {
                        ticks: { display: false },
                        grid: { display: false }
                    }
                }
            }
        });
        
        const ppgChart = new Chart(ppgCtx, {
            type: 'line',
            data: {
                labels: Array(40).fill(''),
                datasets: [{
                    data: Array(40).fill(128),
                    borderColor: '#4ecca3',
                    backgroundColor: 'rgba(78, 204, 163, 0.1)',
                    borderWidth: 1.5,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        min: 0,
                        max: 255,
                        ticks: { 
                            color: 'rgba(255, 255, 255, 0.4)',
                            font: { size: 8 }
                        },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    x: {
                        ticks: { display: false },
                        grid: { display: false }
                    }
                }
            }
        });
        
        // 바이탈 업데이트
        function updateVitals() {
            fetch('/api/vitals')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('heartRate').textContent = data.heart_rate;
                    document.getElementById('respRate').textContent = data.resp_rate;
                    document.getElementById('stressLevel').textContent = data.stress;
                    
                    // 심박수 상태
                    const hrStatus = document.getElementById('hrStatus');
                    hrStatus.className = 'vital-status-small';
                    if (data.heart_rate < 60) {
                        hrStatus.classList.add('status-warning');
                        hrStatus.textContent = '서맥';
                    } else if (data.heart_rate > 100) {
                        hrStatus.classList.add('status-warning');
                        hrStatus.textContent = '빈맥';
                    } else {
                        hrStatus.classList.add('status-normal');
                        hrStatus.textContent = '정상';
                    }
                    
                    // 차트
                    heartRateChart.data.datasets[0].data.push(data.heart_rate);
                    heartRateChart.data.datasets[0].data.shift();
                    heartRateChart.update('none');
                    
                    ppgChart.data.datasets[0].data.push(data.ppg_value);
                    ppgChart.data.datasets[0].data.shift();
                    ppgChart.update('none');
                });
        }
        
        setInterval(updateVitals, 2000);
        
        // 안내 메시지
        setTimeout(() => {
            addMessage('💡 상단의 "🎙️ 음성 시작" 버튼을 클릭하면 실시간 음성 대화가 시작됩니다!', false);
        }, 1000);
    </script>
</body>
</html>
"""

# rPPG 계산 (이전과 동일)
def calculate_heart_rate_from_roi(roi):
    try:
        green_channel = roi[:, :, 1]
        mean_green = np.mean(green_channel)
        ppg_buffer.append(mean_green)
        
        if len(ppg_buffer) >= 90:
            signal = np.array(list(ppg_buffer))
            signal = signal - np.mean(signal)
            
            try:
                from scipy import signal as sp_signal
                b, a = sp_signal.butter(3, [0.7, 3.5], btype='band', fs=30)
                filtered = sp_signal.filtfilt(b, a, signal)
            except:
                filtered = signal
            
            fft = np.fft.fft(filtered)
            freqs = np.fft.fftfreq(len(filtered), 1/30)
            
            mask = (freqs >= 1.0) & (freqs <= 2.5)
            masked_fft = np.abs(fft[mask])
            masked_freqs = freqs[mask]
            
            if len(masked_fft) > 0:
                peak_freq = masked_freqs[np.argmax(masked_fft)]
                bpm = peak_freq * 60
                bpm = max(50, min(120, int(bpm)))
                
                global heart_rate
                if heart_rate > 0 and abs(bpm - heart_rate) > 15:
                    bpm = int(heart_rate * 0.7 + bpm * 0.3)
                
                return bpm, int(mean_green)
        
        return 75, int(mean_green)
    except Exception as e:
        log_error("rPPG 계산 오류", e)
        return 75, 128

def generate_frames():
    global heart_rate
    
    frame_count = 0
    last_error_report = time.time()
    
    while True:
        try:
            frame = detector.capture_frame()
            if frame is None:
                log_error("프레임 캡처 실패")
                continue
            
            frame_count += 1
            
            # 30초마다 오류 리포트
            if time.time() - last_error_report > 30:
                if len(error_messages) > 0:
                    logger.warning(f"최근 30초간 {len(error_messages)}개 오류 발생")
                else:
                    logger.info(f"정상 작동 중 (프레임: {frame_count})")
                last_error_report = time.time()
            
            faces = detector.detect_faces(frame)
            
            if MEDIAPIPE_AVAILABLE and len(faces) > 0:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                h, w = frame.shape[:2]
                
                for face_landmarks in results.multi_face_landmarks:
                    for idx, landmark in enumerate(face_landmarks.landmark):
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        
                        if idx in [1, 33, 61, 199, 263, 291]:
                            cv2.circle(frame, (x, y), 3, (0, 255, 255), -1)
                        else:
                            cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)
                    
                    forehead_landmarks = [10, 338, 297, 332, 284, 251, 389, 356, 454]
                    forehead_points = []
                    for idx in forehead_landmarks:
                        landmark = face_landmarks.landmark[idx]
                        forehead_points.append([int(landmark.x * w), int(landmark.y * h)])
                    
                    if len(forehead_points) > 0:
                        forehead_points = np.array(forehead_points)
                        x_min, y_min = forehead_points.min(axis=0)
                        x_max, y_max = forehead_points.max(axis=0)
                        
                        roi = frame[y_min:y_max, x_min:x_max]
                        if roi.size > 0:
                            heart_rate, _ = calculate_heart_rate_from_roi(roi)
                            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (255, 0, 255), 2)
        
            result_frame = detector.draw_detections(frame, faces)
            cv2.putText(result_frame, f'HR: {heart_rate} BPM', (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', result_frame)
            if not ret:
                log_error("JPEG 인코딩 실패")
                continue
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                   
        except Exception as e:
            log_error("프레임 처리 오류", e)
            continue

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/vitals')
def get_vitals():
    if heart_rate > 0:
        resp_rate = int(heart_rate / 4.5)
        resp_rate = max(12, min(20, resp_rate))
    else:
        resp_rate = 16
    
    stress = min(100, int((heart_rate - 60) / 0.4)) if heart_rate >= 60 else 0
    ppg_value = int(ppg_buffer[-1]) if len(ppg_buffer) > 0 else 128
    
    return jsonify({
        'heart_rate': heart_rate if heart_rate > 0 else 75,
        'resp_rate': resp_rate,
        'stress': stress,
        'ppg_value': ppg_value
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'response': '메시지를 입력해주세요.'})
        
        logger.info(f"사용자 메시지: {user_message}")
        
        # 현재 바이탈 정보를 더 자세히 전달
        if heart_rate > 0:
            resp_rate = int(heart_rate / 4.5)
            resp_rate = max(12, min(20, resp_rate))
        else:
            resp_rate = 16
        
        stress = min(100, int((heart_rate - 60) / 0.4)) if heart_rate >= 60 else 0
        
        scene_info = {
            'person_count': 1,
            'heart_rate': heart_rate,
            'respiratory_rate': resp_rate,
            'stress_level': stress,
            'risk_level': 'normal' if 60 <= heart_rate <= 100 else 'caution',
            'description': f'현재 심박수 {heart_rate} BPM, 호흡수 {resp_rate} RPM, 스트레스 {stress}%'
        }
        
        response = brain.chat(user_message, scene_info)
        logger.info(f"AI 응답: {response[:100]}...")
        
        with conversation_lock:
            conversation_history.append({
                'text': user_message,
                'is_user': True,
                'timestamp': datetime.now().isoformat()
            })
            conversation_history.append({
                'text': response,
                'is_user': False,
                'timestamp': datetime.now().isoformat()
            })
        
        # TTS 음성 출력
        try:
            tts.speak(response, blocking=False)
        except Exception as e:
            log_error("TTS 출력 오류", e)
        
        return jsonify({'response': response})
        
    except Exception as e:
        log_error("채팅 API 오류", e)
        return jsonify({'response': '죄송합니다. 오류가 발생했습니다.', 'error': str(e)})

if __name__ == '__main__':
    try:
        if not FLASK_AVAILABLE:
            print("❌ Flask 설치 필요: pip install flask flask-socketio flask-cors")
            sys.exit(1)
        
        if not detector.initialize_camera():
            print("❌ 카메라 초기화 실패!")
            sys.exit(1)
        
        print("\n" + "="*80)
        print("🚀 DeepCare AI - 실시간 연속 음성 대화 시스템")
        print("="*80)
        print()
        print("✅ 카메라 초기화 완료")
        if MEDIAPIPE_AVAILABLE:
            print("✅ Face Mesh 468 포인트 활성화")
        print("✅ rPPG 심박수 측정 활성화")
        
        # AI 모델 확인
        if USE_GEMINI:
            print("✅ Gemini 2.5 Flash 대화 시스템 (무료, 빠름, 똑똑함)")
        else:
            print("✅ OpenAI GPT 대화 시스템")
        
        print("✅ 실시간 음성 인식 (Web Speech API)")
        print("✅ 자동 TTS 음성 출력")
        print()
        # 동적 IP 주소 감지
        def get_local_ip():
            try:
                import socket
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('8.8.8.8', 80))
                ip = s.getsockname()[0]
                s.close()
                return ip
            except:
                try:
                    import subprocess
                    result = subprocess.run(['hostname', '-I'], capture_output=True, text=True)
                    return result.stdout.strip().split()[0] if result.stdout.strip() else 'localhost'
                except:
                    return 'localhost'
        
        local_ip = get_local_ip()
        
        print("🌐 브라우저 접속:")
        print()
        print("   📱 로컬 접속:")
        print(f"      http://localhost:5000")
        print()
        print("   🌍 네트워크 공유 (같은 WiFi/네트워크 내):")
        print(f"      http://{local_ip}:5000")
        print()
        print("   💡 다른 기기에서 접속:")
        print(f"      - 스마트폰/태블릿: http://{local_ip}:5000")
        print(f"      - 다른 PC: http://{local_ip}:5000")
        print()
        print("   ⚠️  인터넷 공유 (외부 접근) 필요시:")
        print("      - ngrok 설치: curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && echo 'deb https://ngrok-agent.s3.amazonaws.com buster main' | sudo tee /etc/apt/sources.list.d/ngrok.list && sudo apt update && sudo apt install ngrok")
        print("      - ngrok 실행: ngrok http 5000")
        print("      - ngrok 링크를 다른 사람에게 공유하세요!")
        print()
        print("💡 사용 방법:")
        print("   1. 브라우저에서 '🎙️ 음성 시작' 버튼 클릭")
        print("   2. 마이크 권한 허용")
        print("   3. 자연스럽게 말하기 (버튼 누를 필요 없음)")
        print("   4. AI가 자동으로 응답 (음성 + 텍스트)")
        print()
        print("⚠️  Chrome 브라우저 권장 (Web Speech API 지원)")
        print("⚠️  종료: Ctrl+C")
        print("💾 로그 파일: /home/jaemin/deepcare_ai/deepcare.log")
        print("="*80)
        print()
        
        logger.info("DeepCare AI 시스템 시작")
        
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  시스템 종료 중...")
        logger.info("사용자가 시스템 종료 요청")
        print_error_summary()
        
    except Exception as e:
        log_error("시스템 치명적 오류", e)
        print(f"\n❌ 치명적 오류: {e}")
        import traceback
        traceback.print_exc()
        print_error_summary()
        
    finally:
        print("\n👋 DeepCare AI 종료 완료")

