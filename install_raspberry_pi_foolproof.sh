#!/bin/bash

# Raspberry Pi Fall Detection System - Foolproof Installation Script
# This script ensures zero compatibility issues

echo "🍓 Raspberry Pi Fall Detection System - Compatibility-First Installation"
echo "==========================================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check command success
check_success() {
    if [ $? -eq 0 ]; then
        print_success "$1"
    else
        print_error "$1 failed!"
        exit 1
    fi
}

# Check if running on Raspberry Pi
print_step "Checking if running on Raspberry Pi..."
if grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    print_success "Confirmed: Running on Raspberry Pi"
else
    print_warning "Not detected as Raspberry Pi, continuing anyway..."
fi

# Update system
print_step "Updating system packages..."
sudo apt update && sudo apt upgrade -y
check_success "System update"

# Install system dependencies
print_step "Installing system dependencies..."
sudo apt install -y python3-pip python3-venv python3-dev
check_success "Python development tools"

sudo apt install -y libcamera-apps
check_success "Camera apps"

sudo apt install -y ffmpeg libsm6 libxext6 libgl1-mesa-glx
check_success "Media libraries"

sudo apt install -y libjpeg-dev libtiff5-dev libpng-dev
check_success "Image libraries"

sudo apt install -y libavcodec-dev libavformat-dev libswscale-dev libv4l-dev
check_success "Video libraries"

sudo apt install -y libxvidcore-dev libx264-dev
check_success "Video codecs"

sudo apt install -y libfontconfig1-dev libcairo2-dev
check_success "Font libraries"

sudo apt install -y libgdk-pixbuf2.0-dev libpango1.0-dev
check_success "Graphics libraries"

sudo apt install -y libgtk2.0-dev libgtk-3-dev
check_success "GTK libraries"

sudo apt install -y libatlas-base-dev libhdf5-dev libhdf5-serial-dev
check_success "Mathematical libraries"

sudo apt install -y alsa-utils pulseaudio
check_success "Audio libraries"

# Enable camera
print_step "Enabling camera interface..."
sudo raspi-config nonint do_camera 0
check_success "Camera interface enabled"

# Increase GPU memory
print_step "Configuring GPU memory..."
if ! grep -q "gpu_mem=128" /boot/config.txt; then
    echo "gpu_mem=128" | sudo tee -a /boot/config.txt
    print_success "GPU memory set to 128MB"
else
    print_success "GPU memory already configured"
fi

# Create project directory
PROJECT_DIR="/home/pi/fall_detector"
print_step "Creating project directory: $PROJECT_DIR"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR
check_success "Project directory created"

# Create virtual environment
print_step "Creating Python virtual environment..."
python3 -m venv fall_env
check_success "Virtual environment created"

print_step "Activating virtual environment..."
source fall_env/bin/activate
check_success "Virtual environment activated"

# Upgrade pip
print_step "Upgrading pip..."
pip install --upgrade pip
check_success "Pip upgraded"

print_step "Starting Python package installation (this will take several minutes)..."

# CRITICAL: Install in exact order to prevent compatibility issues
print_step "1/9 Installing NumPy (specific version for compatibility)..."
pip install numpy==1.24.4
check_success "NumPy 1.24.4 installed"

print_step "2/9 Installing protobuf (MediaPipe compatibility)..."
pip install protobuf==3.20.3
check_success "Protobuf 3.20.3 installed"

print_step "3/9 Installing OpenCV..."
pip install opencv-python
check_success "OpenCV installed"

print_step "4/9 Installing PyTorch (compatible versions)..."
pip install torch==2.1.0 torchvision==0.16.0
check_success "PyTorch installed"

print_step "5/9 Installing MediaPipe..."
pip install mediapipe
check_success "MediaPipe installed"

print_step "6/9 Installing Ultralytics YOLO..."
pip install ultralytics==8.0.196
check_success "Ultralytics installed"

print_step "7/9 Installing Firebase support..."
pip install firebase-admin
check_success "Firebase Admin installed"

print_step "8/9 Installing audio support..."
pip install pygame
check_success "Pygame installed"

