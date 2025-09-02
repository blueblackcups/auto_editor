#!/usr/bin/env python3
"""
Test internet connection and YouTube accessibility
"""

import requests
import time
from rich import print
from rich.console import Console

console = Console()

def test_connection():
    """Test various connection endpoints"""
    
    print("🌐 Testing Internet Connection...")
    print("=" * 50)
    
    # Test basic internet
    print("🔍 Testing basic internet connectivity...")
    try:
        response = requests.get("https://httpbin.org/get", timeout=10)
        if response.status_code == 200:
            print("✅ Basic internet connection: OK")
        else:
            print(f"⚠️ Basic internet connection: Status {response.status_code}")
    except requests.exceptions.Timeout:
        print("❌ Basic internet connection: Timeout (slow connection)")
    except requests.exceptions.ConnectionError:
        print("❌ Basic internet connection: Failed (no internet)")
    except Exception as e:
        print(f"❌ Basic internet connection: Error - {e}")
    
    # Test YouTube
    print("\n📺 Testing YouTube accessibility...")
    try:
        response = requests.get("https://www.youtube.com", timeout=15)
        if response.status_code == 200:
            print("✅ YouTube accessibility: OK")
        else:
            print(f"⚠️ YouTube accessibility: Status {response.status_code}")
    except requests.exceptions.Timeout:
        print("❌ YouTube accessibility: Timeout (slow connection)")
    except requests.exceptions.ConnectionError:
        print("❌ YouTube accessibility: Failed (blocked or no internet)")
    except Exception as e:
        print(f"❌ YouTube accessibility: Error - {e}")
    
    # Test Groq API
    print("\n🤖 Testing Groq API accessibility...")
    try:
        response = requests.get("https://api.groq.com", timeout=15)
        if response.status_code in [200, 401, 403]:  # 401/403 means server is reachable
            print("✅ Groq API accessibility: OK")
        else:
            print(f"⚠️ Groq API accessibility: Status {response.status_code}")
    except requests.exceptions.Timeout:
        print("❌ Groq API accessibility: Timeout (slow connection)")
    except requests.exceptions.ConnectionError:
        print("❌ Groq API accessibility: Failed (blocked or no internet)")
    except Exception as e:
        print(f"❌ Groq API accessibility: Error - {e}")
    
    # Test download speed
    print("\n📊 Testing download speed...")
    try:
        start_time = time.time()
        response = requests.get("https://httpbin.org/bytes/1024", timeout=30)  # 1KB file
        end_time = time.time()
        
        if response.status_code == 200:
            duration = end_time - start_time
            speed = 1024 / duration  # bytes per second
            speed_kbps = speed / 1024  # KB per second
            
            if speed_kbps > 100:
                print(f"✅ Download speed: {speed_kbps:.1f} KB/s (Good)")
            elif speed_kbps > 50:
                print(f"⚠️ Download speed: {speed_kbps:.1f} KB/s (Slow)")
            else:
                print(f"❌ Download speed: {speed_kbps:.1f} KB/s (Very slow)")
        else:
            print(f"⚠️ Download speed test failed: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Download speed test failed: {e}")
    
    print("\n💡 Connection Tips:")
    print("   - If YouTube is blocked, try using a VPN")
    print("   - If connection is slow, wait for better internet")
    print("   - For corrupted downloads, the system will retry automatically")
    print("   - Use 'python resume.py' to continue interrupted work")

if __name__ == "__main__":
    test_connection()

