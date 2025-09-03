@echo off
echo ========================================
echo Fresh Library Installation for Fall Detection
echo ========================================

echo Step 1: Uninstalling all existing packages...
call .venv\Scripts\activate.bat

echo Uninstalling existing packages...
pip uninstall -y ultralytics
pip uninstall -y torch torchvision
pip uninstall -y opencv-python opencv-contrib-python
pip uninstall -y mediapipe
pip uninstall -y firebase-admin
pip uninstall -y pygame
pip uninstall -y numpy
pip uninstall -y Pillow
pip uninstall -y protobuf
pip uninstall -y psutil
pip uninstall -y requests

echo.
echo Step 2: Clearing pip cache...
pip cache purge

echo.
echo Step 3: Installing fresh packages in specific order...

echo Installing NumPy first...
pip install numpy

echo Installing OpenCV...
pip install opencv-python

echo Installing PyTorch with specific version for compatibility...
pip install torch==2.1.0 torchvision==0.16.0

echo Installing protobuf (compatible version)...
pip install protobuf==3.20.3

echo Installing MediaPipe...
pip install mediapipe

echo Installing Ultralytics (older stable version)...
pip install ultralytics==8.0.196

echo Installing Firebase...
pip install firebase-admin

echo Installing audio support...
pip install pygame

echo Installing additional dependencies...
pip install Pillow psutil requests

echo.
echo Step 4: Testing installations...
python -c "import numpy; print('✓ NumPy:', numpy.__version__)"
python -c "import cv2; print('✓ OpenCV:', cv2.__version__)"
python -c "import torch; print('✓ PyTorch:', torch.__version__)"
python -c "import mediapipe; print('✓ MediaPipe:', mediapipe.__version__)"
python -c "import ultralytics; print('✓ Ultralytics:', ultralytics.__version__)"
python -c "import firebase_admin; print('✓ Firebase Admin: Available')"
python -c "import pygame; print('✓ Pygame:', pygame.version.ver)"

echo.
echo Step 5: Testing YOLO model loading...
python -c "from ultralytics import YOLO; print('Testing YOLO import...'); model = YOLO('yolov8n.pt'); print('✅ YOLO model loaded successfully!')"

echo.
echo ========================================
echo Fresh installation completed!
echo You can now run: python fall.py
echo ========================================
pause
