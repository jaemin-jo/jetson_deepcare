# 🏥 DeepCare AI - 실시간 노인 돌봄 AI 비서

> NVIDIA Jetson AGX Orin에서 실행되는 실시간 노인 돌봄 AI 시스템

## 📋 프로젝트 개요

DeepCare AI는 고령자의 안전과 건강을 모니터링하는 지능형 AI 비서입니다. 카메라를 통한 실시간 영상 분석, 음성 대화, 그리고 이상 징후 감지 기능을 제공합니다.

### 주요 기능

1. **실시간 얼굴/사람 감지**: OpenCV 및 DeepStream을 활용한 실시간 감지
2. **장면 분석**: LLaVA/NanoVLM 멀티모달 모델을 통한 상황 이해
3. **음성 대화**: Whisper STT + GPT/Llama + TTS를 통한 자연스러운 대화
4. **건강 모니터링**: 음성/행동 패턴을 통한 치매/파킨슨병 조기 징후 감지
5. **직관적인 GUI**: PyQt5 기반 실시간 모니터링 인터페이스

## 🖥️ 하드웨어 요구사항

- **디바이스**: NVIDIA Jetson AGX Orin Developer Kit (64GB)
- **OS**: Ubuntu 22.04 (L4T R36.4.4)
- **JetPack**: 6.2.1
- **CUDA**: 12.6
- **카메라**: Logitech C270 USB 웹캠 (또는 호환 UVC 장치)

## 📦 소프트웨어 스택

- **Vision**: OpenCV, DeepStream SDK
- **Multimodal AI**: LLaVA, NanoVLM
- **Speech**: OpenAI Whisper (STT), pyttsx3 (TTS)
- **LLM**: GPT API 또는 로컬 Llama
- **GUI**: PyQt5
- **Python**: 3.10

## 🚀 설치 방법

### 1. 저장소 클론 (이미 완료됨)

```bash
cd ~/deepcare_ai
```

### 2. 가상 환경 생성 및 활성화

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 의존성 패키지 설치

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. 환경 변수 설정

```bash
cp .env.example .env
nano .env  # OpenAI API 키 등 설정
```

### 5. 시스템 패키지 설치 (선택사항)

```bash
# v4l2-utils (카메라 유틸리티)
sudo apt-get update
sudo apt-get install -y v4l2-utils

# PortAudio (PyAudio 의존성)
sudo apt-get install -y portaudio19-dev

# espeak (TTS 의존성)
sudo apt-get install -y espeak espeak-data
```

## 🧪 테스트

### 카메라 테스트

```bash
python3 test_camera.py
```

### 모듈별 테스트

```bash
# 얼굴 감지 테스트
python3 -m vision.deepstream_face

# 장면 분석 테스트
python3 -m vision.llava_infer

# 음성 인식 테스트 (Whisper 필요)
python3 -m speech.stt_whisper

# TTS 테스트
python3 -m speech.tts_speak

# 대화 브레인 테스트
python3 -m brain.llm_brain

# GUI 테스트
python3 -m gui.qt_ui
```

## 🎮 실행 방법

### GUI 모드 (권장)

```bash
python3 app.py
```

### 콘솔 모드

```bash
python3 app.py --no-gui
```

### Whisper STT 사용

```bash
python3 app.py --whisper
```

### OpenAI API 사용

```bash
python3 app.py --openai
```

### 전체 옵션

```bash
python3 app.py --help
```

## 📁 프로젝트 구조

