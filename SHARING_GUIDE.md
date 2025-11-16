# 🌐 DeepCare AI 공유 가이드

## 📱 같은 네트워크 내 공유 (로컬 네트워크)

### 방법 1: 자동 감지된 IP 사용
프로그램 실행 시 자동으로 IP 주소가 표시됩니다:
```
🌍 네트워크 공유 (같은 WiFi/네트워크 내):
   http://172.27.37.219:5000
```

### 사용 방법:
1. **Jetson과 같은 WiFi에 연결된 기기에서:**
   - 스마트폰/태블릿: 브라우저에서 `http://172.27.37.219:5000` 접속
   - 다른 PC: 브라우저에서 `http://172.27.37.219:5000` 접속

2. **주의사항:**
   - 같은 WiFi/네트워크에 연결되어 있어야 합니다
   - 방화벽이 5000 포트를 막지 않아야 합니다

---

## 🌍 인터넷을 통한 공유 (외부 접근)

### 방법 1: ngrok 사용 (추천)

#### 1단계: ngrok 설치
```bash
cd /home/jaemin/deepcare_ai
chmod +x setup_ngrok.sh
./setup_ngrok.sh
```

#### 2단계: ngrok 인증 (무료 계정)
1. https://dashboard.ngrok.com/signup 에서 가입
2. 대시보드에서 인증 토큰 복사
3. 터미널에서 실행:
```bash
ngrok config add-authtoken YOUR_TOKEN
```

#### 3단계: DeepCare AI 실행
```bash
cd /home/jaemin/deepcare_ai
./start_realtime_voice.sh
```

#### 4단계: ngrok 터널 생성 (새 터미널)
```bash
ngrok http 5000
```

#### 5단계: 공유 링크 복사
ngrok이 다음과 같은 링크를 생성합니다:
```
Forwarding  https://xxxx-xxxx-xxxx.ngrok.io -> http://localhost:5000
```

이 링크를 **어디서든 접속 가능**합니다! 🌍

---

### 방법 2: 포트 포워딩 (라우터 설정)

1. **라우터 관리 페이지 접속** (보통 `192.168.1.1` 또는 `192.168.0.1`)
2. **포트 포워딩 설정:**
   - 외부 포트: `5000` (또는 원하는 포트)
   - 내부 IP: Jetson의 IP 주소 (예: `172.27.37.219`)
   - 내부 포트: `5000`
3. **공인 IP 확인:**
   ```bash
   curl ifconfig.me
   ```
4. **공유 링크:**
   ```
   http://YOUR_PUBLIC_IP:5000
   ```

---

## 🔒 보안 주의사항

⚠️ **중요:**
- 인터넷 공유 시 **누구나 접속 가능**합니다
- 프로덕션 환경에서는 **인증 시스템** 추가 권장
- ngrok 무료 버전은 **세션당 2시간** 제한이 있습니다

---

## 🚀 빠른 시작

### 같은 네트워크 내 공유:
```bash
# 1. DeepCare AI 실행
cd /home/jaemin/deepcare_ai
./start_realtime_voice.sh

# 2. 표시된 IP 주소를 다른 기기에서 접속
# 예: http://172.27.37.219:5000
```

### 인터넷 공유 (ngrok):
```bash
# 1. DeepCare AI 실행
cd /home/jaemin/deepcare_ai
./start_realtime_voice.sh

# 2. 새 터미널에서 ngrok 실행
ngrok http 5000

# 3. 생성된 링크 공유 (예: https://xxxx.ngrok.io)
```

---

## 📞 문제 해결

### "연결할 수 없음" 오류:
- 같은 네트워크에 연결되어 있는지 확인
- 방화벽 설정 확인: `sudo ufw allow 5000`
- Jetson IP 주소가 변경되지 않았는지 확인

### ngrok 오류:
- 인증 토큰이 올바른지 확인
- ngrok이 최신 버전인지 확인: `ngrok update`

