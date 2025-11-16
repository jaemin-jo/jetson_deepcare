# 🎤 DeepCare AI - 완전 음성 대화형 비서 가이드

## 🎯 목표: 실시간 얼굴 인식 + 음성 대화 AI

---

## 📋 필요한 것

### 하드웨어
- ✅ 카메라 (이미 작동 중)
- 🎤 **마이크** (USB 마이크 또는 내장 마이크)
- 🔊 **스피커** (음성 출력용)

### 소프트웨어
- ✅ Whisper (음성 인식 - 설치됨)
- ✅ pyttsx3 (음성 출력 - 설치됨)
- 🔧 **ffmpeg** (Whisper 의존성 - 설치 필요)
- 🤖 **OpenAI API** (고급 대화 - 선택사항)

---

## 🚀 빠른 시작 (3단계)

### 1단계: 완전 설정 실행

```bash
cd ~/deepcare_ai
./setup_voice_assistant.sh
```

이 스크립트가 자동으로:
- ✅ ffmpeg 설치
- ✅ 오디오 패키지 설치
- 🎤 마이크 테스트
- 🤖 OpenAI API 설정 (선택)

### 2단계: 완전 통합 모드 실행

```bash
./run_full_assistant.sh
```

### 3단계: 사용하기

```
> start          # 시스템 시작
> talk           # 음성 대화 시작
🎤 (5초간 말하기)
🤖 AI 응답 (음성으로)
```

---

## 🎨 실행 모드 3가지

### 모드 1: 완전 통합 (권장 ⭐)

**실행:**
```bash
./run_full_assistant.sh
```

**기능:**
- 🎥 실시간 얼굴 인식 (백그라운드)
- 🎤 음성 인식 (Whisper)
- 🤖 AI 대화 (GPT 또는 로컬)
- 🔊 음성 출력 (TTS)

**사용법:**
```
> start
> talk
(5초간 말하기)
```

---

### 모드 2: 화면 + 음성 분리

**터미널 1 (화면):**
```bash
./start_web_viewer.sh
```
→ 브라우저: `http://localhost:5000`

**터미널 2 (음성 대화):**
```bash
./run_with_whisper.sh
> start
> talk
```

**장점:**
- 화면과 음성을 독립적으로 제어
- 더 안정적

---

### 모드 3: 키보드 + 화면

**터미널 1 (화면):**
```bash
./start_web_viewer.sh
```

**터미널 2 (키보드 대화):**
```bash
./run_console.sh
> start
> talk
사용자 입력: 안녕하세요
```

**장점:**
- 마이크 없이 테스트 가능
- 가장 빠름

---

## 🎤 마이크 설정

### 마이크 확인

```bash
# 마이크 목록
arecord -l

# 마이크 테스트 (5초 녹음)
arecord -d 5 test.wav
aplay test.wav
```

### USB 마이크 추천

- **Blue Yeti** (고품질)
- **Logitech H390** (헤드셋)
- **일반 USB 마이크** (대부분 작동)

### 문제 해결

**마이크 안 잡힘:**
```bash
sudo apt-get install alsa-utils
alsamixer  # F6으로 마이크 선택, 볼륨 조절
```

**권한 오류:**
```bash
sudo usermod -a -G audio $USER
# 재로그인 필요
```

---

## 🤖 OpenAI API 설정 (선택사항)

### 왜 필요한가?

**로컬 모드 (기본):**
- ✅ 무료
- ✅ 오프라인 작동
- ⚠️ 단순한 대화 (규칙 기반)

**OpenAI GPT 모드:**
- ✅ 자연스러운 대화
- ✅ 상황 이해력
- ✅ 기억력
- ⚠️ API 비용 발생
- ⚠️ 인터넷 필요

### API 키 발급

1. https://platform.openai.com 접속
2. 회원가입 / 로그인
3. API Keys → Create new secret key
4. 키 복사 (sk-로 시작)

### 설정 방법

```bash
cd ~/deepcare_ai
cp .env.example .env
nano .env
```

`.env` 파일 수정:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### 실행

```bash
./run_full_assistant.sh  # 자동으로 GPT 감지
```

---

## 💬 대화 예시

### 일상 대화

```
> start
▶️  시스템 시작
🔊 "안녕하세요. 저는 딥케어 AI 비서입니다."

> talk
🎤 Recording for 5.0 seconds...

사용자: "안녕하세요"
✓ Transcription: 안녕하세요

🤖 딥케어: "안녕하세요! 오늘 기분은 어떠세요?"
🔊 (음성 출력)

> talk
사용자: "날씨가 좋네요"
🤖 딥케어: "날씨 정보를 확인해드리겠습니다. 오늘 외출 계획이 있으신가요?"
```

