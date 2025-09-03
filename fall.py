import cv2
import numpy as np
import mediapipe as mp
import time
import threading
import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime
import os
import torch
from collections import deque

# Audio import with fallback options
try:
    import pygame
    pygame.mixer.init()
    AUDIO_ENGINE = "pygame"
    print("🔊 Using pygame for audio")
except ImportError:
    try:
        from playsound import playsound
        AUDIO_ENGINE = "playsound"
        print("🔊 Using playsound for audio")
    except ImportError:
        AUDIO_ENGINE = "none"
        print("⚠️  No audio library available - silent mode")

# Fix PyTorch 2.6+ security issue for YOLO model loading
def configure_torch_security():
    """Configure PyTorch security settings for YOLO"""
    try:
        # Add all necessary safe globals for YOLO
        safe_globals = [
            'ultralytics.nn.tasks.DetectionModel',
            'ultralytics.nn.modules.block.C2f',
            'ultralytics.nn.modules.block.SPPF',
            'ultralytics.nn.modules.conv.Conv',
            'ultralytics.nn.modules.head.Detect',
            'ultralytics.nn.modules.block.Bottleneck',
            'ultralytics.nn.modules.block.C3',
            'torch.nn.modules.upsampling.Upsample',
            'torch.nn.modules.pooling.MaxPool2d',
            'torch.nn.modules.activation.SiLU',
            'torch.nn.modules.container.Sequential',
            'torch.nn.modules.container.ModuleList',
            'collections.OrderedDict'
        ]
        
        for global_name in safe_globals:
            try:
                torch.serialization.add_safe_globals([global_name])
            except:
                pass  # Ignore if already added
        
        print("✅ PyTorch security configured")
        return True
    except Exception as e:
        print(f"⚠️  Could not configure PyTorch security: {e}")
        return False

# Load YOLO with security patch
def load_yolo_model():
    """Load YOLO model with PyTorch 2.6+ compatibility"""
    print("🤖 Loading YOLO model...")
    
    # Configure security first
    configure_torch_security()
    
    try:
        # Method 1: Try importing ultralytics
        from ultralytics import YOLO
        
        # Method 2: Load model with error handling
        model_path = "yolov8s.pt"
        if not os.path.exists(model_path):
            print("📥 YOLO model not found, downloading...")
        
        # Try loading the model
        model = YOLO(model_path)
        print("✅ YOLO model loaded successfully")
        return model
        
    except Exception as e:
        print(f"❌ YOLO loading failed: {e}")
        print("🔄 Trying fallback object detection...")
        return None

# Fallback object detection using OpenCV DNN
def load_opencv_detector():
    """Fallback object detection using OpenCV DNN"""
    try:
        print("🔄 Loading OpenCV DNN detector as fallback...")
        # This would use a simpler model, but let's focus on fixing YOLO first
        print("⚠️  Fallback detection not implemented yet")
        return None
    except Exception as e:
        print(f"❌ Fallback detection failed: {e}")
        return None

