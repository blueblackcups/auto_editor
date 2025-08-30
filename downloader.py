import os
import re
from yt_dlp import YoutubeDL
from rich import print
from rich.progress import Progress, SpinnerColumn, TextColumn

def sanitize_filename(filename):
    """Remove or replace problematic characters in filenames"""
    # Replace problematic characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'[｜]', '_', filename)  # Full-width vertical bar
    filename = re.sub(r'\s+', ' ', filename)  # Multiple spaces to single
    filename = filename.strip()
    return filename

def find_downloaded_file(output_dir, expected_title):
    """Find the actual downloaded file in the output directory"""
    if not os.path.exists(output_dir):
        return None
    
    # List all files in the directory
    files = [f for f in os.listdir(output_dir) if os.path.isfile(os.path.join(output_dir, f))]
    
    if not files:
        return None
    
    # Try to find exact match first
    for file in files:
        if file.lower().startswith(expected_title.lower()):
            return os.path.join(output_dir, file)
    
    # If no exact match, return the first video file
    video_extensions = ['.mp4', '.webm', '.mkv', '.avi', '.mov']
    for file in files:
        if any(file.lower().endswith(ext) for ext in video_extensions):
            return os.path.join(output_dir, file)
    
    # If still no match, return the largest file (likely the video)
    largest_file = max(files, key=lambda f: os.path.getsize(os.path.join(output_dir, f)))
    return os.path.join(output_dir, largest_file)

def download_video(url, output_dir):
    """
    Download video from YouTube URL using yt-dlp.
    Returns the path to the downloaded video file.
    """
    print("🔽 Downloading video from link...")

    # Validate URL
    if not url or not url.strip():
        print("❌ Invalid video link.")
        return None

    os.makedirs(output_dir, exist_ok=True)

    # Download settings
    ydl_opts = {
        "format": "best[ext=mp4]/best",  # Best MP4 format available
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": False,
        "no_warnings": True,
        "continuedl": True,  # Continue download if interrupted
        "retries": 10,  # General retry attempts
        "fragment_retries": 10,  # Retry for broken fragments
        "concurrent_fragment_downloads": 3,  # Concurrent fragment downloads
        "allow_unplayable_formats": True,  # Prevent crashes
        "ignoreerrors": True,
        "overwrites": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            # Extract video info first
            print("📋 Getting video information...")
            info = ydl.extract_info(url, download=False)
            
            if not info:
                print("❌ Failed to get video information.")
                return None
                
            video_title = info.get('title', 'video')
            duration = info.get('duration', 0)
            
            # Sanitize the title for filename
            safe_title = sanitize_filename(video_title)
            
            print(f"📹 Title: {video_title}")
            if duration:
                print(f"⏱️ Duration: {duration//60}:{duration%60:02d}")
            
            # Download the video
            print("⬇️ Starting download...")
            result = ydl.download([url])
            
            # Find the downloaded file
            video_path = find_downloaded_file(output_dir, safe_title)
            
            if video_path and os.path.exists(video_path) and os.path.getsize(video_path) > 0:
                file_size = os.path.getsize(video_path) / (1024*1024)  # Convert to MB
                print(f"✅ Downloaded video successfully: {video_path}")
                print(f"📊 File size: {file_size:.1f} MB")
                return video_path
            else:
                print("❌ Downloaded file not found or empty.")
                print(f"📁 Contents of folder {output_dir}:")
                if os.path.exists(output_dir):
                    files = os.listdir(output_dir)
                    for f in files:
                        file_path = os.path.join(output_dir, f)
                        if os.path.isfile(file_path):
                            size = os.path.getsize(file_path) / (1024*1024)
                            print(f"   📄 {f} ({size:.1f} MB)")
                return None
                
    except Exception as e:
        print(f"[red]❌ Error downloading video: {e}[/red]")
        return None
