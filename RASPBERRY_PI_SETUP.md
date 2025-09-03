# Raspberry Pi Fall Detection Setup Guide

## Prerequisites
- Raspberry Pi 4 (recommended) with Raspberry Pi OS installed
- Camera module or USB camera connected to the Pi
- Internet connection for Firebase integration
- Python 3.8 or higher

## Hardware Setup
1. **Connect Camera:**
   - For Raspberry Pi Camera Module: Enable camera in `raspi-config`
   - For USB Camera: Simply plug into USB port

2. **Enable Camera Interface:**
   ```bash
   sudo raspi-config
   # Navigate to Interface Options > Camera > Enable
   ```

## Software Installation

### 1. Update System
```bash
sudo apt update && sudo apt upgrade -y
```

### 2. Install System Dependencies
```bash
# Install required system packages
sudo apt install -y python3-pip python3-venv python3-dev
sudo apt install -y libcamera-apps
sudo apt install -y ffmpeg libsm6 libxext6 libgl1-mesa-glx
sudo apt install -y libjpeg-dev libtiff5-dev libpng-dev
sudo apt install -y libavcodec-dev libavformat-dev libswscale-dev libv4l-dev
sudo apt install -y libxvidcore-dev libx264-dev
sudo apt install -y libfontconfig1-dev libcairo2-dev
sudo apt install -y libgdk-pixbuf2.0-dev libpango1.0-dev
sudo apt install -y libgtk2.0-dev libgtk-3-dev
sudo apt install -y libatlas-base-dev libhdf5-dev libhdf5-serial-dev
sudo apt install -y libqtgui4 libqtwebkit4 libqt4-test python3-pyqt5

# Install audio dependencies for alarm
sudo apt install -y alsa-utils pulseaudio

# DO NOT install python3-opencv from apt (causes conflicts)
# We'll install it via pip instead
```

### 3. Create Python Virtual Environment
```bash
cd /home/pi
mkdir fall_detector
cd fall_detector
python3 -m venv fall_env
source fall_env/bin/activate
```

### 4. Install Python Dependencies (CRITICAL - Follow Exact Order)
```bash
pip install --upgrade pip

# Step 1: Install NumPy first with specific version (CRITICAL for compatibility)
pip install numpy==1.24.4

# Step 2: Install protobuf for MediaPipe compatibility
pip install protobuf==3.20.3

# Step 3: Install OpenCV
pip install opencv-python

# Step 4: Install PyTorch with compatible versions
pip install torch==2.1.0 torchvision==0.16.0

# Step 5: Install MediaPipe (after protobuf is fixed)
pip install mediapipe

# Step 6: Install Ultralytics (after NumPy and PyTorch are correct)
pip install ultralytics==8.0.196

# Step 7: Install Firebase support
pip install firebase-admin

# Step 8: Install audio support
pip install pygame

# Step 9: Install remaining dependencies
pip install Pillow psutil requests

# Verify installation
python3 -c "import numpy; print('NumPy:', numpy.__version__)"
python3 -c "import cv2; print('OpenCV:', cv2.__version__)"
python3 -c "from ultralytics import YOLO; print('✅ YOLO working')"
python3 -c "import mediapipe; print('✅ MediaPipe working')"
```

**⚠️ IMPORTANT: Do NOT use `pip install -r requirements_raspberry_pi.txt` as it may cause version conflicts. Follow the step-by-step installation above.**

## Firebase Setup

### 1. Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project
3. Enable Realtime Database
4. Set database rules to allow read/write (for testing):
   ```json
   {
     "rules": {
       ".read": true,
       ".write": true
     }
   }
   ```

### 2. Generate Service Account Key
1. Go to Project Settings > Service Accounts
2. Click "Generate new private key"
3. Download the JSON file
4. Rename it to `firebase-service-account-key.json`
5. Place it in your fall_detector directory

### 3. Update Firebase Configuration
Edit the `fall.py` file and update:
```python
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://YOUR-PROJECT-ID-default-rtdb.firebaseio.com/'
})
```
Replace `YOUR-PROJECT-ID` with your actual Firebase project ID.

## Running the Fall Detection System

### 1. Activate Virtual Environment
```bash
cd /home/pi/fall_detector
source fall_env/bin/activate
```

### 2. Run the System
```bash
python3 fall.py
```

### 3. Stop the System
Press 'q' in the OpenCV window or Ctrl+C in terminal

## Performance Optimization for Raspberry Pi

### 1. Increase GPU Memory Split
```bash
sudo raspi-config
# Advanced Options > Memory Split > Set to 128 or 256
```

### 2. Enable GPU Acceleration
Add to `/boot/config.txt`:
```
gpu_mem=128
dtoverlay=vc4-kms-v3d
```

### 3. Optimize Camera Settings
The code is already optimized with:
- Lower resolution (640x480)
- Reduced FPS (10 FPS)
- Frame skipping (every 3rd frame)
- Reduced buffer size

## Autostart on Boot (Optional)

### 1. Create Service File
```bash
sudo nano /etc/systemd/system/fall-detector.service
```

### 2. Add Service Configuration
```ini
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

[Install]
WantedBy=multi-user.target
```

### 3. Enable Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable fall-detector.service
sudo systemctl start fall-detector.service
```

## Troubleshooting

### NumPy Compatibility Issues
If you get "Numpy is not available" or similar errors:
```bash
# Uninstall and reinstall correct NumPy version
pip uninstall numpy -y
pip install numpy==1.24.4
```

### YOLO Model Loading Issues
If YOLO fails to load:
```bash
# Remove problematic model files and let them re-download
rm -f *.pt
python3 -c "from ultralytics import YOLO; YOLO('yolov8s.pt')"
```

### MediaPipe Protobuf Issues
If you get protobuf-related errors:
```bash
pip uninstall protobuf -y
pip install protobuf==3.20.3
```

### Complete Fresh Installation (if all else fails)
```bash
# Remove virtual environment and start fresh
rm -rf fall_env
python3 -m venv fall_env
source fall_env/bin/activate

# Follow the exact installation steps above
```

### Camera Issues
```bash
# Test camera
libcamera-hello --preview-window 0,0,640,480 --timeout 5000

# Check camera devices
ls /dev/video*
```

### Firebase Connection Issues
- Check internet connection
- Verify Firebase project URL
- Ensure service account key file is in correct location
- Check Firebase database rules

### Performance Issues
- Reduce camera resolution in `fall.py`
- Increase frame skip value
- Close unnecessary applications
- Monitor CPU usage with `htop`

## Firebase Data Structure
Falls are stored in Firebase with this structure:
```json
{
  "fall_detections": {
    "unique-id-1": {
      "timestamp": "2025-08-27 14:30:25",
      "location": "raspberry_pi_camera",
      "device_type": "raspberry_pi",
      "confidence": "high",
      "status": "detected"
    }
  }
}
```

## System Requirements
- **Minimum:** Raspberry Pi 3B+ with 1GB RAM
- **Recommended:** Raspberry Pi 4 with 4GB+ RAM
- **Storage:** 8GB+ SD card (Class 10 recommended)
- **Camera:** Any compatible USB camera or Pi Camera Module