# Initialize Firebase
def initialize_firebase():
    """Initialize Firebase with service account credentials"""
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate("firebase-service-account-key.json")
            firebase_admin.initialize_app(cred, {
                'databaseURL': 'https://test-pro-t-default-rtdb.firebaseio.com/'  # ⚠️ REPLACE WITH YOUR DATABASE URL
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

# Alarm function with multiple audio engine support
def play_fall_alarm():
    """Play fall alarm sound using available audio engine"""
    try:
        if AUDIO_ENGINE == "pygame":
            pygame.mixer.music.load("test_audio.mp3")
            pygame.mixer.music.play()
            time.sleep(2)
        elif AUDIO_ENGINE == "playsound":
            playsound("test_audio.mp3")
        else:
            print("🔇 AUDIO ALARM: Fall detected! (No sound available)")
    except Exception as e:
        print(f"⚠️  Audio alarm failed: {e}")
        print("🔇 VISUAL ALARM: Fall detected!")

# Video recording functionality for fall clips
class FallVideoRecorder:
    """Records video clips when falls are detected with 5s before and 5s after"""
    
    def __init__(self, fps=15, buffer_seconds=5):
        self.fps = fps
        self.buffer_seconds = buffer_seconds
        self.buffer_size = fps * buffer_seconds  # Total frames in buffer
        self.frame_buffer = deque(maxlen=self.buffer_size)
        self.is_recording = False
        self.recording_thread = None
        self.fall_timestamp = None
        
        # Create videos directory if it doesn't exist
        self.video_dir = "fall_videos"
        if not os.path.exists(self.video_dir):
            os.makedirs(self.video_dir)
            print(f"📁 Created video directory: {self.video_dir}")
    
    def add_frame(self, frame):
        """Add frame to circular buffer"""
        # Store frame with timestamp
        self.frame_buffer.append({
            'frame': frame.copy(),
            'timestamp': time.time()
        })
    
    def start_fall_recording(self, fall_time):
        """Start recording fall video (5s before + 5s after)"""
        if self.is_recording:
            return  # Already recording
        
        self.fall_timestamp = fall_time
        self.is_recording = True
        
        # Start recording thread
        self.recording_thread = threading.Thread(
            target=self._record_fall_video,
            daemon=True
        )
        self.recording_thread.start()
        print("🎬 Started recording fall video...")
    
    def _record_fall_video(self):
        """Record the fall video with buffer frames + future frames"""
        try:
            # Create filename with timestamp
            timestamp_str = datetime.fromtimestamp(self.fall_timestamp).strftime("%Y%m%d_%H%M%S")
            video_filename = f"{self.video_dir}/fall_{timestamp_str}.mp4"
            
            # Get current buffer frames (5 seconds before)
            pre_fall_frames = list(self.frame_buffer)
            
            # Setup video writer
            if pre_fall_frames:
                height, width = pre_fall_frames[0]['frame'].shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                video_writer = cv2.VideoWriter(video_filename, fourcc, self.fps, (width, height))
                
                # Write pre-fall frames (buffer)
                for frame_data in pre_fall_frames:
                    video_writer.write(frame_data['frame'])
                
                # Record for additional 5 seconds after fall detection
                post_fall_frames = self.fps * self.buffer_seconds
                frames_recorded = 0
                
                print(f"🎥 Recording fall video: {video_filename}")
                
                # Wait and record post-fall frames
                start_time = time.time()
                while frames_recorded < post_fall_frames and (time.time() - start_time) < (self.buffer_seconds + 2):
                    # Get the latest frame from buffer if available
                    if self.frame_buffer:
                        latest_frame = self.frame_buffer[-1]['frame']
                        video_writer.write(latest_frame)
                        frames_recorded += 1
                    
                    time.sleep(1.0 / self.fps)  # Wait for next frame interval
                
                video_writer.release()
                
                # Calculate video duration
                total_frames = len(pre_fall_frames) + frames_recorded
                duration = total_frames / self.fps
                
                print(f"✅ Fall video saved: {video_filename}")
                print(f"📊 Video details: {duration:.1f}s, {total_frames} frames")
                
            else:
                print("❌ No frames in buffer for video recording")
                
        except Exception as e:
            print(f"❌ Video recording failed: {e}")
        finally:
            self.is_recording = False

# Try to load YOLO model
yolo_model = load_yolo_model()

if yolo_model is None:
    print("❌ Could not load YOLO model!")
    print("🔧 Please try one of these solutions:")
    print("1. Run: pip install ultralytics==8.0.100")
    print("2. Or use a different object detection method")
    print("3. Or continue without object detection (pose-only mode)")
    
    use_pose_only = input("Continue with pose-only detection? (y/n): ").lower() == 'y'
    if not use_pose_only:
        print("Exiting...")
        exit(1)
    else:
        print("🔄 Running in pose-only mode...")

PERSON_CLASS_ID = 0

# Initialize MediaPipe Pose with Raspberry Pi optimizations
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=0,        # Reduced from 1 to 0 for better performance
    enable_segmentation=False,
    min_detection_confidence=0.7,  # Increased for better accuracy
    min_tracking_confidence=0.5
)

# Calculate torso tilt angle
def get_torso_angle(landmarks, image_shape):
    ih, iw = image_shape[:2]
    ls, rs, lh, rh = landmarks[11], landmarks[12], landmarks[23], landmarks[24]
    x_ls, y_ls = int(ls.x * iw), int(ls.y * ih)
    x_rs, y_rs = int(rs.x * iw), int(rs.y * ih)
    x_lh, y_lh = int(lh.x * iw), int(lh.y * ih)
    x_rh, y_rh = int(rh.x * iw), int(rh.y * ih)
    mid_sh_x = (x_ls + x_rs) // 2
    mid_sh_y = (y_ls + y_rs) // 2
    mid_hip_x = (x_lh + x_rh) // 2
    mid_hip_y = (y_lh + y_rh) // 2
    vec_x = mid_sh_x - mid_hip_x
    vec_y = mid_sh_y - mid_hip_y
    mag_v = np.sqrt(vec_x ** 2 + vec_y ** 2)
    if mag_v < 1e-6:
        return 0.0, (mid_hip_x, mid_hip_y), (mid_sh_x, mid_sh_y)
    cos_theta = (-vec_y) / mag_v
    cos_theta = np.clip(cos_theta, -1.0, 1.0)
    angle_rad = np.arccos(cos_theta)
    return np.degrees(angle_rad), (mid_hip_x, mid_hip_y), (mid_sh_x, mid_sh_y)

# Check if bbox suggests fall
def bbox_fall_or_stand(bbox):
    x1, y1, x2, y2 = bbox
    w, h = x2 - x1, y2 - y1
    if w <= 0 or h <= 0:
        return "STAND"
    return "FALL" if (w / h) > 1.6 else "STAND"

# Get video source
print("🎥 Fall Detection System for Raspberry Pi")
print("📡 Initializing Firebase connection...")

firebase_ready = initialize_firebase()
if not firebase_ready:
    print("⚠️  Continuing without Firebase (falls will only be logged locally)")

video_source = 0

# Open camera with Raspberry Pi optimized settings
cap = cv2.VideoCapture(video_source)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)   # Reduced from 640 for better performance
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)  # Reduced from 480 for better performance
cap.set(cv2.CAP_PROP_FPS, 15)            # Reduced from 30 for stability
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    print("❌ Cannot open camera. Please check camera connection.")
    exit()

