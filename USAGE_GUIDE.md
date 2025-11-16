# 🎯 DeepCare AI - 사용 가이드

## 💬 대화 모드 사용법

### 1️⃣ 키보드 텍스트 입력 (기본)

**실행 방법:**
```bash
cd ~/deepcare_ai
./run_console.sh
```

**사용법:**
```
> start          # 시스템 시작
> talk           # 대화 모드 진입
사용자 입력: 안녕하세요
딥케어: 안녕하세요! 오늘 기분은 어떠세요?

> stop           # 시스템 정지
> exit           # 종료
```

### 2️⃣ 음성 인식 모드 (Whisper)

**실행 방법:**
```bash
cd ~/deepcare_ai
./run_with_whisper.sh
```

**사용법:**
```
> start          # 시스템 시작
> talk           # 음성 입력 모드
🎤 Recording for 5 seconds...
(5초간 말하기)
✓ Recording completed
🔄 Transcribing audio...
✓ Transcription: 안녕하세요
딥케어: 안녕하세요! 오늘 기분은 어떠세요?
```

## 🎮 명령어 목록

### 시스템 제어
- `start` - 카메라 모니터링 및 AI 시스템 시작
- `stop` - 시스템 일시 정지
- `exit` - 프로그램 종료

### 대화 모드
- `talk` - 대화 모드 진입
  - **키보드 모드**: 텍스트 입력
  - **Whisper 모드**: 5초간 음성 녹음

### 테스트
- `test` - 카메라 테스트 (10초)

## 📊 실행 모드 비교

| 모드 | 실행 명령 | 입력 방식 | 속도 | 사용 케이스 |
|------|----------|----------|------|------------|
| **기본** | `./run_console.sh` | 키보드 | 빠름 | SSH 환경, 개발 테스트 |
| **Whisper** | `./run_with_whisper.sh` | 음성 | 느림 | 실제 음성 대화 테스트 |
| **OpenAI** | `python3 app.py --no-gui --openai` | 키보드 | 보통 | 고급 대화 AI |
| **전체** | `python3 app.py --no-gui --whisper --openai` | 음성 | 느림 | 완전 기능 |

## 🎤 Whisper 음성 인식 사용 시 주의사항

### 1. 마이크 설정 확인
```bash
# 마이크 장치 확인
arecord -l

# 마이크 테스트 (5초 녹음)
arecord -d 5 test.wav
aplay test.wav
```

### 2. Whisper 모델 로드 시간
- **첫 실행**: 모델 다운로드 및 로드 (1-2분)
- **이후 실행**: 캐시에서 로드 (10-20초)

### 3. 녹음 팁
- 🎤 마이크에 가까이 말하기
- 🔇 조용한 환경
- ⏱️ 5초 안에 명확하게 말하기
- 🇰🇷 한국어 또는 영어 사용

## 💡 대화 예시

### 일상 대화
```
사용자: 안녕하세요
딥케어: 안녕하세요! 오늘 기분은 어떠세요?

사용자: 오늘 날씨가 좋네요
딥케어: 날씨 정보를 확인해드리겠습니다. 오늘 외출 계획이 있으신가요?

사용자: 점심 먹었어요
딥케어: 식사는 잘 하셨나요? 규칙적인 식사가 건강에 중요합니다.
```

### 긴급 상황
```
사용자: 도와주세요
딥케어: 긴급 상황이 감지되었습니다! 즉시 보호자에게 연락하겠습니다. 괜찮으세요?

사용자: 머리가 아파요
딥케어: 건강이 걱정되시나요? 어디가 불편하신지 자세히 말씀해 주세요.
```

## 🔧 OpenAI API 사용 (고급 대화)

### 1. API 키 설정
```bash
cd ~/deepcare_ai
cp .env.example .env
nano .env
```

`.env` 파일 내용:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. OpenAI 모드로 실행
```bash
source venv/bin/activate
python3 app.py --no-gui --openai
```

### 3. 전체 기능 (Whisper + OpenAI)
```bash
python3 app.py --no-gui --whisper --openai
```

## 📹 카메라 모니터링

시스템이 `start` 상태일 때:

### 자동 기능
- ✅ 실시간 얼굴 감지
- ✅ 사람 수 카운트
- ✅ 3초마다 장면 분석
- ✅ 위험 상황 자동 감지

### 스냅샷 저장
- 대화 중 자동으로 스냅샷이 `data/images/` 에 저장됨
- 파일명: `snapshot_YYYYMMDD_HHMMSS.jpg`

## 🚨 긴급 상황 감지

다음 키워드 감지 시 자동 알림:
- "도와주세요", "도와줘"
- "아파요", "아파"
- "살려주세요"
- "help", "pain", "hurt"

## 📊 대화 기록

### 자동 저장
프로그램 종료 시 대화 기록이 자동 저장됨:
```
data/conversation_YYYYMMDD_HHMMSS.json
```

### 내용
- 사용자 입력
- AI 응답
- 타임스탬프
- 장면 정보 (사람 수, 위험도)

## 🎯 사용 시나리오

### 시나리오 1: 빠른 테스트 (키보드)
```bash
./run_console.sh
> start
> talk
사용자 입력: 안녕하세요
> exit
```

### 시나리오 2: 음성 대화 테스트
```bash
./run_with_whisper.sh
> start
> talk
🎤 (5초간 말하기)
> exit
```

### 시나리오 3: 카메라만 테스트
```bash
./run_console.sh
> test
(10초간 카메라 테스트)
> exit
```

## ⚙️ 성능 최적화

### Jetson 최대 성능 모드
```bash
# 실행 전에
sudo nvpmodel -m 0
sudo jetson_clocks

# 그 다음 DeepCare AI 실행
./run_console.sh
```

### 리소스 모니터링
```bash
# 터미널 1: DeepCare AI 실행
./run_console.sh

# 터미널 2: 모니터링
tegrastats
```

## 🐛 문제 해결

### "No audio captured" 오류
```bash
# 마이크 권한 확인
sudo usermod -a -G audio $USER
# 재로그인 필요
```

### Whisper 모델 로드 실패
```bash
# ffmpeg 설치
sudo apt-get install -y ffmpeg

# Whisper 재설치
pip install --force-reinstall openai-whisper
```

### TTS 음성이 안 들림
```bash
# espeak 확인
espeak "테스트"

# 재설치
sudo apt-get install --reinstall espeak espeak-data
```

## 📞 도움말

- **전체 문서**: `README.md`
- **설치 완료**: `INSTALLATION_COMPLETE.md`
- **문제 해결**: `TROUBLESHOOTING.md`
- **프로젝트 요약**: `PROJECT_SUMMARY.md`

## 💡 팁

1. **첫 사용**: 키보드 모드로 시작 (`./run_console.sh`)
2. **테스트 완료 후**: Whisper 모드 시도
3. **실제 배포**: OpenAI API 연동
4. **성능 중요**: 기본 모드가 가장 빠름

---

**DeepCare AI Team** 💚