print_step "9/9 Installing remaining dependencies..."
pip install Pillow psutil requests
check_success "Additional dependencies installed"

# Test installations
print_step "Testing critical installations..."

echo "Testing NumPy..."
python3 -c "import numpy; print('✅ NumPy version:', numpy.__version__)"
check_success "NumPy test"

echo "Testing OpenCV..."
python3 -c "import cv2; print('✅ OpenCV version:', cv2.__version__)"
check_success "OpenCV test"

echo "Testing MediaPipe..."
python3 -c "import mediapipe as mp; print('✅ MediaPipe working')" 2>/dev/null
check_success "MediaPipe test"

echo "Testing YOLO..."
python3 -c "from ultralytics import YOLO; print('✅ YOLO import successful')"
check_success "YOLO test"

echo "Testing PyTorch..."
python3 -c "import torch; print('✅ PyTorch version:', torch.__version__)"
check_success "PyTorch test"

echo "Testing Pygame..."
python3 -c "import pygame; print('✅ Pygame version:', pygame.version.ver)"
check_success "Pygame test"

echo "Testing Firebase..."
python3 -c "import firebase_admin; print('✅ Firebase Admin available')"
check_success "Firebase test"

# Create activation script
print_step "Creating activation script..."
cat > activate_fall_detector.sh << 'EOF'
#!/bin/bash
cd /home/pi/fall_detector
source fall_env/bin/activate
echo "🍓 Fall Detector environment activated!"
echo "📋 Available commands:"
echo "  python3 test_camera.py     - Test camera functionality"
echo "  python3 test_dependencies.py - Test all dependencies"
echo "  python3 fall.py           - Start fall detection system"
echo ""
echo "📊 System status:"
python3 -c "
import sys
print(f'Python: {sys.version.split()[0]}')
try:
    import numpy; print(f'NumPy: {numpy.__version__}')
except: print('NumPy: Not available')
try:
    import cv2; print(f'OpenCV: {cv2.__version__}')
except: print('OpenCV: Not available')
try:
    from ultralytics import YOLO; print('YOLO: Available')
except: print('YOLO: Not available')
try:
    import mediapipe; print('MediaPipe: Available')
except: print('MediaPipe: Not available')
"
EOF

chmod +x activate_fall_detector.sh
check_success "Activation script created"

# Create service file template
print_step "Creating systemd service template..."
cat > fall-detector.service << 'EOF'
[Unit]
Description=Fall Detection System
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/fall_detector
Environment=PATH=/home/pi/fall_detector/fall_env/bin
ExecStart=/home/pi/fall_detector/fall_env/bin/python /home/pi/fall_detector/fall.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
check_success "Service file template created"

echo ""
echo "==========================================================================="
print_success "✅ INSTALLATION COMPLETED SUCCESSFULLY!"
echo "==========================================================================="
print_success "📋 Installation Summary:"
echo "  ✅ System packages installed"
echo "  ✅ Python virtual environment created"
echo "  ✅ All Python packages installed with correct versions"
echo "  ✅ Camera interface enabled"
echo "  ✅ GPU memory configured"
echo "  ✅ All dependencies tested successfully"
echo ""
print_warning "⚠️  IMPORTANT NEXT STEPS:"
echo "1. Copy your fall detection files to: $PROJECT_DIR"
echo "2. Download Firebase service account key (if using Firebase)"
echo "3. REBOOT your Raspberry Pi: sudo reboot"
echo ""
print_warning "📝 After reboot:"
echo "1. Run: source /home/pi/fall_detector/activate_fall_detector.sh"
echo "2. Test camera: python3 test_camera.py"
echo "3. Test system: python3 test_dependencies.py"
echo "4. Start detection: python3 fall.py"
echo ""
print_warning "🔧 To enable auto-start on boot:"
echo "sudo cp fall-detector.service /etc/systemd/system/"
echo "sudo systemctl daemon-reload"
echo "sudo systemctl enable fall-detector.service"
echo ""
print_success "🎉 Your Raspberry Pi is ready for fall detection!"
echo "==========================================================================="