```
deepcare_ai/
├── app.py                      # 메인 애플리케이션
├── test_camera.py              # 카메라 테스트 스크립트
├── requirements.txt            # Python 의존성
├── .env.example                # 환경 변수 템플릿
├── README.md                   # 프로젝트 문서
│
├── vision/                     # 비전 모듈
│   ├── __init__.py
│   ├── deepstream_face.py     # 얼굴/사람 감지
│   └── llava_infer.py         # 장면 분석 (LLaVA)
│
├── speech/                     # 음성 모듈
│   ├── __init__.py
│   ├── stt_whisper.py         # 음성 인식 (Whisper)
│   └── tts_speak.py           # 음성 합성 (pyttsx3)
│
├── brain/                      # AI 브레인 모듈
│   ├── __init__.py
│   └── llm_brain.py           # 대화 및 분석 (GPT/Llama)
│
├── gui/                        # GUI 모듈
│   ├── __init__.py
│   └── qt_ui.py               # PyQt5 인터페이스
│
└── data/                       # 데이터 저장소
    ├── images/                # 스냅샷 저장
    └── conversations/         # 대화 기록 (JSON)
```

## 🔧 주요 명령어

### 카메라 확인

```bash
# v4l2로 카메라 장치 확인
v4l2-ctl --list-devices

# 카메라 기능 확인
v4l2-ctl -d /dev/video0 --all

# 테스트 이미지 캡처
fswebcam test.jpg
```

### LLaVA 실행 (jetson-containers)

```bash
cd ~/jetson-containers

# LLaVA 모델 다운로드 및 실행
jetson-containers run --workdir=/opt/llama.cpp/bin \
  $(autotag llama_cpp:gguf) \
  /bin/bash -c './llava-cli \
    --model $(huggingface-downloader mys/ggml_llava-v1.5-13b/ggml-model-q4_k.gguf) \
    --mmproj $(huggingface-downloader mys/ggml_llava-v1.5-13b/mmproj-model-f16.gguf) \
    --n-gpu-layers 999 \
    --image /data/images/test.jpg'
```

## 🎯 사용 시나리오

### 1. 기본 모니터링

1. 애플리케이션 실행: `python3 app.py`
2. "시작" 버튼 클릭
3. 실시간 영상과 감지 결과 확인
4. 이상 징후 발생 시 자동 알림

### 2. 대화 모드

1. "음성 입력" 버튼 클릭 (또는 콘솔에서 텍스트 입력)
2. 질문 또는 대화 입력
3. AI 비서의 응답 확인
4. 대화 기록은 자동 저장됨

### 3. 긴급 상황 대응

- "도와주세요", "아파요" 등 긴급 단어 감지 시 자동 알림
- 보호자에게 알림 전송 (구현 예정)
- 응급 서비스 연결 (구현 예정)

## 📊 성능 최적화

### Jetson AGX Orin 최적화 팁

```bash
# 최대 성능 모드
sudo nvpmodel -m 0
sudo jetson_clocks

# GPU 사용률 모니터링
tegrastats

# 프로세스별 리소스 확인
htop
```

## 🔮 향후 개발 계획

### Phase 1 (현재)
- [x] 기본 얼굴 감지 (OpenCV)
- [x] 간단한 장면 분석
- [x] 음성 대화 (Whisper + TTS)
- [x] PyQt5 GUI

### Phase 2 (진행 예정)
- [ ] DeepStream SDK 통합
- [ ] LLaVA/NanoVLM 실시간 통합
- [ ] 건강 패턴 분석 고도화
- [ ] 클라우드 연동 (알림, 데이터 저장)

### Phase 3 (장기)
- [ ] 치매/파킨슨 조기 진단 모델
- [ ] 다중 카메라 지원
- [ ] 모바일 앱 연동
- [ ] 의료 기관 연계 시스템

## 🤝 기여 방법

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.

## 👥 개발팀

- DeepCare AI Team
- Contact: [your-email@example.com]

## 🙏 감사의 말

- NVIDIA Jetson 커뮤니티
- OpenAI Whisper 팀
- LLaVA 개발팀
- 모든 오픈소스 기여자들

## 📞 지원 및 문의

- Issue Tracker: GitHub Issues
- Email: support@deepcare-ai.example.com
- Documentation: [Wiki](https://github.com/your-repo/wiki)

---

**DeepCare AI** - 기술로 만드는 따뜻한 돌봄 💚

