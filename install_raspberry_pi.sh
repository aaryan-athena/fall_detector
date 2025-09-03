#!/bin/bash

# Raspberry Pi Fall Detection System Installation Script
# Run this script on your Raspberry Pi to set up the fall detection system

echo "🍓 Raspberry Pi Fall Detection System Setup"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running on Raspberry Pi
print_status "Checking if running on Raspberry Pi..."
if ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    print_warning "This script is designed for Raspberry Pi. Continuing anyway..."
fi

# Update system
print_status "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install system dependencies
print_status "Installing system dependencies..."
sudo apt install -y python3-pip python3-venv python3-dev
sudo apt install -y libcamera-apps
sudo apt install -y ffmpeg libsm6 libxext6 libgl1-mesa-glx
sudo apt install -y alsa-utils pulseaudio
sudo apt install -y libatlas-base-dev libhdf5-dev libhdf5-serial-dev
sudo apt install -y libjpeg-dev libtiff5-dev libpng-dev
sudo apt install -y libavcodec-dev libavformat-dev libswscale-dev libv4l-dev
sudo apt install -y libxvidcore-dev libx264-dev
sudo apt install -y libfontconfig1-dev libcairo2-dev
sudo apt install -y libgdk-pixbuf2.0-dev libpango1.0-dev
sudo apt install -y libgtk2.0-dev libgtk-3-dev
sudo apt install -y libqtgui4 libqtwebkit4 libqt4-test python3-pyqt5

# Enable camera
print_status "Enabling camera interface..."
sudo raspi-config nonint do_camera 0

# Increase GPU memory
print_status "Configuring GPU memory..."
if ! grep -q "gpu_mem=128" /boot/config.txt; then
    echo "gpu_mem=128" | sudo tee -a /boot/config.txt
fi

# Create project directory
PROJECT_DIR="/home/pi/fall_detector"
print_status "Creating project directory: $PROJECT_DIR"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# Create virtual environment
print_status "Creating Python virtual environment..."
python3 -m venv fall_env
source fall_env/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install Python packages optimized for Raspberry Pi
print_status "Installing Python packages (this may take a while)..."

# Install OpenCV for Raspberry Pi
pip install opencv-python==4.8.1.78

# Install other ML packages
pip install numpy==1.24.3
pip install ultralytics==8.0.200

# Install MediaPipe (might take longer on Pi)
print_status "Installing MediaPipe (this may take several minutes)..."
pip install mediapipe==0.10.7

# Install Firebase
pip install firebase-admin==6.2.0

# Install audio support
pip install playsound==1.3.0

# Install additional dependencies
pip install Pillow==10.0.1

print_status "Installation completed!"
print_status "Virtual environment created at: $PROJECT_DIR/fall_env"

# Create activation script
cat > activate_fall_detector.sh << 'EOF'
#!/bin/bash
cd /home/pi/fall_detector
source fall_env/bin/activate
echo "Fall Detector environment activated!"
echo "Run 'python3 test_camera.py' to test your camera"
echo "Run 'python3 test_firebase.py' to test Firebase connection"
echo "Run 'python3 fall.py' to start fall detection"
EOF

chmod +x activate_fall_detector.sh

echo ""
echo "=========================================="
print_status "Installation Summary:"
echo "✅ System packages installed"
echo "✅ Python virtual environment created"
echo "✅ Required Python packages installed"
echo "✅ Camera interface enabled"
echo "✅ GPU memory configured"
echo ""
print_warning "Next steps:"
echo "1. Copy your fall detection files to: $PROJECT_DIR"
echo "2. Download Firebase service account key (if using Firebase)"
echo "3. Run: source activate_fall_detector.sh"
echo "4. Test camera: python3 test_camera.py"
echo "5. Test Firebase: python3 test_firebase.py"
echo "6. Run fall detection: python3 fall.py"
echo ""
print_warning "Please reboot your Raspberry Pi for camera settings to take effect:"
echo "sudo reboot"
echo "=========================================="
