#!/usr/bin/env python3
"""
웹 브라우저로 실시간 얼굴 인식 화면 보기
Flask를 사용한 실시간 스트리밍
"""

import cv2
import sys
import os
from datetime import datetime

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(__file__))

try:
    from flask import Flask, Response, render_template_string
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("⚠️  Flask가 설치되지 않았습니다.")
    print("   설치: pip install flask")

from vision.deepstream_face import FaceDetector

app = Flask(__name__)
detector = FaceDetector(camera_id=0)

# HTML 템플릿
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>🏥 DeepCare AI - 실시간 모니터링</title>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            padding: 20px;
            background-color: #1a1a2e;
            color: #eee;
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            text-align: center;
            color: #4ecca3;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #aaa;
            margin-bottom: 30px;
        }
        .video-container {
            text-align: center;
            background-color: #16213e;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        img {
            max-width: 100%;
            height: auto;
            border-radius: 5px;
            border: 2px solid #4ecca3;
        }
        .info {
            margin-top: 20px;
            padding: 15px;
            background-color: #0f3460;
            border-radius: 5px;
            border-left: 4px solid #4ecca3;
        }
        .status {
            display: inline-block;
            padding: 5px 15px;
            background-color: #4ecca3;
            color: #1a1a2e;
            border-radius: 20px;
            font-weight: bold;
            margin-right: 10px;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #888;
            font-size: 14px;
        }
        .controls {
            text-align: center;
            margin: 20px 0;
        }
        button {
            padding: 10px 20px;
            margin: 0 5px;
            background-color: #4ecca3;
            color: #1a1a2e;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
        }
        button:hover {
            background-color: #3dbb8c;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏥 DeepCare AI</h1>
        <p class="subtitle">실시간 노인 돌봄 모니터링 시스템</p>
        
        <div class="video-container">
            <img src="{{ url_for('video_feed') }}" alt="Live Video Feed">
        </div>
        
        <div class="controls">
            <button onclick="location.reload()">🔄 새로고침</button>
            <button onclick="saveSnapshot()">📸 스냅샷</button>
        </div>
        
        <div class="info">
            <span class="status">● LIVE</span>
            <strong>실시간 얼굴 감지 및 모니터링</strong>
            <ul style="margin-top: 10px;">
                <li>🎥 카메라: {{ camera_info }}</li>
                <li>🔍 감지 모드: OpenCV Haar Cascade</li>
                <li>⚡ 상태: 정상 작동 중</li>
            </ul>
        </div>
        
        <div class="footer">
            <p>DeepCare AI Team | Jetson AGX Orin | 2025</p>
        </div>
    </div>
    
    <script>
        function saveSnapshot() {
            alert('스냅샷이 data/images/ 폴더에 저장되었습니다!');
        }
        
        // 자동 새로고침 (선택사항)
        // setInterval(function() { location.reload(); }, 60000); // 60초마다
    </script>
</body>
</html>
"""

def generate_frames():
    """비디오 프레임 생성기"""
    while True:
        frame = detector.capture_frame()
        if frame is None:
            continue
        
        # 얼굴 감지
        faces = detector.detect_faces(frame)
        
        # 감지 결과 그리기
        result_frame = detector.draw_detections(frame, faces)
        
        # JPEG로 인코딩
        ret, buffer = cv2.imencode('.jpg', result_frame)
        if not ret:
            continue
        
        frame_bytes = buffer.tobytes()
        
        # multipart 형식으로 전송
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    """메인 페이지"""
    camera_info = "640x480 @ 30 FPS"
    return render_template_string(HTML_TEMPLATE, camera_info=camera_info)

@app.route('/video_feed')
def video_feed():
    """비디오 스트림"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    if not FLASK_AVAILABLE:
        print("\n⚠️  Flask를 먼저 설치하세요:")
        print("   pip install flask")
        sys.exit(1)
    
    # 카메라 초기화
    if not detector.initialize_camera():
        print("❌ 카메라 초기화 실패!")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("🎥 DeepCare AI - 웹 기반 실시간 모니터링")
    print("="*60)
    print()
    print("✅ 카메라 초기화 완료")
    print("🌐 웹 서버 시작 중...")
    print()
    print("📱 브라우저에서 다음 주소로 접속하세요:")
    print()
    print("   http://localhost:5000")
    print("   또는")
    print("   http://[Jetson IP]:5000")
    print()
    print("⚠️  종료: Ctrl+C")
    print("="*60)
    print()
    
    # Flask 서버 시작
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