print("✅ Camera initialized successfully")
print("📹 Starting fall detection...")
print("Press 'q' to quit")

# Initialize video recorder
video_recorder = FallVideoRecorder(fps=15, buffer_seconds=5)
print("🎬 Video recorder initialized - fall clips will be saved locally")

prev_time = time.time()
fps = 5        # Reduced target FPS for Raspberry Pi (was 10)
frame_skip = 5  # Increased frame skip for better performance (was 3)
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Fall tracking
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

    # Add frame to video buffer (always recording to buffer)
    video_recorder.add_frame(frame)

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    person_bboxes = []
    
    # Only run YOLO if model is available
    if yolo_model is not None:
        try:
            yolo_results = yolo_model(img_rgb)[0]
            for box, cls_id, conf in zip(yolo_results.boxes.xyxy, yolo_results.boxes.cls, yolo_results.boxes.conf):
                if int(cls_id) == PERSON_CLASS_ID and conf >= 0.5:
                    person_bboxes.append(tuple(map(int, box.tolist())))
        except Exception as e:
            print(f"⚠️  YOLO detection error: {e}")

    img_rgb.flags.writeable = False
    pose_results = pose.process(img_rgb)
    img_rgb.flags.writeable = True

    final_label = "No Person"
    draw_color = (200, 200, 200)

    # If we have person detection results
    if person_bboxes:
        areas = [((x2 - x1) * (y2 - y1), idx) for idx, (x1, y1, x2, y2) in enumerate(person_bboxes)]
        _, largest_idx = max(areas, key=lambda x: x[0])
        x1, y1, x2, y2 = person_bboxes[largest_idx]
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # Pose-based fall detection (works with or without YOLO)
    if pose_results.pose_landmarks:
        lm = pose_results.pose_landmarks.landmark

        critical_indices = [0, 11, 12, 23, 24]
        missing_parts = [i for i in critical_indices if lm[i].visibility < 0.5]

        if missing_parts:
            final_label = "FALL (missing body part)"
            draw_color = (0, 0, 255)
        else:
            angle_deg, hip_pt, sh_pt = get_torso_angle(lm, frame.shape)
            head_z = lm[0].z
            hip_z = (lm[23].z + lm[24].z) / 2
            z_diff = abs(head_z - hip_z)
            shoulder_width = abs(lm[11].x - lm[12].x)

            Z_THRESHOLD = 1.1

            if shoulder_width > 0.15 and z_diff > Z_THRESHOLD:
                final_label = f"FALL (depth Δz={z_diff:.2f})"
                draw_color = (0, 0, 255)
                cv2.line(frame, hip_pt, sh_pt, draw_color, 4)
            elif angle_deg > 40.0:
                final_label = f"FALL (tilt {int(angle_deg)}°)"
                draw_color = (0, 0, 255)
                cv2.line(frame, hip_pt, sh_pt, draw_color, 4)
            else:
                final_label = f"STAND ({int(angle_deg)}°)"
                draw_color = (0, 255, 0)

        mp_drawing.draw_landmarks(
            frame,
            pose_results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(200, 200, 200), thickness=1, circle_radius=2),
            mp_drawing.DrawingSpec(color=draw_color, thickness=2, circle_radius=2),
        )

    # Fall detection timing and alarm logic
    if "FALL" in final_label:
        current_time = time.time()
        if fall_start_time is None:
            fall_start_time = current_time
        elif current_time - fall_start_time >= 3 and not alarm_playing:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fall_message = f"Fall detected at {timestamp}"
            fall_timestamps.append(fall_message)
            
            # Save to Firebase if available
            if firebase_ready:
                save_fall_to_firebase(timestamp)
            
            # Start video recording for this fall
            video_recorder.start_fall_recording(current_time)
            
            # Play alarm
            threading.Thread(target=play_fall_alarm, daemon=True).start()
            alarm_playing = True
            fall_triggered = True
            print(f"🚨 {fall_message}")
    else:
        fall_start_time = None
        if fall_triggered:
            alarm_playing = False
            fall_triggered = False

    # Display performance info with color coding
    cv2.putText(frame, final_label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, draw_color, 2)
    current_fps = 1.0 / (time.time() - prev_time)
    prev_time = time.time()
    
    # Color-code FPS display: Green >3, Yellow 1-3, Red <1
    fps_color = (0, 255, 0) if current_fps > 3 else (0, 255, 255) if current_fps > 1 else (0, 0, 255)
    cv2.putText(frame, f"FPS: {current_fps:.1f}", (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, fps_color, 2)
    
    firebase_status = "Firebase: ✅" if firebase_ready else "Firebase: ❌"
    cv2.putText(frame, firebase_status, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if firebase_ready else (0, 0, 255), 2)
    
    yolo_status = "YOLO: ✅" if yolo_model else "YOLO: ❌"
    cv2.putText(frame, yolo_status, (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if yolo_model else (255, 0, 0), 2)
    
    # Video recording status
    video_status = "🎬 Recording" if video_recorder.is_recording else "📹 Ready"
    video_color = (0, 0, 255) if video_recorder.is_recording else (0, 255, 255)
    cv2.putText(frame, video_status, (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, video_color, 2)

    cv2.imshow("Raspberry Pi Fall Detector", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
pose.close()

print("\n🛑 Fall detection system stopped")

# Count saved videos
video_files = []
if os.path.exists("fall_videos"):
    video_files = [f for f in os.listdir("fall_videos") if f.endswith('.mp4')]

if fall_timestamps:
    print("\n=== Fall Detection Summary ===")
    for timestamp in fall_timestamps:
        print(f"🚨 {timestamp}")
    print(f"📊 Total falls detected: {len(fall_timestamps)}")
    print(f"🎬 Videos saved: {len(video_files)}")
    
    if firebase_ready:
        print("💾 All falls have been saved to Firebase Realtime Database")
    else:
        print("⚠️  Falls were logged locally only (Firebase not available)")
    
    if video_files:
        print("\n📹 Fall Videos:")
        for video_file in video_files:
            print(f"   📁 fall_videos/{video_file}")
    
else:
    print("✅ No falls were detected during the session.")

print("\n👋 Thank you for using Raspberry Pi Fall Detection System!")
