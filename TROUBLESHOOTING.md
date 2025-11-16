# 🔧 DeepCare AI - 문제 해결 가이드

## 카메라 관련 문제

### 1. 카메라가 인식되지 않음

#### 증상
```
✗ 사용 가능한 카메라가 없습니다!
```

#### 해결 방법

**A. 카메라 장치 확인**
```bash
# 비디오 장치 확인
ls -la /dev/video*

# v4l2-utils로 확인
v4l2-ctl --list-devices
```

**B. 카메라 연결 확인**
```bash
# USB 장치 확인
lsusb | grep -i camera
lsusb | grep -i logitech
```

Logitech C270의 경우:
```
Bus 001 Device 003: ID 046d:0825 Logitech, Inc. Webcam C270
```

**C. 권한 확인**
```bash
# 현재 사용자를 video 그룹에 추가
sudo usermod -a -G video $USER

# 그룹 확인
groups $USER

# 재로그인 또는 재부팅 필요
```

**D. 카메라 드라이버 확인**
```bash
# UVC 드라이버 확인
lsmod | grep uvcvideo

# 드라이버 재로드
sudo modprobe -r uvcvideo
sudo modprobe uvcvideo
```

### 2. 특정 카메라 장치만 사용

```bash
# /dev/video0이 작동하지 않으면 다른 번호 시도
python3 app.py --camera 1
python3 app.py --camera 2
```

### 3. 카메라 해상도/FPS 문제

**카메라가 지원하는 포맷 확인**
```bash
v4l2-ctl -d /dev/video0 --list-formats-ext
```

**코드에서 해상도 변경** (`vision/deepstream_face.py`):
```python
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
self.cap.set(cv2.CAP_PROP_FPS, 30)
```

## GUI 관련 문제

### 1. PyQt5 설치 오류

```bash
# PyQt5 재설치
pip uninstall PyQt5 PyQt5-sip
pip install PyQt5

# 또는 시스템 패키지 사용
sudo apt-get install python3-pyqt5
```

### 2. GUI가 표시되지 않음 (SSH 접속 시)

**X11 포워딩 설정**
```bash
# SSH 연결 시
ssh -X user@jetson-ip

# DISPLAY 환경 변수 확인
echo $DISPLAY
```

**대안: 콘솔 모드 사용**
```bash
python3 app.py --no-gui
```

### 3. GUI 성능 문제

**하드웨어 가속 활성화**
```bash
# Jetson 최대 성능 모드
sudo nvpmodel -m 0
sudo jetson_clocks
```

## 음성 관련 문제

### 1. Whisper 설치 오류

```bash
# ffmpeg 설치 (Whisper 의존성)
sudo apt-get install ffmpeg

# Whisper 재설치
pip install --upgrade openai-whisper
```

### 2. 마이크 인식 안됨

```bash
# 마이크 장치 확인
arecord -l

# PulseAudio 상태 확인
pactl info

# PortAudio 재설치
sudo apt-get install --reinstall portaudio19-dev
pip install --force-reinstall pyaudio
```

### 3. TTS 음성 출력 없음

```bash
# espeak 설치 확인
espeak "test"

# ALSA 설정 확인
aplay -l

# espeak 재설치
sudo apt-get install --reinstall espeak espeak-data
```

## Python 패키지 문제

### 1. ImportError 발생

```bash
# 가상 환경이 활성화되었는지 확인
which python3
# 출력: /home/jaemin/deepcare_ai/venv/bin/python3

# 가상 환경 활성화
source venv/bin/activate

# 패키지 재설치
pip install -r requirements.txt
```

### 2. 패키지 충돌

```bash
# 가상 환경 재생성
deactivate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. pip 설치 오류

```bash
# pip 업그레이드
pip install --upgrade pip setuptools wheel

# 특정 패키지 빌드 문제 시
sudo apt-get install python3-dev build-essential
```

## OpenAI API 문제

### 1. API 키 오류

```bash
# .env 파일 확인
cat .env

# API 키 설정
nano .env
# OPENAI_API_KEY=sk-your-actual-api-key-here
```

**환경 변수 확인**
```bash
source .env
echo $OPENAI_API_KEY
```

### 2. API 호출 실패

- 인터넷 연결 확인
- API 키 유효성 확인
- 사용 한도 확인

**대안: 로컬 모드 사용**
```bash
python3 app.py  # OpenAI 없이 규칙 기반으로 작동
```

## Jetson 특화 문제

### 1. 메모리 부족

```bash
# 스왑 메모리 확인
free -h

# 스왑 파일 생성 (필요시)
sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### 2. GPU 활용 안됨

```bash
# GPU 사용률 모니터링
tegrastats

# CUDA 설치 확인
nvcc --version

# TensorRT 확인
dpkg -l | grep tensorrt
```

### 3. 과열 문제

```bash
# 온도 모니터링
watch -n 1 cat /sys/devices/virtual/thermal/thermal_zone*/temp

# 팬 속도 조절 (가능한 경우)
sudo jetson_clocks --fan
```

## 성능 최적화

### 1. Jetson 성능 모드 설정

```bash
# 최대 성능 모드 (MAXN)
sudo nvpmodel -m 0

# 클럭 최대화
sudo jetson_clocks

# 현재 모드 확인
sudo nvpmodel -q
```

### 2. 프레임 처리 속도 개선

**app.py 수정**:
```python
# 프레임 처리 간격 조정
self.frame_timer.start(50)  # 20 FPS (기본 33ms = 30 FPS)
```

**장면 분석 간격 조정**:
```python
self.analysis_interval = 5.0  # 5초마다 분석 (기본 3초)
```

### 3. 해상도 낮추기

```python
# deepstream_face.py
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)   # 기본 640
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)  # 기본 480
```

## 로그 확인

### 애플리케이션 로그

```bash
# 상세 로그와 함께 실행
python3 app.py 2>&1 | tee app.log

# 오류만 필터링
python3 app.py 2>&1 | grep -i error
```

### 시스템 로그

```bash
# 최근 시스템 로그
sudo journalctl -xe

# 특정 서비스 로그
sudo journalctl -u your-service-name
```

## 일반적인 명령어

### 프로세스 관리

```bash
# 실행 중인 Python 프로세스 확인
ps aux | grep python

# 특정 프로세스 종료
kill <PID>

# 강제 종료
kill -9 <PID>
```

### 리소스 모니터링

```bash
# CPU, 메모리 사용률
htop

# GPU 사용률 (Jetson)
tegrastats

# 디스크 사용량
df -h

# 특정 디렉토리 크기
du -sh /home/jaemin/deepcare_ai
```

## 추가 도움말

### 커뮤니티 및 리소스

- **NVIDIA Jetson Forums**: https://forums.developer.nvidia.com/c/agx-autonomous-machines/jetson-embedded-systems/
- **OpenCV Docs**: https://docs.opencv.org/
- **PyQt5 Docs**: https://www.riverbankcomputing.com/static/Docs/PyQt5/

### 문제 보고

GitHub Issues에 다음 정보와 함께 보고해주세요:
1. 오류 메시지 전체
2. 실행 환경 (Jetson 모델, JetPack 버전)
3. 재현 단계
4. 로그 파일

```bash
# 시스템 정보 수집
python3 -c "from utils import get_system_info; import json; print(json.dumps(get_system_info(), indent=2))" > system_info.json
```

---

**도움이 더 필요하세요?**
- 📧 Email: support@deepcare-ai.example.com
- 💬 Issues: GitHub Issues 페이지

