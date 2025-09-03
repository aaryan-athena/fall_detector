# 🍓 Raspberry Pi Fall Detection System

A real-time fall detection system designed for Raspberry Pi with camera integration and Firebase cloud storage.

## 🌟 Features

- **Real-time Fall Detection**: Uses computer vision and pose estimation to detect falls
- **Raspberry Pi Optimized**: Optimized performance for Raspberry Pi hardware
- **Firebase Integration**: Automatically saves fall timestamps to Firebase Realtime Database
- **Multiple Detection Methods**: 
  - Pose angle analysis
  - Depth estimation
  - Bounding box aspect ratio
  - Missing body parts detection
- **Audio Alerts**: Plays alarm sound when fall is detected
- **Live Camera Feed**: Real-time video display with detection overlay

## 📋 Requirements

### Hardware
- Raspberry Pi 4 (recommended) or Pi 3B+
- Raspberry Pi Camera Module or USB camera
- MicroSD card (16GB+ recommended, Class 10)
- Speakers or headphones for audio alerts

### Software
- Raspberry Pi OS (Bullseye or newer)
- Python 3.8+
- Internet connection (for Firebase)

## 🚀 Quick Start

### 1. Automated Installation (Recommended)
```bash
# Copy installation script to your Raspberry Pi
chmod +x install_raspberry_pi.sh
./install_raspberry_pi.sh

# Reboot after installation
sudo reboot
```

### 2. Manual Installation
Follow the detailed instructions in `RASPBERRY_PI_SETUP.md`

### 3. Copy Project Files
Copy all project files to `/home/pi/fall_detector/`:
- `fall.py` - Main fall detection script
- `test_camera.py` - Camera test utility
- `test_firebase.py` - Firebase test utility
- `requirements_raspberry_pi.txt` - Python dependencies
- `yolov8s.pt` - YOLO model file
- `test_audio.mp3` - Alarm sound file

### 4. Setup Firebase (Optional)
1. Create a Firebase project at [Firebase Console](https://console.firebase.google.com/)
2. Enable Realtime Database
3. Download service account key as `firebase-service-account-key.json`
4. Update database URL in `fall.py`

### 5. Test System
```bash
cd /home/pi/fall_detector
source fall_env/bin/activate

# Test camera
python3 test_camera.py

# Test Firebase (if configured)
python3 test_firebase.py

# Run fall detection
python3 fall.py
```

## 📁 Project Structure

```
fall_detector/
├── fall.py                              # Main fall detection script
├── test_camera.py                       # Camera testing utility
├── test_firebase.py                     # Firebase testing utility
├── install_raspberry_pi.sh              # Automated installation script
├── requirements_raspberry_pi.txt        # Python dependencies
├── RASPBERRY_PI_SETUP.md               # Detailed setup guide
├── firebase-service-account-key.json   # Firebase credentials (you provide)
├── yolov8s.pt                          # YOLO model weights
└── test_audio.mp3                      # Alarm sound file
```

## 🔧 Configuration

### Camera Settings (in fall.py)
```python
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Resolution width
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Resolution height
cap.set(cv2.CAP_PROP_FPS, 30)           # Frame rate
frame_skip = 3                           # Process every 3rd frame
```

### Fall Detection Parameters
```python
Z_THRESHOLD = 1.1        # Depth change threshold
angle_deg > 40.0         # Torso tilt angle threshold
aspect_ratio > 1.6       # Bounding box width/height ratio
fall_duration = 3        # Seconds before triggering alarm
```

### Firebase Configuration
Update in `fall.py`:
```python
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://YOUR-PROJECT-ID-default-rtdb.firebaseio.com/'
})
```

## 📊 Firebase Data Structure

Falls are stored in Firebase with this structure:
```json
{
  "fall_detections": {
    "unique-id": {
      "timestamp": "2025-08-27 14:30:25",
      "location": "raspberry_pi_camera",
      "device_type": "raspberry_pi",
      "confidence": "high",
      "status": "detected"
    }
  }
}
```

## 🎯 Performance Optimization

The system is optimized for Raspberry Pi with:
- **Reduced Resolution**: 640x480 for faster processing
- **Frame Skipping**: Processes every 3rd frame
- **Lower FPS**: 10 FPS target for stable performance
- **GPU Memory**: 128MB allocated to GPU
- **Efficient Models**: YOLOv8s for good speed/accuracy balance

## 🔊 Audio Alerts

The system plays an alarm sound when a fall is detected. Ensure:
- Audio is enabled on your Pi
- Speakers or headphones are connected
- Audio file `test_audio.mp3` is in the project directory

## 🌐 Remote Monitoring

With Firebase integration, you can:
- Monitor falls from anywhere with internet
- Build web/mobile dashboards
- Set up email/SMS notifications
- Analyze fall patterns over time

## 🚨 Usage

1. **Start the System**:
   ```bash
   python3 fall.py
   ```

2. **Monitor Output**:
   - Green overlay: Person standing normally
   - Red overlay: Fall detected
   - Firebase status shown on screen

3. **Stop the System**:
   - Press 'q' in the video window
   - Or Ctrl+C in terminal

## 🛠️ Troubleshooting

### Camera Issues
```bash
# Test camera connection
python3 test_camera.py

# Check camera interface
sudo raspi-config

# List available cameras
ls /dev/video*
```

### Firebase Issues
```bash
# Test Firebase connection
python3 test_firebase.py

# Check internet connection
ping google.com
```

### Performance Issues
- Increase `frame_skip` value
- Reduce camera resolution
- Close unnecessary applications
- Monitor with `htop`

## 📝 Logs and Output

The system provides:
- Real-time console output
- Fall detection timestamps
- Firebase sync status
- Performance metrics (FPS)
- Summary report on exit

## 🔄 Auto-Start on Boot

To run automatically on Pi startup:
```bash
sudo systemctl enable fall-detector.service
sudo systemctl start fall-detector.service
```

## 📚 Additional Resources

- **Detailed Setup**: See `RASPBERRY_PI_SETUP.md`
- **Firebase Console**: https://console.firebase.google.com/
- **Raspberry Pi Documentation**: https://www.raspberrypi.org/documentation/
- **OpenCV Documentation**: https://docs.opencv.org/

## 🤝 Support

For issues:
1. Check troubleshooting section
2. Run test scripts to isolate problems
3. Verify hardware connections
4. Check system requirements

## 📄 License

This project is for educational and research purposes. Please ensure compliance with privacy laws when deploying in real environments.

---

**🎯 Ready to detect falls? Run `python3 fall.py` and keep your loved ones safe!** 🛡️
