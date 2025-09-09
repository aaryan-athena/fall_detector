# Cloudinary Setup Guide for Fall Detection System

## Overview
This guide will help you set up Cloudinary cloud storage for your fall detection videos. Cloudinary will automatically upload fall videos to the cloud and store the video URLs in your Firebase database.

## Step 1: Create Cloudinary Account

1. Go to [https://cloudinary.com/](https://cloudinary.com/)
2. Click "Sign up for free"
3. Create your account (free tier includes 25GB storage and 25GB bandwidth/month)
4. Verify your email address

## Step 2: Get Your Credentials

1. After logging in, go to your **Dashboard**
2. You'll see a section called "Product Environment Credentials"
3. Copy the following values:
   - **Cloud name** (e.g., `dxyz123abc`)
   - **API Key** (e.g., `123456789012345`)
   - **API Secret** (click "Reveal" to see it, e.g., `abcdef123456789`)

## Step 3: Configure Credentials

### Option A: Using cloudinary_config.py (Recommended)

1. Open `cloudinary_config.py` in your fall detector folder
2. Find these lines:
   ```python
   # "cloud_name": "your_cloud_name_here",
   # "api_key": "your_api_key_here", 
   # "api_secret": "your_api_secret_here",
   ```

3. Replace with your actual credentials and remove the `#`:
   ```python
   "cloud_name": "dxyz123abc",
   "api_key": "123456789012345",
   "api_secret": "abcdef123456789",
   ```

### Option B: Using Environment Variables

1. Set environment variables in Windows:
   ```powershell
   $env:CLOUDINARY_CLOUD_NAME="dxyz123abc"
   $env:CLOUDINARY_API_KEY="123456789012345"
   $env:CLOUDINARY_API_SECRET="abcdef123456789"
   ```

2. Uncomment the environment variable section in `cloudinary_config.py`

## Step 4: Install Cloudinary Library

Make sure cloudinary is installed:
```bash
pip install cloudinary
```

## Step 5: Test Configuration

Test your configuration:
```bash
python cloudinary_config.py
```

You should see:
```
✅ Cloudinary configuration looks good!
   Cloud Name: dxyz123abc
   API Key: 123456...
   API Secret: [HIDDEN]
```

## Step 6: Run Fall Detection

Now when you run your fall detection system:
```bash
python fall.py
```

You should see:
```
☁️  Initializing Cloudinary connection...
✅ Cloudinary initialized successfully
   Cloud Name: dxyz123abc
```

## How It Works

1. **Video Recording**: When a fall is detected, the system records a 10-second video (5 seconds before + 5 seconds after)

2. **Local Save**: Video is first saved locally in the `fall_videos/` folder

3. **Cloud Upload**: Video is automatically uploaded to Cloudinary in the `fall_detection/` folder

4. **Firebase Save**: Fall data is saved to Firebase with:
   - Basic fall info (timestamp, location, confidence)
   - Video details (Cloudinary URL, duration, file size)
   - Upload metadata

## Firebase Data Structure

Your fall data in Firebase will look like this:
```json
{
  "fall_detections": {
    "unique_id_123": {
      "timestamp": "2024-01-15 14:30:25",
      "location": "raspberry_pi_camera",
      "device_type": "raspberry_pi",
      "confidence": "high",
      "status": "detected",
      "video": {
        "cloudinary_url": "https://res.cloudinary.com/your-cloud/video/upload/v123/fall_detection/fall_20240115_143025.mp4",
        "cloudinary_public_id": "fall_detection/fall_20240115_143025",
        "duration_seconds": 10.2,
        "file_size_bytes": 2458632,
        "format": "mp4",
        "uploaded_at": "2024-01-15T14:30:35Z",
        "local_filename": "fall_20240115_143025.mp4"
      }
    }
  }
}
```

## Viewing Your Videos

### In Cloudinary Dashboard:
1. Log into Cloudinary
2. Go to "Media Library" 
3. Navigate to "fall_detection" folder
4. View/download your fall videos

### Video URLs:
- Videos are accessible via secure HTTPS URLs
- URLs are permanent and can be shared
- Example: `https://res.cloudinary.com/your-cloud/video/upload/v123/fall_detection/fall_20240115_143025.mp4`

## Cost Information

### Free Tier Limits:
- **Storage**: 25 GB
- **Bandwidth**: 25 GB/month  
- **Transformations**: 25,000/month

### Typical Usage:
- Each fall video: ~2-5 MB
- 100 fall videos: ~200-500 MB
- Free tier can handle **thousands** of fall detections

## Troubleshooting

### "Cloudinary initialization failed"
- Check your credentials in `cloudinary_config.py`
- Ensure internet connection is working
- Verify your Cloudinary account is active

### "Failed to upload video to Cloudinary"
- Check internet connection
- Verify file exists locally
- Check Cloudinary storage limits

### Videos not appearing in Firebase
- Check Firebase credentials and database URL
- Ensure Firebase Realtime Database rules allow writes
- Check console for Firebase errors

## Security Notes

1. **Keep credentials private**: Never commit API secrets to public repositories
2. **Use environment variables**: For production deployments
3. **Enable secure URLs**: Already configured (HTTPS only)
4. **Monitor usage**: Check Cloudinary dashboard for usage stats

## Advanced Configuration

Edit `cloudinary_config.py` to customize:
- Video quality settings
- File size limits  
- Auto-delete local files after upload
- Private CDN usage (paid feature)

## Support

If you need help:
1. Check the error messages in the console
2. Test configuration with `python cloudinary_config.py`
3. Review Cloudinary documentation: [https://cloudinary.com/documentation](https://cloudinary.com/documentation)
4. Check Firebase console for database issues
