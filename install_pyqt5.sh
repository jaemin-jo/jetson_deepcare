#!/bin/bash

# PyQt5 시스템 패키지 설치 스크립트
echo "=== PyQt5 시스템 패키지 설치 ==="
echo ""

# PyQt5 설치
sudo apt-get update
sudo apt-get install -y python3-pyqt5 python3-pyqt5.qtmultimedia

echo ""
echo "✅ PyQt5 설치 완료!"
echo ""
echo "확인:"
python3 -c "from PyQt5 import QtCore; print(f'✓ PyQt5 버전: {QtCore.QT_VERSION_STR}')"

