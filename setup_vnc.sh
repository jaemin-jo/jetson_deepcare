#!/bin/bash

# VNC 서버 설치 및 설정 스크립트

echo "🖥️  VNC 서버 설치 중..."
echo ""

# VNC 서버 설치
sudo apt-get update
sudo apt-get install -y x11vnc

# VNC 비밀번호 설정
echo ""
echo "🔒 VNC 비밀번호 설정:"
x11vnc -storepasswd

echo ""
echo "✅ VNC 서버 설치 완료!"
echo ""
echo "📝 VNC 서버 시작 방법:"
echo ""
echo "1. VNC 서버 시작:"
echo "   x11vnc -usepw -forever -display :0"
echo ""
echo "2. VNC Viewer로 접속:"
echo "   주소: [Jetson IP]:5900"
echo "   비밀번호: 위에서 설정한 비밀번호"
echo ""
echo "💡 추천 VNC 클라이언트:"
echo "   - RealVNC Viewer (Windows/Mac/Linux)"
echo "   - TightVNC (Windows)"
echo "   - Remmina (Linux)"
echo ""

