#!/usr/bin/env python3
"""
DeepCare AI - 인터랙티브 대화형 대시보드
3열 레이아웃: 대화 | 비디오 | 바이탈
"""

import cv2
import sys
import os
import numpy as np
from datetime import datetime
from collections import deque
import time
import json
from threading import Lock

sys.path.insert(0, os.path.dirname(__file__))

try:
    from flask import Flask, Response, render_template_string, jsonify, request
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("⚠️  Flask 설치 필요: pip install flask flask-cors")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

from vision.deepstream_face import FaceDetector
from brain.llm_brain import ConversationBrain
from speech.tts_speak import TextToSpeech

app = Flask(__name__)
CORS(app)

detector = FaceDetector(camera_id=0)
brain = ConversationBrain(use_openai=True)
tts = TextToSpeech()

# 대화 기록
conversation_history = []
conversation_lock = Lock()

# MediaPipe 초기화
if MEDIAPIPE_AVAILABLE:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

# rPPG 데이터
ppg_buffer = deque(maxlen=150)
heart_rate = 75

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>DeepCare AI - Interactive Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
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
        
        /* 헤더 */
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
        
        /* 3열 그리드 */
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 2fr 0.8fr;
            gap: 15px;
            flex: 1;
            min-height: 0;
        }
        
        /* 대화 패널 (왼쪽) */
        .chat-panel {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
            overflow: hidden;
        }
        
        .chat-header {
            display: flex;
            align-items: center;
            gap: 10px;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .chat-header h3 {
            font-size: 16px;
            font-weight: 600;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 12px;
            padding-right: 8px;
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
        
        .message {
            padding: 12px 16px;
            border-radius: 12px;
            max-width: 90%;
            animation: slideIn 0.3s ease;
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
        
        .chat-input-area {
            display: flex;
            gap: 10px;
        }
        
        .chat-input {
            flex: 1;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 12px 16px;
            color: white;
            font-size: 14px;
            outline: none;
            transition: all 0.3s ease;
        }
        
        .chat-input:focus {
            background: rgba(255, 255, 255, 0.08);
            border-color: rgba(102, 126, 234, 0.5);
        }
        
        .chat-input::placeholder {
            color: rgba(255, 255, 255, 0.4);
        }
        
        .btn-send {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            padding: 12px 24px;
            border-radius: 12px;
            color: white;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        }
        
        .btn-send:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }
        
        .btn-voice {
            background: linear-gradient(135deg, #4ecca3 0%, #3ab795 100%);
            border: none;
            padding: 12px 20px;
            border-radius: 12px;
            color: white;
            font-size: 18px;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(78, 204, 163, 0.3);
        }
        
        .btn-voice:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(78, 204, 163, 0.5);
        }
        
        .btn-voice.recording {
            animation: recordPulse 1s ease-in-out infinite;
        }
        
        @keyframes recordPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        
        /* 비디오 (중앙) */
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
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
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
        
        /* 바이탈 패널 (오른쪽, 작게) */
        .vitals-panel {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        
        .vital-card-small {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 15px;
            text-align: center;
        }
        
        .vital-icon-small {
            font-size: 28px;
            margin-bottom: 8px;
        }
        
        .vital-title-small {
            font-size: 10px;
            color: rgba(255, 255, 255, 0.6);
            text-transform: uppercase;
            margin-bottom: 8px;
        }
        
        .vital-value-small {
            font-size: 28px;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .vital-unit-small {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.5);
            display: block;
            margin-top: 2px;
        }
        
        .vital-status-small {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 10px;
            font-size: 9px;
            font-weight: 600;
            margin-top: 6px;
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
        
        .status-danger {
            background: rgba(239, 71, 111, 0.2);
            color: #ef476f;
            border: 1px solid rgba(239, 71, 111, 0.3);
        }
        
        /* 차트 */
        .chart-card-small {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 12px;
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        
        .chart-title-small {
            font-size: 11px;
            font-weight: 600;
            margin-bottom: 8px;
            color: rgba(255, 255, 255, 0.7);
        }
        
        .chart-wrapper-small {
            flex: 1;
            position: relative;
            min-height: 100px;
        }
        
        canvas {
            position: absolute;
            width: 100% !important;
            height: 100% !important;
        }
        
        /* 로딩 인디케이터 */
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
    </style>
</head>
<body>
    <div class="container">
        <!-- 헤더 -->
        <div class="header">
            <div class="header-left">
                <h1>DeepCare AI</h1>
                <div class="subtitle">실시간 의료 AI 비서 • 노인 돌봄 전문</div>
            </div>
            <div class="header-right">
                <div class="developer-tag">👨‍💻 개발: 조재민</div>
                <div class="tech-badge">rPPG 심박수 측정</div>
            </div>
        </div>
        
        <!-- 3열 그리드 -->
        <div class="main-grid">
            <!-- 왼쪽: 대화 패널 -->
            <div class="chat-panel">
                <div class="chat-header">
                    <span style="font-size: 20px;">💬</span>
                    <h3>AI 대화</h3>
                </div>
                
                <div class="chat-messages" id="chatMessages">
                    <div class="message message-ai">
                        <div>안녕하세요! 저는 딥케어 AI 비서입니다.</div>
                        <div class="message-time">00:00</div>
                    </div>
                </div>
                
                <div class="typing-indicator" id="typingIndicator">
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
                
                <div class="chat-input-area">
                    <button class="btn-voice" id="voiceBtn" onclick="startVoiceInput()">🎤</button>
                    <input type="text" class="chat-input" id="chatInput" 
                           placeholder="메시지를 입력하세요..." 
                           onkeypress="handleKeyPress(event)">
                    <button class="btn-send" onclick="sendMessage()">전송</button>
                </div>
            </div>
            
            <!-- 중앙: 비디오 -->
            <div class="video-container">
                <div class="video-wrapper">
                    <img src="{{ url_for('video_feed') }}" alt="Live Stream">
                    <div class="video-overlay">
                        <span class="status-dot"></span>LIVE
                    </div>
                </div>
            </div>
            
            <!-- 오른쪽: 바이탈 -->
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
                    <div class="vital-status-small status-normal" id="rrStatus">정상</div>
                </div>
                
                <div class="vital-card-small">
                    <div class="vital-icon-small">😊</div>
                    <div class="vital-title-small">Stress</div>
                    <div class="vital-value-small" id="stressLevel">25</div>
                    <span class="vital-unit-small">%</span>
                    <div class="vital-status-small status-normal" id="stressStatus">낮음</div>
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
        // 차트 초기화
        const heartRateCtx = document.getElementById('heartRateChart').getContext('2d');
        const ppgCtx = document.getElementById('ppgChart').getContext('2d');
        
        const heartRateChart = new Chart(heartRateCtx, {
            type: 'line',
            data: {
                labels: Array(20).fill(''),
                datasets: [{
                    data: Array(20).fill(75),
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
                            color: 'rgba(255, 255, 255, 0.5)',
                            font: { size: 9 },
                            stepSize: 20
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
                labels: Array(50).fill(''),
                datasets: [{
                    data: Array(50).fill(0).map(() => Math.sin(Math.random() * Math.PI * 2) * 50 + 128),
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
                            color: 'rgba(255, 255, 255, 0.5)',
                            font: { size: 9 }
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
        
        // 대화 기능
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
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        function sendMessage() {
            const input = document.getElementById('chatInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // 사용자 메시지 표시
            addMessage(message, true);
            input.value = '';
            
            // AI 응답 요청
            showTypingIndicator();
            
            fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: message })
            })
            .then(response => response.json())
            .then(data => {
                hideTypingIndicator();
                addMessage(data.response, false);
            })
            .catch(error => {
                hideTypingIndicator();
                addMessage('죄송합니다. 오류가 발생했습니다.', false);
            });
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function startVoiceInput() {
            const btn = document.getElementById('voiceBtn');
            btn.classList.add('recording');
            btn.textContent = '🔴';
            
            addMessage('🎤 음성 인식 중... (5초)', true);
            
            fetch('/api/voice_input', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    btn.classList.remove('recording');
                    btn.textContent = '🎤';
                    
                    if (data.text) {
                        // 음성 인식 결과를 대화창에 표시
                        document.getElementById('chatInput').value = data.text;
                    } else {
                        addMessage('음성을 인식하지 못했습니다.', false);
                    }
                })
                .catch(error => {
                    btn.classList.remove('recording');
                    btn.textContent = '🎤';
                    addMessage('음성 인식 오류가 발생했습니다.', false);
                });
        }
        
        function showTypingIndicator() {
            document.getElementById('typingIndicator').classList.add('active');
        }
        
        function hideTypingIndicator() {
            document.getElementById('typingIndicator').classList.remove('active');
        }
        
        // 바이탈 사인 업데이트
        function updateVitals() {
            fetch('/api/vitals')
                .then(response => response.json())
                .then(data => {
                    const hr = data.heart_rate;
                    const rr = data.resp_rate;
                    const stress = data.stress;
                    
                    document.getElementById('heartRate').textContent = hr;
                    document.getElementById('respRate').textContent = rr;
                    document.getElementById('stressLevel').textContent = stress;
                    
                    // 상태 업데이트
                    updateStatus('hrStatus', hr, 60, 100, '서맥', '정상', '빈맥');
                    updateStatus('rrStatus', rr, 12, 20, '서호흡', '정상', '빈호흡');
                    updateStatus('stressStatus', stress, 30, 60, '낮음', '보통', '높음');
                    
                    // 차트 업데이트
                    heartRateChart.data.datasets[0].data.push(hr);
                    heartRateChart.data.datasets[0].data.shift();
                    heartRateChart.update('none');
                    
                    ppgChart.data.datasets[0].data.push(data.ppg_value);
                    ppgChart.data.datasets[0].data.shift();
                    ppgChart.update('none');
                });
        }
        
        function updateStatus(id, value, lowThresh, highThresh, lowText, normalText, highText) {
            const elem = document.getElementById(id);
            elem.className = 'vital-status-small';
            
            if (value < lowThresh) {
                elem.classList.add('status-warning');
                elem.textContent = lowText;
            } else if (value > highThresh) {
                elem.classList.add('status-warning');
                elem.textContent = highText;
            } else {
                elem.classList.add('status-normal');
                elem.textContent = normalText;
            }
        }
        
        // 대화 히스토리 로드
        function loadConversationHistory() {
            fetch('/api/conversation_history')
                .then(response => response.json())
                .then(data => {
                    data.messages.forEach(msg => {
                        addMessage(msg.text, msg.is_user);
                    });
                });
        }
        
        // 초기화
        setInterval(updateVitals, 2000);
        loadConversationHistory();
    </script>
</body>
</html>
"""

def calculate_heart_rate_from_roi(roi):
    """ROI에서 rPPG 기법으로 심박수 계산"""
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
    except:
        return 75, 128

def generate_frames():
    """비디오 프레임 생성"""
    global heart_rate
    
    while True:
        frame = detector.capture_frame()
        if frame is None:
            continue
        
        faces = detector.detect_faces(frame)
        
        # MediaPipe Face Mesh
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
                    
                    # rPPG ROI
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
                            heart_rate, ppg_val = calculate_heart_rate_from_roi(roi)
                            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (255, 0, 255), 2)
        
        result_frame = detector.draw_detections(frame, faces)
        cv2.putText(result_frame, f'HR: {heart_rate} BPM', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        
        ret, buffer = cv2.imencode('.jpg', result_frame)
        if not ret:
            continue
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/vitals')
def get_vitals():
    """바이탈 사인 데이터"""
    if heart_rate > 0:
        resp_rate = int(heart_rate / 4.5)
        resp_rate = max(12, min(20, resp_rate))
    else:
        resp_rate = 16
    
    if heart_rate >= 60:
        stress = min(100, int((heart_rate - 60) / 0.4))
    else:
        stress = 0
    
    ppg_value = int(ppg_buffer[-1]) if len(ppg_buffer) > 0 else 128
    
    return jsonify({
        'heart_rate': heart_rate if heart_rate > 0 else 75,
        'resp_rate': resp_rate,
        'stress': stress,
        'ppg_value': ppg_value
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """AI 대화 API"""
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': '메시지를 입력해주세요.'})
    
    # 현재 바이탈 사인 정보
    scene_info = {
        'person_count': 1,
        'heart_rate': heart_rate,
        'risk_level': 'normal' if 60 <= heart_rate <= 100 else 'caution'
    }
    
    # AI 응답 생성
    response = brain.chat(user_message, scene_info)
    
    # 대화 기록에 추가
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
    
    # TTS 음성 출력 (백그라운드)
    try:
        tts.speak(response, blocking=False)
    except:
        pass
    
    return jsonify({'response': response})

@app.route('/api/voice_input', methods=['POST'])
def voice_input():
    """음성 입력 API"""
    try:
        from speech.stt_whisper import SpeechRecognizer
        
        recognizer = SpeechRecognizer(model_name="base", language="ko")
        text = recognizer.listen_and_transcribe(duration=5.0)
        
        return jsonify({'text': text if text else ''})
    except Exception as e:
        print(f"음성 인식 오류: {e}")
        return jsonify({'text': '', 'error': str(e)})

@app.route('/api/conversation_history')
def get_conversation_history():
    """대화 기록 조회"""
    with conversation_lock:
        return jsonify({'messages': conversation_history[-10:]})  # 최근 10개

if __name__ == '__main__':
    if not FLASK_AVAILABLE:
        print("❌ Flask 설치 필요: pip install flask flask-cors")
        sys.exit(1)
    
    if not detector.initialize_camera():
        print("❌ 카메라 초기화 실패!")
        sys.exit(1)
    
    print("\n" + "="*80)
    print("🚀 DeepCare AI - 인터랙티브 대화형 대시보드")
    print("="*80)
    print()
    print("✅ 카메라 초기화 완료")
    if MEDIAPIPE_AVAILABLE:
        print("✅ MediaPipe Face Mesh 활성화 (468 랜드마크)")
    print("✅ rPPG 심박수 측정 활성화")
    print("✅ AI 대화 시스템 활성화")
    print("✅ 음성 인식/합성 준비")
    print()
    print("🌐 브라우저에서 접속:")
    print()
    print("   http://localhost:5000")
    print("   http://172.27.37.219:5000")
    print()
    print("💬 기능:")
    print("   - 실시간 얼굴 메쉬 + rPPG")
    print("   - AI 텍스트 대화 (OpenAI GPT)")
    print("   - 음성 입력 (🎤 버튼)")
    print("   - 음성 출력 (자동 TTS)")
    print()
    print("⚠️  종료: Ctrl+C")
    print("="*80)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

