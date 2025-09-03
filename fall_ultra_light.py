import cv2
import numpy as np
import mediapipe as mp
import time
import threading
import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime
import os

# Audio import with fallback options
try:
    import pygame
    pygame.mixer.init()
    AUDIO_ENGINE = "pygame"
    print("🔊 Using pygame for audio")
except ImportError:
    AUDIO_ENGINE = "none"
    print("⚠️  No audio library available - silent mode")

# Initialize Firebase
def initialize_firebase():
    """Initialize Firebase with service account credentials"""
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate("firebase-service-account-key.json")
            firebase_admin.initialize_app(cred, {
                'databaseURL': 'https://test-pro-t-default-rtdb.firebaseio.com/'
            })
        print("✅ Firebase initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Firebase initialization failed: {e}")
        return False

# Save fall detection to Firebase
def save_fall_to_firebase(timestamp, location="raspberry_pi_camera"):
    """Save fall detection data to Firebase Realtime Database"""
    try:
        ref = db.reference('fall_detections')
        fall_data = {
            'timestamp': timestamp,
            'location': location,
            'device_type': 'raspberry_pi',
            'confidence': 'high',
            'status': 'detected'
        }
        new_fall_ref = ref.push(fall_data)
        print(f"✅ Fall data saved to Firebase with ID: {new_fall_ref.key}")
        return True
    except Exception as e:
        print(f"❌ Failed to save to Firebase: {e}")
        return False

# Lightweight alarm function
def play_fall_alarm():
    """Play fall alarm sound using available audio engine"""
    try:
        if AUDIO_ENGINE == "pygame":
            pygame.mixer.music.load("test_audio.mp3")
            pygame.mixer.music.play()
            time.sleep(1)  # Shorter alarm
        else:
            print("🔇 AUDIO ALARM: Fall detected!")
    except Exception as e:
        print(f"🔇 VISUAL ALARM: Fall detected!")

# Ultra-lightweight MediaPipe Pose (pose-only detection, no YOLO)
print("🎥 Ultra-Lightweight Fall Detection for Raspberry Pi")
print("⚡ No YOLO - Pose detection only for maximum performance")

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=0,        # Fastest model
    enable_segmentation=False,
    min_detection_confidence=0.8,  # Higher threshold for stability
    min_tracking_confidence=0.6
)

# Simplified torso angle calculation
def get_simple_torso_angle(landmarks, image_shape):
    """Simplified angle calculation for better performance"""
    ih, iw = image_shape[:2]
    
    # Get key landmarks
    left_shoulder = landmarks[11]
    right_shoulder = landmarks[12]
    left_hip = landmarks[23]
    right_hip = landmarks[24]
    
    # Calculate midpoints
    mid_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
    mid_hip_y = (left_hip.y + right_hip.y) / 2
    
    # Simple vertical difference check
    vertical_diff = abs(mid_shoulder_y - mid_hip_y)
    
    # If vertical difference is small, person is likely lying down
    if vertical_diff < 0.15:  # Threshold for horizontal position
        return 90.0  # Return high angle (fall detected)
    else:
        return 10.0  # Return low angle (standing)

print("📡 Initializing Firebase connection...")
firebase_ready = initialize_firebase()
if not firebase_ready:
    print("⚠️  Continuing without Firebase (falls will only be logged locally)")

# Ultra-optimized camera settings
video_source = 0
cap = cv2.VideoCapture(video_source)

# Minimum viable resolution for fall detection
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 160)   # Very low resolution
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 120)  # Very low resolution
cap.set(cv2.CAP_PROP_FPS, 10)            # Low FPS
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    print("❌ Cannot open camera. Please check camera connection.")
    exit()

print("✅ Camera initialized successfully")
print("📹 Starting ultra-lightweight fall detection...")
print("Press 'q' to quit")

# Performance settings
prev_time = time.time()
frame_skip = 8  # Process only every 8th frame (very aggressive)
fall_start_time = None
alarm_playing = False
fall_triggered = False
fall_timestamps = []

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Failed to grab frame from camera.")
        break
    
    frame_count += 1
    if frame_count % frame_skip != 0:
        continue

    # Convert to RGB only when processing
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process pose detection
    img_rgb.flags.writeable = False
    pose_results = pose.process(img_rgb)
    img_rgb.flags.writeable = True

    final_label = "No Person"
    draw_color = (200, 200, 200)

    # Simplified pose-based fall detection
    if pose_results.pose_landmarks:
        lm = pose_results.pose_landmarks.landmark
        
        # Check if critical points are visible
        critical_points = [11, 12, 23, 24]  # Shoulders and hips
        visible_points = [i for i in critical_points if lm[i].visibility > 0.6]
        
        if len(visible_points) >= 3:  # Need at least 3 critical points
            angle = get_simple_torso_angle(lm, frame.shape)
            
            if angle > 45.0:
                final_label = f"FALL (angle {int(angle)}°)"
                draw_color = (0, 0, 255)
            else:
                final_label = f"STAND (angle {int(angle)}°)"
                draw_color = (0, 255, 0)
        else:
            final_label = "FALL (missing parts)"
            draw_color = (0, 0, 255)

    # Fall detection timing
    if "FALL" in final_label:
        current_time = time.time()
        if fall_start_time is None:
            fall_start_time = current_time
        elif current_time - fall_start_time >= 2 and not alarm_playing:  # Reduced from 3 to 2 seconds
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fall_message = f"Fall detected at {timestamp}"
            fall_timestamps.append(fall_message)
            
            if firebase_ready:
                save_fall_to_firebase(timestamp)
            
            threading.Thread(target=play_fall_alarm, daemon=True).start()
            alarm_playing = True
            fall_triggered = True
            print(f"🚨 {fall_message}")
    else:
        fall_start_time = None
        if fall_triggered:
            alarm_playing = False
            fall_triggered = False

    # Minimal display (no pose drawing for performance)
    cv2.putText(frame, final_label, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, draw_color, 1)
    
    current_fps = 1.0 / (time.time() - prev_time)
    prev_time = time.time()
    fps_color = (0, 255, 0) if current_fps > 2 else (0, 255, 255) if current_fps > 1 else (0, 0, 255)
    cv2.putText(frame, f"FPS: {current_fps:.1f}", (5, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, fps_color, 1)
    
    firebase_status = "FB: ✅" if firebase_ready else "FB: ❌"
    cv2.putText(frame, firebase_status, (5, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0) if firebase_ready else (0, 0, 255), 1)

    cv2.imshow("Ultra-Light Fall Detector", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
pose.close()

print("\n🛑 Ultra-lightweight fall detection stopped")

if fall_timestamps:
    print("\n=== Fall Detection Summary ===")
    for timestamp in fall_timestamps:
        print(f"🚨 {timestamp}")
    print(f"📊 Total falls detected: {len(fall_timestamps)}")
    
    if firebase_ready:
        print("💾 All falls have been saved to Firebase Realtime Database")
    else:
        print("⚠️  Falls were logged locally only (Firebase not available)")
else:
    print("✅ No falls were detected during the session.")

print("\n👋 Thank you for using Ultra-Lightweight Fall Detection!")
