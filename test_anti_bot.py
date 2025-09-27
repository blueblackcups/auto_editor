#!/usr/bin/env python3
"""
Test script to verify anti-bot measures work
"""

import os
import sys

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from downloader import download_subtitles_only, get_anti_bot_opts

def test_anti_bot_measures():
    """Test the anti-bot measures"""
    
    print("🧪 Testing Anti-Bot Measures")
    print("=" * 40)
    
    # Test the anti-bot options
    print("🔧 Anti-bot options:")
    opts = get_anti_bot_opts()
    for key, value in opts.items():
        print(f"   {key}: {value}")
    
    print("\n📝 Testing subtitle download with anti-bot measures...")
    
    # Test with a simple video
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    test_dir = "test_anti_bot"
    
    os.makedirs(test_dir, exist_ok=True)
    
    print(f"🔗 Testing URL: {test_url}")
    print(f"📁 Test directory: {test_dir}")
    
    # Try to download subtitles
    srt_path = download_subtitles_only(test_url, test_dir)
    
    if srt_path:
        print("✅ Subtitle download successful!")
        print(f"📁 Downloaded: {srt_path}")
    else:
        print("❌ Subtitle download failed")
        print("💡 This might be due to:")
        print("   - Video has no subtitles")
        print("   - YouTube bot detection (try setup_cookies.py)")
        print("   - Network issues")
    
    # Cleanup
    import shutil
    try:
        shutil.rmtree(test_dir)
        print("🧹 Cleaned up test files")
    except:
        pass

if __name__ == "__main__":
    test_anti_bot_measures()