### 건강 체크

```
> talk
사용자: "머리가 좀 아파요"
🤖 딥케어: "건강이 걱정되시나요? 어디가 불편하신지 자세히 말씀해 주세요."
```

### 긴급 상황

```
> talk
사용자: "도와주세요!"
🤖 딥케어: "긴급 상황이 감지되었습니다! 즉시 보호자에게 연락하겠습니다."
⚠️ [자동 알림 전송]
```

---

## 🎯 완전 통합 시나리오

### 시나리오: 실제 노인 돌봄

**1. 시스템 시작**
```bash
# 터미널 1: 화면
./start_web_viewer.sh

# 터미널 2: 음성 비서
./run_full_assistant.sh
> start
```

**2. 실시간 모니터링**
- 웹 브라우저: 얼굴 인식 화면
- AI가 3초마다 장면 분석
- 이상 징후 자동 감지

**3. 음성 대화**
```
> talk
어르신: "오늘 기분이 좋네요"
딥케어: "다행이네요! 식사는 하셨나요?"

> talk
어르신: "네, 아침 먹었어요"
딥케어: "좋습니다. 물도 충분히 드세요."
```

**4. 자동 기록**
- 대화 내용 자동 저장
- 건강 패턴 분석
- 보호자 리포트 생성

---

## 🔧 고급 설정

### 1. 자동 음성 감지 (VAD)

지속적으로 음성을 감지하고 자동으로 대화:

```python
# speech/stt_whisper.py의 listen_with_vad() 사용
# 말을 시작하면 자동 녹음, 무음이면 자동 종료
```

### 2. 웨이크 워드

"헤이 딥케어" 같은 웨이크 워드로 활성화:

```bash
# 추후 구현 예정
# Porcupine 또는 Snowboy 사용
```

### 3. 다중 언어

```python
# 한국어 + 영어 동시 지원
recognizer = SpeechRecognizer(language="ko")  # 또는 "en"
```

---

## 📊 성능 최적화

### Jetson 최대 성능

```bash
sudo nvpmodel -m 0
sudo jetson_clocks
```

### Whisper 모델 선택

```python
# speech/stt_whisper.py
# 모델 크기: tiny < base < small < medium < large

# 빠름, 정확도 낮음
SpeechRecognizer(model_name="tiny")

# 균형 (권장)
SpeechRecognizer(model_name="base")

# 느림, 정확도 높음
SpeechRecognizer(model_name="small")
```

---

## 🐛 문제 해결

### "No such file or directory: 'ffmpeg'"

```bash
sudo apt-get install -y ffmpeg
```

### 마이크 인식 안됨

```bash
# 마이크 확인
arecord -l

# 권한 추가
sudo usermod -a -G audio $USER
# 재로그인
```

### 음성 출력 안됨

```bash
# 스피커 확인
aplay -l

# espeak 테스트
espeak "테스트"
```

### Whisper 느림

- 더 작은 모델 사용 (`tiny` 또는 `base`)
- Jetson 최대 성능 모드
- GPU 활용 확인

---

## 📱 실제 사용 팁

### 1. 24시간 모니터링

**자동 시작 설정:**
```bash
# systemd 서비스로 등록
# 부팅 시 자동 실행
```

### 2. 원격 모니터링

**스마트폰으로:**
```
http://[Jetson IP]:5000
```

**알림 받기:**
- 긴급 상황 시 문자/이메일
- (구현 예정)

### 3. 데이터 분석

**대화 기록 확인:**
```bash
ls -lh data/conversation_*.json
```

**건강 패턴 분석:**
- 대화 빈도
- 키워드 분석
- 이상 징후 감지

---

## 🎉 완성!

### 실행 체크리스트

- ✅ ffmpeg 설치됨
- ✅ 마이크 작동 확인
- ✅ 스피커 작동 확인
- ✅ OpenAI API 설정 (선택)
- ✅ 카메라 작동 확인

### 최종 실행

```bash
# 간단한 방법
./run_full_assistant.sh

# 또는 분리 실행
터미널 1: ./start_web_viewer.sh
터미널 2: ./run_with_whisper.sh
```

### 브라우저 접속

```
http://localhost:5000
```

---

## 🚀 다음 단계

1. ✅ **지금**: 음성 대화 테스트
2. 🔄 **향후**: DeepStream SDK 통합
3. 🤖 **향후**: LLaVA 실시간 분석
4. 📱 **향후**: 모바일 앱
5. ☁️ **향후**: 클라우드 연동

---

**DeepCare AI Team** 💚

실시간 얼굴 인식 + 음성 대화 = 완전한 AI 비서!

