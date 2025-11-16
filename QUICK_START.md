# 🚀 DeepCare AI - 빠른 시작 가이드

## 5분 만에 시작하기

### 1단계: 설치 (약 2-3분)

```bash
cd ~/deepcare_ai
./install.sh
```

### 2단계: 환경 활성화

```bash
source venv/bin/activate
```

### 3단계: 카메라 테스트 (선택사항)

```bash
python3 test_camera.py
```

### 4단계: 애플리케이션 실행

#### GUI 모드 (권장)
```bash
python3 app.py
```

#### 콘솔 모드 (GUI 없이)
```bash
python3 app.py --no-gui
```

## 💡 주요 기능 사용법

### 1. 실시간 모니터링
- GUI에서 "시작" 버튼 클릭
- 카메라 영상과 감지 결과를 실시간으로 확인

### 2. 음성/텍스트 대화
- GUI: "음성 입력" 버튼 클릭
- 콘솔: `talk` 명령어 입력 후 대화

### 3. 스냅샷 저장
- GUI: "스냅샷" 버튼 클릭
- 이미지는 `data/images/` 에 저장됨

## 🔧 문제 해결

### 카메라가 인식되지 않을 때

```bash
# 카메라 장치 확인
v4l2-ctl --list-devices

# 권한 확인
ls -l /dev/video*

# 사용자를 video 그룹에 추가
sudo usermod -a -G video $USER
# 재로그인 필요
```

### GUI가 실행되지 않을 때

```bash
# PyQt5 재설치
pip install --force-reinstall PyQt5

# 또는 콘솔 모드로 실행
python3 app.py --no-gui
```

### 음성 인식 오류

```bash
# 마이크 확인
arecord -l

# PortAudio 재설치
sudo apt-get install --reinstall portaudio19-dev
pip install --force-reinstall pyaudio
```

## 📝 기본 명령어 (콘솔 모드)

```
start    - 시스템 시작
stop     - 시스템 정지
talk     - 대화 모드
test     - 카메라 테스트
exit     - 종료
```

## 🎯 다음 단계

1. **API 설정**: `.env` 파일에서 OpenAI API 키 설정
2. **고급 기능**: `README.md`에서 전체 문서 확인
3. **성능 최적화**: Jetson을 최대 성능 모드로 설정

```bash
sudo nvpmodel -m 0
sudo jetson_clocks
```

## 📞 도움이 필요하세요?

- 전체 문서: `README.md`
- 문제 보고: GitHub Issues
- 이메일: support@deepcare-ai.example.com

---
**Happy Coding! 💚**

