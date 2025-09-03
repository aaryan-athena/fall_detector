#!/usr/bin/env python3
"""
Complete system test for Raspberry Pi Fall Detection
Tests all components: YOLO, MediaPipe, Firebase, Audio
"""

import sys
import subprocess
import importlib.util
from datetime import datetime

def check_library(library_name, required_version=None):
    """Check if a library is installed and optionally check version"""
    try:
        if library_name == "cv2":
            import cv2
            version = cv2.__version__
            print(f"✅ OpenCV: {version}")
        elif library_name == "ultralytics":
            import ultralytics
            version = ultralytics.__version__
            print(f"✅ Ultralytics: {version}")
        elif library_name == "mediapipe":
            import mediapipe as mp
            version = mp.__version__
            print(f"✅ MediaPipe: {version}")
        elif library_name == "numpy":
            import numpy as np
            version = np.__version__
            print(f"✅ NumPy: {version}")
            if version.startswith("2."):
                print("⚠️  WARNING: NumPy 2.x detected - this may cause issues!")
        elif library_name == "torch":
            import torch
            version = torch.__version__
            print(f"✅ PyTorch: {version}")
        elif library_name == "firebase_admin":
            import firebase_admin
            print("✅ Firebase Admin SDK")
        elif library_name == "pygame":
            import pygame
            print("✅ Pygame")
        else:
            spec = importlib.util.find_spec(library_name)
            if spec is not None:
                print(f"✅ {library_name}")
            else:
                raise ImportError
        return True
    except ImportError:
        print(f"❌ {library_name} not found")
        return False

def test_yolo_model():
    """Test YOLO model loading"""
    print("\n🔍 Testing YOLO model...")
    try:
        from ultralytics import YOLO
        import numpy as np
        
        # Try to load model
        model = YOLO('yolov8s.pt')
        print("✅ YOLO model loaded successfully")
        
        # Test inference on dummy image
        dummy_image = np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8)
        results = model(dummy_image, verbose=False)
        print("✅ YOLO inference test passed")
        
        return True
    except Exception as e:
        print(f"❌ YOLO test failed: {e}")
        return False

def test_mediapipe():
    """Test MediaPipe pose detection"""
    print("\n🤸 Testing MediaPipe...")
    try:
        import mediapipe as mp
        import numpy as np
        
        mp_pose = mp.solutions.pose
        pose = mp_pose.Pose()
        
        # Test with dummy image
        dummy_image = np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8)
        results = pose.process(dummy_image)
        print("✅ MediaPipe pose detection initialized")
        
        return True
    except Exception as e:
        print(f"❌ MediaPipe test failed: {e}")
        return False

def test_camera():
    """Test camera access"""
    print("\n📷 Testing camera access...")
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot open camera")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print("✅ Camera access successful")
            print(f"   Frame shape: {frame.shape}")
            return True
        else:
            print("❌ Cannot read from camera")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def test_audio():
    """Test audio system"""
    print("\n🔊 Testing audio system...")
    try:
        import pygame
        pygame.mixer.init()
        print("✅ Pygame audio initialized")
        return True
    except Exception as e:
        print(f"❌ Audio test failed: {e}")
        return False

def test_firebase():
    """Test Firebase connection (basic test)"""
    print("\n🔥 Testing Firebase SDK...")
    try:
        import firebase_admin
        print("✅ Firebase Admin SDK available")
        print("   Note: Actual connection requires service account key")
        return True
    except Exception as e:
        print(f"❌ Firebase test failed: {e}")
        return False

def main():
    print("🚀 Fall Detection System - Complete Test")
    print("=" * 50)
    
    # Check all required libraries
    print("\n📦 Checking libraries...")
    libraries = [
        "numpy", "cv2", "ultralytics", "mediapipe", 
        "torch", "firebase_admin", "pygame"
    ]
    
    library_results = []
    for lib in libraries:
        library_results.append(check_library(lib))
    
    # Run component tests
    test_results = []
    test_results.append(test_yolo_model())
    test_results.append(test_mediapipe())
    test_results.append(test_camera())
    test_results.append(test_audio())
    test_results.append(test_firebase())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    library_passed = sum(library_results)
    test_passed = sum(test_results)
    
    print(f"Libraries: {library_passed}/{len(libraries)} ✅")
    print(f"Components: {test_passed}/{len(test_results)} ✅")
    
    if library_passed == len(libraries) and test_passed == len(test_results):
        print("\n🎉 ALL TESTS PASSED! System ready for deployment.")
        print("\nTo run the fall detection system:")
        print("   python fall.py")
        print("\nMake sure to configure Firebase if needed!")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
        if library_passed < len(libraries):
            print("   Missing libraries - run installation script")
        if test_passed < len(test_results):
            print("   Component issues - check configuration")

if __name__ == "__main__":
    main()
