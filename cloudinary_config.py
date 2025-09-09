# Cloudinary Configuration for Fall Detection System
# 
# SETUP INSTRUCTIONS:
# 1. Create a free account at https://cloudinary.com/
# 2. Go to your Dashboard to find your credentials
# 3. Replace the placeholder values below with your actual credentials
# 4. Uncomment the lines by removing the # at the beginning

import json
import os

# Configuration file name for Cloudinary credentials (JSON)
CONFIG_JSON = os.path.join(os.path.dirname(__file__), "cloudinary_config.json")

"""
Credentials are loaded in this order:
1. `cloudinary_config.json` next to this file (recommended)
2. Environment variables: CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET
3. Empty dict returned if none are found (validate_config will flag missing keys)
"""

# Optional: Advanced upload settings
UPLOAD_SETTINGS = {
    "video_quality": "auto",           # Options: auto, good, very_good, best
    "max_file_size": 100 * 1024 * 1024,  # 100MB limit
    "allowed_formats": ["mp4", "avi", "mov"],
    "folder_name": "fall_detection",   # Folder in Cloudinary to organize videos
    "auto_delete_local": False,        # Set to True to delete local files after upload
}

# Security settings
SECURITY_SETTINGS = {
    "private_cdn": False,              # Set to True for private CDN (paid feature)
    "secure_urls": True,               # Always use HTTPS URLs
    "invalidate_cache": True,          # Clear CDN cache when updating
}

def get_cloudinary_config():
    """Return Cloudinary config loaded from JSON or environment variables."""
    # 1) Try to load from JSON file
    if os.path.exists(CONFIG_JSON):
        try:
            with open(CONFIG_JSON, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                if isinstance(cfg, dict):
                    return cfg
        except Exception as e:
            print(f"⚠️  Failed to read {CONFIG_JSON}: {e}")

    # 2) Fallback to environment variables
    env_cfg = {
        "cloud_name": os.getenv("CLOUDINARY_CLOUD_NAME"),
        "api_key": os.getenv("CLOUDINARY_API_KEY"),
        "api_secret": os.getenv("CLOUDINARY_API_SECRET"),
    }
    if all(env_cfg.values()):
        return env_cfg

    # 3) Nothing available
    return {}

def validate_config():
    """Validate that all required Cloudinary credentials are provided"""
    config = get_cloudinary_config()
    required_keys = ["cloud_name", "api_key", "api_secret"]
    
    missing_keys = [key for key in required_keys if not config.get(key)]
    
    if missing_keys:
        print(f"❌ Missing Cloudinary credentials: {', '.join(missing_keys)}")
        print("📝 Please edit cloudinary_config.py and add your credentials")
        return False
    
    return True

if __name__ == "__main__":
    # Test the configuration
    print("🔧 Testing Cloudinary configuration...")
    
    if validate_config():
        print("✅ Cloudinary configuration looks good!")
        config = get_cloudinary_config()
        print(f"   Cloud Name: {config['cloud_name']}")
        print(f"   API Key: {config['api_key'][:6]}...")
        print("   API Secret: [HIDDEN]")
    else:
        print("⚠️  Please configure your Cloudinary credentials first")
