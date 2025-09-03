#!/usr/bin/env python3
"""
Test Video Recording Functionality
Tests the fall video recording feature without running the full system
"""

import cv2
import time
import os
import sys
from collections import deque
from datetime import datetime
import threading

class TestVideoRecorder:
    """Test version of the video recorder"""
    
    def __init__(self, fps=15, buffer_seconds=5):
        self.fps = fps
        self.buffer_seconds = buffer_seconds
        self.buffer_size = fps * buffer_seconds
        self.frame_buffer = deque(maxlen=self.buffer_size)
        self.is_recording = False
        
        # Create test videos directory
        self.video_dir = "test_fall_videos"
        if not os.path.exists(self.video_dir):
            os.makedirs(self.video_dir)
            print(f"📁 Created test video directory: {self.video_dir}")
    
    def add_frame(self, frame):
        """Add frame to circular buffer"""
        self.frame_buffer.append({
            'frame': frame.copy(),
            'timestamp': time.time()
        })
    
    def test_recording(self):
        """Test the video recording functionality"""
        try:
            # Create test filename
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_filename = f"{self.video_dir}/test_fall_{timestamp_str}.mp4"
            
            # Get buffer frames
            buffer_frames = list(self.frame_buffer)
            
            if not buffer_frames:
                print("❌ No frames in buffer")
                return False
            
            # Setup video writer
            height, width = buffer_frames[0]['frame'].shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(video_filename, fourcc, self.fps, (width, height))
            
            print(f"🎥 Writing test video: {video_filename}")
            
            # Write all buffer frames
            for frame_data in buffer_frames:
                video_writer.write(frame_data['frame'])
            
            video_writer.release()
            
            # Check if file was created
            if os.path.exists(video_filename):
                file_size = os.path.getsize(video_filename)
                duration = len(buffer_frames) / self.fps
                print(f"✅ Test video created successfully!")
                print(f"📊 Video details: {duration:.1f}s, {len(buffer_frames)} frames, {file_size} bytes")
                return True
            else:
                print("❌ Video file was not created")
                return False
                
        except Exception as e:
            print(f"❌ Test recording failed: {e}")
            return False

def test_video_recording():
    """Test the video recording functionality"""
    print("🧪 Testing Fall Video Recording System")
    print("=" * 50)
    
    # Initialize test recorder
    recorder = TestVideoRecorder(fps=10, buffer_seconds=3)  # Smaller for testing
    
    # Initialize camera
    print("📷 Initializing camera...")
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    cap.set(cv2.CAP_PROP_FPS, 10)
    
    if not cap.isOpened():
        print("❌ Cannot open camera")
        return False
    
    print("✅ Camera initialized")
    print("📹 Recording test frames for 5 seconds...")
    print("   (This simulates the 5-second buffer before fall detection)")
    
    # Record frames for 5 seconds to fill buffer
    start_time = time.time()
    frame_count = 0
    
    while time.time() - start_time < 5:
        ret, frame = cap.read()
        if ret:
            # Add timestamp overlay
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            cv2.putText(frame, f"Frame {frame_count}: {timestamp}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, "TEST RECORDING - Buffer Fill", 
                       (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
            recorder.add_frame(frame)
            frame_count += 1
            
            # Show frame
            cv2.imshow("Test Video Recording", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        time.sleep(0.1)  # 10 FPS
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"📊 Recorded {frame_count} frames in buffer")
    
    # Test video creation
    print("\n🎬 Testing video file creation...")
    success = recorder.test_recording()
    
    if success:
        print("\n🎉 Video recording test PASSED!")
        print(f"📁 Check the '{recorder.video_dir}' folder for test video")
        
        # List created videos
        if os.path.exists(recorder.video_dir):
            videos = [f for f in os.listdir(recorder.video_dir) if f.endswith('.mp4')]
            print(f"📹 Test videos created: {len(videos)}")
            for video in videos:
                print(f"   📄 {video}")
    else:
        print("\n❌ Video recording test FAILED!")
    
    return success

def cleanup_test_videos():
    """Clean up test videos"""
    test_dir = "test_fall_videos"
    if os.path.exists(test_dir):
        import shutil
        try:
            shutil.rmtree(test_dir)
            print(f"🗑️  Cleaned up test directory: {test_dir}")
        except Exception as e:
            print(f"⚠️  Could not clean up test directory: {e}")

if __name__ == "__main__":
    print("🧪 Fall Detection Video Recording Test")
    print("Press 'q' during recording to stop early")
    print("This test will create test videos in 'test_fall_videos' folder")
    
    # Ask user if they want to proceed
    proceed = input("\nProceed with video recording test? (y/n): ").lower()
    if proceed != 'y':
        print("Test cancelled.")
        sys.exit(0)
    
    # Run test
    success = test_video_recording()
    
    # Ask about cleanup
    if success:
        cleanup = input("\nDelete test videos? (y/n): ").lower()
        if cleanup == 'y':
            cleanup_test_videos()
    
    print("\n✅ Test completed!")
