#!/usr/bin/env python3
"""
Cookie setup helper for YouTube downloads
This script helps you set up cookies to avoid YouTube's bot detection
"""

import os
import sys
from pathlib import Path

def setup_cookies():
    """Help user set up cookies for YouTube downloads"""
    
    print("🍪 YouTube Cookie Setup Helper")
    print("=" * 40)
    print()
    print("YouTube sometimes blocks automated downloads with 'Sign in to confirm you're not a bot'")
    print("This script helps you set up cookies to bypass this issue.")
    print()
    
    print("📋 Steps to get cookies:")
    print("1. Open Chrome browser")
    print("2. Go to https://www.youtube.com")
    print("3. Sign in to your YouTube account (if not already signed in)")
    print("4. Make sure you can watch videos normally")
    print("5. Keep Chrome open")
    print()
    
    print("🔧 The system will automatically try to use Chrome cookies.")
    print("If that doesn't work, you can manually export cookies:")
    print()
    print("Manual cookie export:")
    print("1. Install a cookie export extension like 'Get cookies.txt'")
    print("2. Go to YouTube and export cookies")
    print("3. Save as 'cookies.txt' in this project folder")
    print()
    
    # Check if cookies.txt exists
    cookies_file = Path("cookies.txt")
    if cookies_file.exists():
        print("✅ Found cookies.txt file!")
        print(f"📁 Location: {cookies_file.absolute()}")
        print("💡 The system will use this file for authentication")
    else:
        print("❌ No cookies.txt file found")
        print("💡 The system will try to use Chrome cookies automatically")
    
    print()
    print("🚀 You can now try running the main script again:")
    print("   python main.py \"YOUR_YOUTUBE_URL\"")
    print()
    print("💡 If you still get bot detection errors:")
    print("   - Make sure you're signed into YouTube in Chrome")
    print("   - Try a different video URL")
    print("   - Wait a few minutes and try again")

if __name__ == "__main__":
    setup_cookies()
