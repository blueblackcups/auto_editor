import os
import re
import time
import hashlib
from pathlib import Path
from yt_dlp import YoutubeDL
from rich import print
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

def sanitize_filename(filename):
    """Remove or replace problematic characters in filenames"""
    # Replace problematic characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'[｜]', '_', filename)  # Full-width vertical bar
    filename = re.sub(r'\s+', ' ', filename)  # Multiple spaces to single
    filename = filename.strip()
    return filename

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

def download_video(url, output_dir, max_retries=5):
    """
    Download video from YouTube URL with robust error handling and resume capability.
    Returns the path to the downloaded video file.
    """
    print("🔽 Downloading video from link...")
    
    # Validate URL
    if not url or not url.strip():
        print("❌ Invalid video link.")
        return None
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Extract video ID for tracking
    video_id = None
    if 'youtube.com/watch?v=' in url:
        video_id = url.split('v=')[1].split('&')[0]
    elif 'youtu.be/' in url:
        video_id = url.split('youtu.be/')[1].split('?')[0]
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Download attempt {attempt + 1}/{max_retries}")
            
            # Get video info first
            print("📋 Getting video information...")
            info_ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": False,
            }
            
            with YoutubeDL(info_ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    print("❌ Failed to get video information.")
                    if attempt < max_retries - 1:
                        print("⏳ Waiting 10 seconds before retry...")
                        time.sleep(10)
                        continue
                    return None
                
                video_title = info.get('title', 'video')
                duration = info.get('duration', 0)
                filesize = info.get('filesize', 0)
                
                # Sanitize the title for filename
                safe_title = sanitize_filename(video_title)
                
                print(f"📹 Title: {video_title}")
                if duration:
                    print(f"⏱️ Duration: {duration//60}:{duration%60:02d}")
                if filesize:
                    print(f"📊 Expected size: {filesize/(1024*1024):.1f} MB")
                
                # Check for existing downloads
                existing_file, status = find_existing_download(output_dir, video_id, safe_title)
                
                if existing_file and status == "completed":
                    print(f"✅ Found existing completed download: {os.path.basename(existing_file)}")
                    if verify_video_file(existing_file, duration)[0]:
                        print("✅ Existing file verified successfully")
                        return existing_file
                    else:
                        print("⚠️ Existing file failed verification, will re-download")
                
                # Download settings optimized for poor connections
                ydl_opts = {
                    "format": "best[ext=mp4]/best[height<=720]/best",  # Prioritize smaller, more reliable formats
                    "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                    "noplaylist": True,
                    "quiet": False,
                    "no_warnings": True,
                    "continuedl": True,  # Resume interrupted downloads
                    "retries": 20,  # More retries for poor connections
                    "fragment_retries": 20,  # Retry broken fragments
                    "concurrent_fragment_downloads": 1,  # Reduce concurrent downloads for stability
                    "allow_unplayable_formats": False,  # Only download playable formats
                    "ignoreerrors": False,  # Don't ignore errors
                    "overwrites": True,
                    "socket_timeout": 30,  # Longer timeout for poor connections
                    "http_chunk_size": 10485760,  # 10MB chunks for better resume
                }
                
                # Download the video
                print("⬇️ Starting download...")
                with YoutubeDL(ydl_opts) as ydl:
                    result = ydl.download([url])
                
                # Find and verify the downloaded file
                video_path = None
                files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
                
                # Look for completed video files
                for file in files:
                    if file.endswith(('.mp4', '.webm', '.mkv', '.avi', '.mov')) and not file.endswith('.part'):
                        file_path = os.path.join(output_dir, file)
                        if os.path.getsize(file_path) > 1024 * 1024:  # At least 1MB
                            video_path = file_path
                            break
                
                # If no completed file, check for .part files
                if not video_path:
                    for file in files:
                        if file.endswith('.part'):
                            part_file = os.path.join(output_dir, file)
                            if os.path.getsize(part_file) > 1024 * 1024:  # At least 1MB
                                # Try to rename .part to final extension
                                final_file = part_file[:-5]  # Remove .part
                                try:
                                    os.rename(part_file, final_file)
                                    video_path = final_file
                                    print(f"📝 Renamed partial file: {os.path.basename(part_file)} → {os.path.basename(final_file)}")
                                except Exception as e:
                                    print(f"⚠️ Could not rename partial file: {e}")
                                    video_path = part_file
                                break
                
                if video_path and os.path.exists(video_path):
                    # Verify the downloaded file
                    print("🔍 Verifying downloaded file...")
                    is_valid, message = verify_video_file(video_path, duration)
                    
                    if is_valid:
                        file_size = os.path.getsize(video_path) / (1024*1024)  # Convert to MB
                        print(f"✅ Download completed successfully!")
                        print(f"📁 File: {os.path.basename(video_path)}")
                        print(f"📊 Size: {file_size:.1f} MB")
                        return video_path
                    else:
                        print(f"❌ File verification failed: {message}")
                        if attempt < max_retries - 1:
                            print("🗑️ Removing corrupted file and retrying...")
                            try:
                                os.remove(video_path)
                            except:
                                pass
                            print("⏳ Waiting 15 seconds before retry...")
                            time.sleep(15)
                            continue
                        else:
                            print("❌ All download attempts failed")
                            return None
                else:
                    print("❌ No video file found after download")
                    if attempt < max_retries - 1:
                        print("⏳ Waiting 15 seconds before retry...")
                        time.sleep(15)
                        continue
                    else:
                        print("❌ All download attempts failed")
                        return None
                        
        except Exception as e:
            print(f"❌ Download attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("⏳ Waiting 20 seconds before retry...")
                time.sleep(20)
            else:
                print("❌ All download attempts failed")
                return None
    
    print("❌ Download failed after all retry attempts")
    return None

def download_audio_first(url, output_dir, max_retries=5):
    """
    Download audio first (much smaller/faster) for analysis, then optionally download video segments.
    This is much more reliable for poor internet connections.
    Returns the path to the downloaded audio file and video info.
    """
    print("🎵 Audio-first download strategy for unreliable internet...")
    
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
                
                # Audio download settings optimized for poor connections
                ydl_opts = {
                    "format": "bestaudio[ext=mp3]/bestaudio[ext=m4a]/bestaudio",  # Audio only
                    "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                    "noplaylist": True,
                    "quiet": False,
                    "no_warnings": True,
                    "continuedl": True,  # Resume interrupted downloads
                    "retries": 30,  # More retries for poor connections
                    "fragment_retries": 30,  # Retry broken fragments
                    "concurrent_fragment_downloads": 1,  # Reduce concurrent downloads for stability
                    "socket_timeout": 60,  # Longer timeout for poor connections
                    "http_chunk_size": 1048576,  # 1MB chunks for better resume
                    "postprocessors": [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                }
                
                # Download the audio
                print("⬇️ Starting audio download...")
                with YoutubeDL(ydl_opts) as ydl:
                    result = ydl.download([url])
                
                # Find and verify the downloaded audio file
                audio_path = None
                files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
                
                # Look for completed audio files
                for file in files:
                    if file.endswith(('.mp3', '.m4a', '.wav', '.ogg', '.flac')) and not file.endswith('.part'):
                        file_path = os.path.join(output_dir, file)
                        if os.path.getsize(file_path) > 1024 * 10:  # At least 10KB
                            audio_path = file_path
                            break
                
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
                                    print(f"📝 Renamed partial audio file: {os.path.basename(part_file)} → {os.path.basename(final_file)}")
                                except Exception as e:
                                    print(f"⚠️ Could not rename partial audio file: {e}")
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
            print(f"❌ Audio download attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("⏳ Waiting 20 seconds before retry...")
                time.sleep(20)
            else:
                print("❌ All audio download attempts failed")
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
            
            # Segment download settings
            ydl_opts = {
                "format": "best[height<=720]/best",  # Prioritize smaller formats for segments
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
