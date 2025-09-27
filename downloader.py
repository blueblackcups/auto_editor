import os
import re
import time
import hashlib
import socket
import subprocess
from pathlib import Path
from yt_dlp import YoutubeDL
from rich import print
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

def test_network_connectivity():
    """Test basic network connectivity to YouTube"""
    print("🌐 Testing network connectivity...")
    try:
        # Test DNS resolution
        socket.gethostbyname('youtube.com')
        print("✅ DNS resolution working")
        
        # Test connection to YouTube
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex(('youtube.com', 443))
        sock.close()
        
        if result == 0:
            print("✅ Can connect to YouTube")
            return True
        else:
            print("❌ Cannot connect to YouTube")
            return False
    except Exception as e:
        print(f"❌ Network test failed: {e}")
        return False

def extract_audio_from_video(video_path, output_dir):
    """Extract audio from a video file using FFmpeg"""
    print(f"🎵 Extracting audio from video: {os.path.basename(video_path)}")
    
    try:
        # Generate output audio filename
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        audio_path = os.path.join(output_dir, f"{base_name}.mp3")
        
        # Use FFmpeg to extract audio
        cmd = [
            'ffmpeg', '-i', video_path, 
            '-vn',  # No video
            '-acodec', 'mp3', 
            '-ab', '192k',  # Audio bitrate
            '-ar', '44100',  # Sample rate
            '-y',  # Overwrite output file
            audio_path
        ]
        
        print(f"🔄 Running FFmpeg command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0 and os.path.exists(audio_path):
            print(f"✅ Audio extraction successful: {os.path.basename(audio_path)}")
            return audio_path
        else:
            print(f"❌ FFmpeg failed with return code {result.returncode}")
            print(f"   stderr: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ FFmpeg extraction timed out")
        return None
    except Exception as e:
        print(f"❌ Audio extraction failed: {e}")
        return None

def get_robust_format_selection(attempt):
    """Get format selection based on attempt number - more aggressive as attempts increase"""
    if attempt == 0:
        # First attempt: try audio formats, then video with audio
        return "bestaudio[ext=m4a]/bestaudio[ext=mp3]/bestaudio[ext=webm]/bestaudio/best[acodec!=none]/best"
    elif attempt == 1:
        # Second attempt: try any format with audio, then any video
        return "best[acodec!=none]/best"
    elif attempt == 2:
        # Third attempt: try any video format (we'll extract audio from it)
        return "best[height<=720]/best[height<=480]/best"
    else:
        # Final attempts: try any available format
        return "best"

def test_video_formats_detailed(url):
    """Test video formats with detailed error information"""
    print(f"🔍 Testing video formats for: {url}")
    
    try:
        from yt_dlp import YoutubeDL
        
        # Test with different authentication methods
        test_configs = [
            {"name": "No authentication", "opts": {"quiet": True, "no_warnings": True}},
            {"name": "Cookies.txt", "opts": {"cookiefile": "cookies.txt", "quiet": True, "no_warnings": True}},
            {"name": "Chrome cookies", "opts": {"cookiesfrombrowser": ("chrome",), "quiet": True, "no_warnings": True}},
        ]
        
        for config in test_configs:
            print(f"🧪 Testing with {config['name']}...")
            try:
                with YoutubeDL(config['opts']) as ydl:
                    info = ydl.extract_info(url, download=False)
                    if info and 'formats' in info:
                        print(f"✅ {config['name']} - Found {len(info['formats'])} formats")
                        # Show first few formats
                        for i, fmt in enumerate(info['formats'][:5]):
                            print(f"   Format {i+1}: {fmt.get('format_id', 'unknown')} - {fmt.get('ext', 'unknown')} - {fmt.get('acodec', 'no audio')} - {fmt.get('vcodec', 'no video')}")
                        return True
                    else:
                        print(f"❌ {config['name']} - No formats found")
            except Exception as e:
                print(f"❌ {config['name']} failed: {e}")
                import traceback
                error_details = traceback.format_exc()
                print(f"   Full error:")
                for line in error_details.split('\n'):
                    if line.strip():
                        print(f"     {line}")
        
        return False
        
    except Exception as e:
        print(f"❌ Format testing failed: {e}")
        import traceback
        error_details = traceback.format_exc()
        print(f"🔍 Detailed format test error:")
        for line in error_details.split('\n'):
            if line.strip():
                print(f"     {line}")
        return False

def refresh_cookies_if_needed():
    """Refresh cookies if they're expired or invalid"""
    print("🔄 Checking cookie validity...")
    
    # Try to extract fresh cookies from browser
    try:
        from yt_dlp import YoutubeDL
        
        # Test with browser cookies
        test_opts = {
            "cookiesfrombrowser": ("chrome",),
            "quiet": True,
            "no_warnings": True,
        }
        
        with YoutubeDL(test_opts) as ydl:
            # Try to extract info from a simple YouTube video to test cookies
            test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll as test
            info = ydl.extract_info(test_url, download=False)
            if info:
                print("✅ Fresh browser cookies are working")
                return True
            else:
                print("❌ Browser cookies failed")
                return False
                
    except Exception as e:
        # Detailed error logging for cookie refresh
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ Cookie refresh failed: {e}")
        print(f"🔍 Detailed cookie error information:")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error message: {str(e)}")
        print(f"   Full traceback:")
        for line in error_details.split('\n'):
            if line.strip():
                print(f"     {line}")
        return False

def sanitize_filename(filename):
    """Remove or replace problematic characters in filenames"""
    # Replace problematic characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'[｜]', '_', filename)  # Full-width vertical bar
    filename = re.sub(r'\s+', ' ', filename)  # Multiple spaces to single
    filename = filename.strip()
    return filename

def get_anti_bot_opts(use_cookies=True):
    """Get common anti-bot detection options for yt-dlp"""
    opts = {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "referer": "https://www.youtube.com/",
        "sleep_interval": 1,  # Sleep between requests
        "max_sleep_interval": 5,
        "sleep_interval_subtitles": 1,
        # Network timeout settings for poor connections
        "socket_timeout": 120,  # Increase timeout to 2 minutes
        "retries": 10,  # More retries for network issues
        "fragment_retries": 10,
        "concurrent_fragment_downloads": 1,  # Reduce concurrent downloads
        "http_chunk_size": 1048576,  # 1MB chunks
    }
    
    if not use_cookies:
        print("🍪 Skipping cookie authentication (fallback mode)")
        return opts
    
    # Check if cookies.txt exists and is valid
    if os.path.exists("cookies.txt"):
        # Check if cookies are expired
        try:
            with open("cookies.txt", "r") as f:
                content = f.read()
                if "LOGIN_INFO" in content and "youtube.com" in content:
                    # Try to use cookies.txt first
                    opts["cookiefile"] = "cookies.txt"
                    print("🍪 Using cookies.txt for authentication")
                else:
                    # Fallback to browser cookies if cookies.txt is invalid
                    opts["cookiesfrombrowser"] = ("chrome",)
                    print("🍪 Using Chrome cookies (cookies.txt invalid)")
        except Exception:
            # Fallback to browser cookies if cookies.txt can't be read
            opts["cookiesfrombrowser"] = ("chrome",)
            print("🍪 Using Chrome cookies (cookies.txt unreadable)")
    else:
        # Fallback to Chrome cookies if no cookies.txt file
        opts["cookiesfrombrowser"] = ("chrome",)
        print("🍪 Using Chrome cookies (no cookies.txt found)")
    
    return opts

def get_file_hash(file_path):
    """Calculate MD5 hash of a file to verify integrity"""
    if not os.path.exists(file_path):
        return None
    
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return None

def verify_video_file(file_path, expected_duration=None):
    """Verify if a video file is complete and playable"""
    if not os.path.exists(file_path):
        return False, "File does not exist"
    
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        return False, "File is empty"
    
    if file_size < 1024 * 1024:  # Less than 1MB
        return False, "File too small to be a valid video"
    
    # Check if file ends with .part (incomplete download)
    if file_path.endswith('.part'):
        return False, "File is incomplete (.part extension)"
    
    # Simple verification - check file size and extension
    try:
        # Check if it's a valid video file by extension and size
        video_extensions = ['.mp4', '.webm', '.mkv', '.avi', '.mov']
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in video_extensions:
            return False, f"Invalid video file extension: {file_ext}"
        
        # For MP4 files, check if they have proper MP4 headers
        if file_ext == '.mp4':
            with open(file_path, 'rb') as f:
                # Skip to potential MP4 header (usually around byte 4)
                f.seek(4)
                header = f.read(4)
                if header != b'ftyp':
                    # Try other common MP4 header positions
                    f.seek(0)
                    header = f.read(4)
                    if header != b'\x00\x00\x00\x18' and header != b'\x00\x00\x00\x20':
                        return False, "Invalid MP4 file format"
        
        # If we have expected duration, do a basic size check
        if expected_duration and expected_duration > 0:
            # Rough estimate: 1 minute of video should be at least 5MB
            min_expected_size = (expected_duration / 60) * 5 * 1024 * 1024
            if file_size < min_expected_size:
                return False, f"File too small for expected duration: {file_size} bytes for {expected_duration}s"
        
        return True, "Video file verified successfully"
        
    except Exception as e:
        return False, f"Video verification failed: {str(e)}"

def verify_audio_file(file_path, expected_duration=None):
    """Verify if an audio file is complete and playable"""
    if not os.path.exists(file_path):
        return False, "File does not exist"
    
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        return False, "File is empty"
    
    if file_size < 1024 * 100:  # Less than 100KB
        return False, "File too small to be a valid audio"
    
    # Check if file ends with .part (incomplete download)
    if file_path.endswith('.part'):
        return False, "File is incomplete (.part extension)"
    
    # Simple verification - just check file size and extension
    # This is much more reliable than trying to parse with yt-dlp
    try:
        # Check if it's a valid audio file by extension and size
        audio_extensions = ['.mp3', '.m4a', '.wav', '.ogg', '.flac']
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in audio_extensions:
            return False, f"Invalid audio file extension: {file_ext}"
        
        # For MP3 files, check if they have proper MP3 headers
        if file_ext == '.mp3':
            with open(file_path, 'rb') as f:
                header = f.read(3)
                if header != b'ID3' and not header.startswith(b'\xff\xfb') and not header.startswith(b'\xff\xf3'):
                    return False, "Invalid MP3 file format"
        
        # If we have expected duration, do a basic size check
        if expected_duration and expected_duration > 0:
            # Rough estimate: 1 minute of audio should be at least 500KB
            min_expected_size = (expected_duration / 60) * 500 * 1024
            if file_size < min_expected_size:
                return False, f"File too small for expected duration: {file_size} bytes for {expected_duration}s"
        
        return True, "Audio file verified successfully"
        
    except Exception as e:
        return False, f"Audio verification failed: {str(e)}"

def find_existing_download(output_dir, video_id, expected_title):
    """Find existing download that can be resumed or reused"""
    if not os.path.exists(output_dir):
        return None, None
    
    # Look for completed downloads first
    files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
    
    # Check for completed video files
    for file in files:
        if file.endswith(('.mp4', '.webm', '.mkv', '.avi', '.mov')) and not file.endswith('.part'):
            file_path = os.path.join(output_dir, file)
            if os.path.getsize(file_path) > 1024 * 1024:  # At least 1MB
                return file_path, "completed"
    
    # Check for partial downloads that can be resumed
    for file in files:
        if file.endswith('.part'):
            part_file = os.path.join(output_dir, file)
            if os.path.getsize(part_file) > 1024 * 1024:  # At least 1MB
                return part_file, "partial"
    
    return None, None

def find_existing_audio_download(output_dir, video_id, expected_title):
    """Find existing audio download that can be resumed or reused"""
    if not os.path.exists(output_dir):
        return None, None
    
    # Look for completed audio downloads first
    files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
    
    # Check for completed audio files
    for file in files:
        if file.endswith(('.mp3', '.m4a', '.wav', '.ogg', '.flac')) and not file.endswith('.part'):
            file_path = os.path.join(output_dir, file)
            if os.path.getsize(file_path) > 1024 * 10:  # At least 10KB
                return file_path, "completed"
    
    # Check for partial audio downloads that can be resumed
    for file in files:
        if file.endswith('.part'):
            part_file = os.path.join(output_dir, file)
            if os.path.getsize(part_file) > 1024 * 10:  # At least 10KB
                return part_file, "partial"
    
    return None, None

def download_audio_first(url, output_dir, max_retries=5):
    """
    Download audio first (much smaller/faster) for analysis, then optionally download video segments.
    This is much more reliable for poor internet connections.
    Returns the path to the downloaded audio file and video info.
    """
    print("🎵 Audio-first download strategy for unreliable internet...")
    
    # Test network connectivity first
    if not test_network_connectivity():
        print("❌ Network connectivity issues detected. Please check your internet connection.")
        return None, None
    
    # Check and refresh cookies if needed
    if not refresh_cookies_if_needed():
        print("⚠️ Cookie authentication issues detected, but continuing with fallback methods...")
    
    # Test video formats with detailed error information
    print("🔍 Running detailed format analysis...")
    test_video_formats_detailed(url)
    
    # Validate URL
    if not url or not url.strip():
        print("❌ Invalid video link.")
        return None, None
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Extract video ID for tracking
    video_id = None
    if 'youtube.com/watch?v=' in url:
        video_id = url.split('v=')[1].split('&')[0]
    elif 'youtu.be/' in url:
        video_id = url.split('youtu.be/')[1].split('?')[0]
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Audio download attempt {attempt + 1}/{max_retries}")
            
            # Get video info first
            print("📋 Getting video information...")
            info_ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": False,
                **get_anti_bot_opts(),  # Add anti-bot detection measures for info extraction
            }
            
            with YoutubeDL(info_ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    print("❌ Failed to get video information.")
                    if attempt < max_retries - 1:
                        print("⏳ Waiting 10 seconds before retry...")
                        time.sleep(10)
                        continue
                    return None, None
                
                video_title = info.get('title', 'video')
                duration = info.get('duration', 0)
                
                # Sanitize the title for filename
                safe_title = sanitize_filename(video_title)
                
                print(f"📹 Title: {video_title}")
                if duration:
                    print(f"⏱️ Duration: {duration//60}:{duration%60:02d}")
                
                # Check for existing audio downloads
                existing_audio, status = find_existing_audio_download(output_dir, video_id, safe_title)
                
                if existing_audio and status == "completed":
                    print(f"✅ Found existing completed audio: {os.path.basename(existing_audio)}")
                    if verify_audio_file(existing_audio, duration)[0]:
                        print("✅ Existing audio verified successfully")
                        return existing_audio, info
                    else:
                        print("⚠️ Existing audio failed verification, will re-download")
                
            # Audio download settings optimized for poor connections and anti-bot detection
            format_selection = get_robust_format_selection(attempt)
            print(f"🎯 Using format selection: {format_selection}")
            
            # Try with cookies first, then without cookies as fallback
            use_cookies = attempt < 3  # Try with cookies for first 3 attempts
            
            ydl_opts = {
                "format": format_selection,  # Dynamic format selection based on attempt
                "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                "noplaylist": True,
                "quiet": False,
                "no_warnings": True,
                "continuedl": True,  # Resume interrupted downloads
                "retries": 50,  # Even more retries for poor connections
                "fragment_retries": 50,  # Retry broken fragments
                "concurrent_fragment_downloads": 1,  # Reduce concurrent downloads for stability
                "socket_timeout": 180,  # 3 minutes timeout for very poor connections
                "http_chunk_size": 1048576,  # 1MB chunks for better resume
                "postprocessors": [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                **get_anti_bot_opts(use_cookies),  # Add anti-bot detection measures
            }
            
            # If we're trying video formats (attempt 2+), we need to extract audio from video
            if attempt >= 2:
                print("🎬 Video-only content detected - will extract audio from video stream")
                # Remove the audio extraction postprocessor for video formats
                # We'll handle audio extraction differently
                ydl_opts["postprocessors"] = []
            
            # Download the audio
            print("⬇️ Starting audio download...")
            with YoutubeDL(ydl_opts) as ydl:
                result = ydl.download([url])
                
            # Find and verify the downloaded file
            audio_path = None
            video_path = None
            files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
            
            # Look for completed audio files first
            for file in files:
                if file.endswith(('.mp3', '.m4a', '.wav', '.ogg', '.flac')) and not file.endswith('.part'):
                    file_path = os.path.join(output_dir, file)
                    if os.path.getsize(file_path) > 1024 * 10:  # At least 10KB
                        audio_path = file_path
                        break
            
            # If no audio file found, look for video files (for video-only content)
            if not audio_path:
                for file in files:
                    if file.endswith(('.mp4', '.webm', '.mkv', '.avi', '.mov')) and not file.endswith('.part'):
                        file_path = os.path.join(output_dir, file)
                        if os.path.getsize(file_path) > 1024 * 100:  # At least 100KB
                            video_path = file_path
                            print(f"🎬 Found video file: {os.path.basename(video_path)}")
                            break
            
            # If we found a video file, extract audio from it
            if video_path and not audio_path:
                print("🎵 Video-only content detected - extracting audio from video...")
                audio_path = extract_audio_from_video(video_path, output_dir)
                if audio_path:
                    # Clean up the video file to save space
                    try:
                        os.remove(video_path)
                        print(f"🗑️ Cleaned up video file: {os.path.basename(video_path)}")
                    except:
                        pass
            
            # If no completed file, check for .part files
            if not audio_path:
                for file in files:
                    if file.endswith('.part'):
                        part_file = os.path.join(output_dir, file)
                        if os.path.getsize(part_file) > 1024 * 10:  # At least 10KB
                            # Try to rename .part to final extension
                            final_file = part_file[:-5]  # Remove .part
                            try:
                                os.rename(part_file, final_file)
                                audio_path = final_file
                                print(f"📝 Renamed partial file: {os.path.basename(part_file)} → {os.path.basename(final_file)}")
                            except Exception as e:
                                print(f"⚠️ Could not rename partial file: {e}")
                                audio_path = part_file
                            break
            
            if audio_path and os.path.exists(audio_path):
                # Verify the downloaded audio file
                print("🔍 Verifying downloaded audio file...")
                is_valid, message = verify_audio_file(audio_path, duration)
                
                if is_valid:
                    file_size = os.path.getsize(audio_path) / (1024*1024)  # Convert to MB
                    print(f"✅ Audio download completed successfully!")
                    print(f"📁 File: {os.path.basename(audio_path)}")
                    print(f"📊 Size: {file_size:.1f} MB")
                    return audio_path, info
                else:
                    print(f"❌ Audio verification failed: {message}")
                    if attempt < max_retries - 1:
                        print("🗑️ Removing corrupted audio and retrying...")
                        try:
                            os.remove(audio_path)
                        except:
                            pass
                        print("⏳ Waiting 15 seconds before retry...")
                        time.sleep(15)
                        continue
                    else:
                        print("❌ All audio download attempts failed")
                        return None, None
            else:
                print("❌ No audio file found after download")
                if attempt < max_retries - 1:
                    print("⏳ Waiting 15 seconds before retry...")
                    time.sleep(15)
                    continue
                else:
                    print("❌ All audio download attempts failed")
                    return None, None
                    
        except Exception as e:
            # Detailed error logging
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Audio download attempt {attempt + 1} failed: {e}")
            print(f"🔍 Detailed error information:")
            print(f"   Error type: {type(e).__name__}")
            print(f"   Error message: {str(e)}")
            print(f"   Full traceback:")
            for line in error_details.split('\n'):
                if line.strip():
                    print(f"     {line}")
            
            if attempt < max_retries - 1:
                print("⏳ Waiting 20 seconds before retry...")
                time.sleep(20)
            else:
                print("❌ All audio download attempts failed")
                # Try to download subtitles as a fallback
                print("🔄 Trying subtitle download as fallback...")
                subtitle_path = download_subtitles_only(url, output_dir)
                if subtitle_path:
                    print("✅ Subtitle download successful - can proceed with transcript analysis")
                    # Return a dummy info dict for subtitle-only processing
                    return subtitle_path, {"title": "Subtitle-based processing", "duration": 0}
                return None, None
    
    print("❌ Audio download failed after all retry attempts")
    return None, None

def download_video_segment(url, start_time, end_time, output_dir, max_retries=3):
    """
    Download only a specific segment of a video using yt-dlp's download_ranges feature.
    This is much more efficient than downloading the full video and cutting it.
    """
    print(f"🎬 Downloading video segment: {start_time:.1f}s - {end_time:.1f}s")
    
    # Validate URL
    if not url or not url.strip():
        print("❌ Invalid video link.")
        return None
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate duration (may be useful for logging/validation)
    duration = end_time - start_time
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Segment download attempt {attempt + 1}/{max_retries}")
            
            # Segment download settings with anti-bot detection
            ydl_opts = {
                "format": "best[height<=720]/best[height<=480]/best",  # More flexible format selection for segments
                # Use a deterministic filename that includes the time range
                "outtmpl": os.path.join(output_dir, f"segment_{int(start_time)}_{int(end_time)}.%(ext)s"),
                "noplaylist": True,
                "quiet": False,
                "no_warnings": True,
                "continuedl": True,
                "retries": 15,
                "fragment_retries": 15,
                "concurrent_fragment_downloads": 1,
                "socket_timeout": 45,
                # yt-dlp passes two positional args to this callback; accept both
                "download_ranges": (lambda info, ydl: [{"start_time": start_time, "end_time": end_time}]),
                "force_keyframes_at_cuts": True,
                **get_anti_bot_opts(),  # Add anti-bot detection measures
            }
            
            # Download the segment
            print("⬇️ Starting segment download...")
            with YoutubeDL(ydl_opts) as ydl:
                result = ydl.download([url])
            
            # Find the downloaded segment
            segment_path = None
            files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
            
            for file in files:
                if file.startswith("segment_") and file.endswith(('.mp4', '.webm', '.mkv')):
                    file_path = os.path.join(output_dir, file)
                    if os.path.getsize(file_path) > 1024 * 100:  # At least 100KB
                        segment_path = file_path
                        break
            
            if segment_path and os.path.exists(segment_path):
                file_size = os.path.getsize(segment_path) / (1024*1024)  # Convert to MB
                print(f"✅ Segment download completed!")
                print(f"📁 File: {os.path.basename(segment_path)}")
                print(f"📊 Size: {file_size:.1f} MB")
                return segment_path
            else:
                print("❌ No segment file found after download")
                if attempt < max_retries - 1:
                    print("⏳ Waiting 10 seconds before retry...")
                    time.sleep(10)
                    continue
                else:
                    print("❌ All segment download attempts failed")
                    return None
                    
        except Exception as e:
            print(f"❌ Segment download attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("⏳ Waiting 15 seconds before retry...")
                time.sleep(15)
            else:
                print("❌ All segment download attempts failed")
                return None
    
    return None

def download_subtitles_only(url, output_dir, max_retries=3):
    """
    Download subtitles/captions directly from YouTube without downloading audio or video.
    This is the most efficient approach for getting transcripts.
    """
    print("📝 Downloading subtitles directly from YouTube...")
    
    # Validate URL
    if not url or not url.strip():
        print("❌ Invalid video link.")
        return None
    
    os.makedirs(output_dir, exist_ok=True)
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Subtitle download attempt {attempt + 1}/{max_retries}")
            
            # Subtitle download settings with anti-bot detection
            ydl_opts = {
                "writesubtitles": True,  # Download subtitles
                "writeautomaticsub": True,  # Download auto-generated subtitles
                "subtitleslangs": ["en", "en-US", "en-GB"],  # English subtitles
                "subtitleformat": "srt",  # SRT format
                "skip_download": True,  # Don't download video/audio
                "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                "noplaylist": True,
                "quiet": False,
                "no_warnings": True,
                "retries": 10,
                "socket_timeout": 30,
                **get_anti_bot_opts(),  # Add anti-bot detection measures
            }
            
            # Download subtitles
            print("⬇️ Starting subtitle download...")
            with YoutubeDL(ydl_opts) as ydl:
                result = ydl.download([url])
            
            # Find the downloaded subtitle file
            subtitle_path = None
            files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
            
            for file in files:
                if file.endswith('.srt'):
                    file_path = os.path.join(output_dir, file)
                    if os.path.getsize(file_path) > 100:  # At least 100 bytes
                        subtitle_path = file_path
                        break
            
            if subtitle_path and os.path.exists(subtitle_path):
                file_size = os.path.getsize(subtitle_path) / 1024  # Convert to KB
                print(f"✅ Subtitle download completed!")
                print(f"📁 File: {os.path.basename(subtitle_path)}")
                print(f"📊 Size: {file_size:.1f} KB")
                return subtitle_path
            else:
                print("❌ No subtitle file found after download")
                if attempt < max_retries - 1:
                    print("⏳ Waiting 5 seconds before retry...")
                    time.sleep(5)
                    continue
                else:
                    print("❌ All subtitle download attempts failed")
                    return None
                    
        except Exception as e:
            # Detailed error logging for subtitles
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Subtitle download attempt {attempt + 1} failed: {e}")
            print(f"🔍 Detailed subtitle error information:")
            print(f"   Error type: {type(e).__name__}")
            print(f"   Error message: {str(e)}")
            print(f"   Full traceback:")
            for line in error_details.split('\n'):
                if line.strip():
                    print(f"     {line}")
            
            if attempt < max_retries - 1:
                print("⏳ Waiting 10 seconds before retry...")
                time.sleep(10)
            else:
                print("❌ All subtitle download attempts failed")
                return None
    
    return None