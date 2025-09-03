#!/usr/bin/env python3
"""
Test Firebase connection for Fall Detection System
Run this after setting up your Firebase credentials
"""

import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime

def test_firebase_connection():
    """Test Firebase connection and write a test record"""
    print("🔥 Testing Firebase Connection...")
    
    try:
        # Initialize Firebase (only if not already initialized)
        if not firebase_admin._apps:
            cred = credentials.Certificate("firebase-service-account-key.json")
            firebase_admin.initialize_app(cred, {
                'databaseURL': 'https://test-pro-t-default-rtdb.firebaseio.com/'  # ⚠️ UPDATE THIS
            })
        
        print("✅ Firebase initialized successfully")
        
        # Test writing data
        ref = db.reference('test_connection')
        test_data = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'message': 'Firebase connection test successful',
            'device': 'setup_test'
        }
        
        new_ref = ref.push(test_data)
        print(f"✅ Test data written successfully with ID: {new_ref.key}")
        
        # Test reading data
        all_data = ref.get()
        print(f"✅ Can read data from Firebase. Records count: {len(all_data) if all_data else 0}")
        
        print("\n🎉 Firebase is working perfectly!")
        print("You can now run your fall detection system with Firebase enabled.")
        
        return True
        
    except FileNotFoundError:
        print("❌ firebase-service-account-key.json not found!")
        print("📋 Make sure you have:")
        print("   1. Downloaded your service account key from Firebase Console")
        print("   2. Renamed it to 'firebase-service-account-key.json'")
        print("   3. Placed it in the fall_detector folder")
        return False
        
    except Exception as e:
        print(f"❌ Firebase connection failed: {e}")
        print("\n🔧 Troubleshooting steps:")
        print("1. Check your database URL in the code")
        print("2. Verify your service account key is correct")
        print("3. Make sure Realtime Database is enabled in Firebase Console")
        print("4. Check your internet connection")
        return False

if __name__ == "__main__":
    print("🧪 Firebase Connection Test")
    print("=" * 40)
    
    success = test_firebase_connection()
    
    if success:
        print("\n✅ Ready to run fall detection with Firebase!")
        print("Command: python fall.py")
    else:
        print("\n⚠️  Fix Firebase setup before running fall detection.")
