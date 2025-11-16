# 🎥 DeepCare AI - 화면 보기 가이드

## 3가지 방법으로 얼굴 인식 화면 보기

---

## 방법 1: 웹 브라우저 스트리밍 (권장 ⭐)

### 특징
- ✅ 가장 간단함
- ✅ 설치 필요 없음 (Flask만)
- ✅ 모든 기기에서 접속 가능
- ✅ 모던한 UI

### 실행

```bash
cd ~/deepcare_ai
./start_web_viewer.sh
```

### 접속

**방법 A: Jetson에서 직접**
```
http://localhost:5000
```

**방법 B: 같은 네트워크의 다른 PC/폰**
```
http://[Jetson IP]:5000
```

Jetson IP 확인:
```bash
hostname -I | awk '{print $1}'
```

예시: `http://192.168.1.100:5000`

### 화면 기능
- 🎥 실시간 비디오 스트리밍
- 🔍 얼굴 감지 박스 표시
- 👤 감지된 사람 수
- 📸 스냅샷 버튼
- 🔄 새로고침 버튼

### 종료
터미널에서 `Ctrl+C`

---

## 방법 2: VNC 원격 데스크톱

### 특징
- ✅ 전체 데스크톱 화면
- ✅ GUI 앱 모두 사용 가능
- ⚠️ 초기 설정 필요

### 설치

```bash
cd ~/deepcare_ai
./setup_vnc.sh
```

### VNC 서버 시작

```bash
# 터미널 1: VNC 서버 시작
x11vnc -usepw -forever -display :0
```

### VNC Viewer로 접속

**Windows/Mac/Linux:**
1. [RealVNC Viewer](https://www.realvnc.com/download/viewer/) 다운로드
2. 설치 및 실행
3. 주소 입력: `[Jetson IP]:5900`
4. 비밀번호 입력

**예시:** `192.168.1.100:5900`

### DeepCare AI GUI 실행

VNC로 접속한 후:
```bash
cd ~/deepcare_ai
source venv/bin/activate
python3 app.py  # GUI 모드
```

---

## 방법 3: 로컬 디스플레이 (모니터 직접 연결)

### 특징
- ✅ 가장 빠름
- ✅ 지연 없음
- ⚠️ 모니터 필요

### 실행

**터미널에서:**
```bash
cd ~/deepcare_ai
source venv/bin/activate

# GUI 모드
python3 app.py

# 또는 간단한 얼굴 감지 테스트
python3 -m vision.deepstream_face
```

**GUI 창이 표시됨:**
- 실시간 비디오
- 얼굴 감지 박스
- 컨트롤 버튼

---

## 📊 방법 비교

| 방법 | 설정 난이도 | 성능 | 접근성 | 추천 |
|------|------------|------|--------|------|
| **웹 브라우저** | ⭐ 쉬움 | ⭐⭐⭐ 좋음 | ⭐⭐⭐ 어디서나 | ✅ SSH 환경 |
| **VNC** | ⭐⭐ 보통 | ⭐⭐ 보통 | ⭐⭐ 원격만 | 🔧 전체 GUI 필요 시 |
| **로컬** | ⭐⭐⭐ 쉬움 | ⭐⭐⭐ 최고 | ⭐ 현장만 | 🖥️ 모니터 있을 때 |

---

## 🎯 상황별 추천

### SSH로 원격 접속 중
→ **웹 브라우저 방식** 사용
```bash
./start_web_viewer.sh
```

### 전체 Jetson GUI 필요
→ **VNC** 사용
```bash
./setup_vnc.sh
```

### Jetson에 모니터 연결됨
→ **로컬 디스플레이** 사용
```bash
python3 app.py
```

---

## 🔧 문제 해결

### 웹 브라우저: 접속 안됨
```bash
# 방화벽 확인
sudo ufw status

# 포트 5000 열기
sudo ufw allow 5000

# Flask 재설치
pip install --force-reinstall flask
```

### VNC: 검은 화면
```bash
# X 서버 확인
echo $DISPLAY  # :0 또는 :1 이어야 함

# VNC 재시작
killall x11vnc
x11vnc -usepw -forever -display :0
```

### 로컬: GUI 창 안 열림
```bash
# PyQt5 설치 확인
sudo apt-get install python3-pyqt5

# 또는 웹 브라우저 방식 사용
./start_web_viewer.sh
```

---

## 💡 팁

### 1. 웹 브라우저 방식 + 대화 동시 사용

**터미널 1: 웹 뷰어**
```bash
./start_web_viewer.sh
```

**터미널 2: 콘솔 앱**
```bash
./run_console.sh
```

→ 브라우저로 화면 보면서 터미널로 대화!

### 2. 녹화하기

**웹 스트림 녹화 (Chrome):**
1. F12 (개발자 도구)
2. Network 탭
3. 비디오 스트림 우클릭 → Save

**화면 캡처:**
- 브라우저: 스크린샷 도구
- VNC: VNC Viewer 내장 캡처 기능

### 3. 모바일에서 보기

스마트폰 브라우저에서:
```
http://[Jetson IP]:5000
```

→ 실시간 모니터링 가능!

---

## 🚀 빠른 시작

### 지금 바로 화면 보기:

```bash
cd ~/deepcare_ai
./start_web_viewer.sh
```

그리고 브라우저에서:
```
http://localhost:5000
```

**끝!** 😊

---

## 📞 추가 도움

- 전체 문서: `README.md`
- 사용 가이드: `USAGE_GUIDE.md`
- 문제 해결: `TROUBLESHOOTING.md`

---

**DeepCare AI Team** 💚

