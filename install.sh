#!/bin/bash

# DeepCare AI Installation Script
# For Jetson AGX Orin with Ubuntu 22.04

set -e

echo "================================================================"
echo "🏥 DeepCare AI Installation Script"
echo "   NVIDIA Jetson AGX Orin Developer Kit"
echo "================================================================"
echo ""

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 현재 디렉토리
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "📁 Project Directory: $PROJECT_DIR"
echo ""

# Python 버전 확인
echo "🐍 Checking Python version..."
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "   Python version: $PYTHON_VERSION"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed!${NC}"
    exit 1
fi

# 시스템 패키지 업데이트
echo ""
echo "📦 Updating system packages..."
sudo apt-get update

# 필수 시스템 패키지 설치
echo ""
echo "📦 Installing system dependencies..."

SYSTEM_PACKAGES=(
    "python3-pip"
    "python3-venv"
    "python3-dev"
    "v4l-utils"
    "fswebcam"
    "portaudio19-dev"
    "espeak"
    "espeak-data"
    "libportaudio2"
    "libasound2-dev"
)

for pkg in "${SYSTEM_PACKAGES[@]}"; do
    if dpkg -l | grep -q "^ii  $pkg"; then
        echo -e "   ${GREEN}✓${NC} $pkg (already installed)"
    else
        echo "   Installing $pkg..."
        sudo apt-get install -y "$pkg"
    fi
done

# 가상 환경 생성
echo ""
echo "🔧 Setting up Python virtual environment..."

if [ -d "venv" ]; then
    echo -e "   ${YELLOW}⚠${NC}  Virtual environment already exists"
    read -p "   Recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
        echo -e "   ${GREEN}✓${NC} Virtual environment recreated"
    fi
else
    python3 -m venv venv
    echo -e "   ${GREEN}✓${NC} Virtual environment created"
fi

# 가상 환경 활성화
source venv/bin/activate

# pip 업그레이드
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Python 패키지 설치
echo ""
echo "📚 Installing Python packages..."
pip install -r requirements.txt

# .env 파일 생성
echo ""
echo "⚙️  Setting up environment variables..."

if [ -f ".env" ]; then
    echo -e "   ${YELLOW}⚠${NC}  .env file already exists"
else
    cp .env.example .env
    echo -e "   ${GREEN}✓${NC} .env file created from template"
    echo -e "   ${YELLOW}⚠${NC}  Please edit .env file to set your API keys"
fi

# 데이터 디렉토리 생성
echo ""
echo "📁 Creating data directories..."
mkdir -p data/images
mkdir -p data/conversations
echo -e "   ${GREEN}✓${NC} Data directories created"

# 실행 권한 부여
echo ""
echo "🔐 Setting execute permissions..."
chmod +x app.py
chmod +x test_camera.py
echo -e "   ${GREEN}✓${NC} Execute permissions set"

# 카메라 확인
echo ""
echo "📹 Checking camera devices..."

if command -v v4l2-ctl &> /dev/null; then
    v4l2-ctl --list-devices 2>&1 | head -n 10
else
    echo -e "   ${YELLOW}⚠${NC}  v4l2-ctl not available"
fi

# 설치 완료
echo ""
echo "================================================================"
echo -e "${GREEN}✅ Installation completed successfully!${NC}"
echo "================================================================"
echo ""
echo "🎯 Next Steps:"
echo ""
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Edit .env file to set your API keys:"
echo "   nano .env"
echo ""
echo "3. Test camera:"
echo "   python3 test_camera.py"
echo ""
echo "4. Run the application:"
echo "   python3 app.py"
echo ""
echo "5. For help:"
echo "   python3 app.py --help"
echo ""
echo "================================================================"
echo "📖 Full documentation: README.md"
echo "================================================================"

