#!/usr/bin/env python3
"""
Test script to demonstrate the optimized workflow with subtitle-first approach
"""

import os
import sys
from datetime import datetime

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from downloader import download_subtitles_only
from srt_converter import convert_srt_to_json

def test_subtitle_workflow():
    """Test the subtitle-first workflow"""
    
    print("🧪 Testing Optimized Subtitle-First Workflow")
    print("=" * 50)
    
    # Test URL (you can replace this with any YouTube video)
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll for testing
    
    print(f"🔗 Testing with URL: {test_url}")
    
    # Create test directory
    test_dir = os.path.join("test_results", datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(test_dir, exist_ok=True)
    
    print(f"📁 Test directory: {test_dir}")
    
    # Step 1: Try to download subtitles
    print("\n📝 Step 1: Attempting to download subtitles...")
    srt_path = download_subtitles_only(test_url, test_dir)
    
    if srt_path:
        print("✅ Subtitles downloaded successfully!")
        
        # Step 2: Convert SRT to JSON
        print("\n🔄 Step 2: Converting SRT to JSON...")
        transcript_dir = os.path.join(test_dir, "transcript")
        json_path = convert_srt_to_json(srt_path, transcript_dir)
        
        if json_path:
            print("✅ SRT converted to JSON successfully!")
            
            # Show some sample data
            import json
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    segments = json.load(f)
                
                print(f"\n📊 Sample transcript data:")
                print(f"   Total segments: {len(segments)}")
                if segments:
                    first_seg = segments[0]
                    print(f"   First segment: {first_seg.get('start', 0):.1f}s - {first_seg.get('end', 0):.1f}s")
                    print(f"   Text: {first_seg.get('text', '')[:50]}...")
                
                print(f"\n🎉 Optimized workflow test completed successfully!")
                print(f"💡 Benefits:")
                print(f"   - No audio download needed")
                print(f"   - No Whisper transcription needed")
                print(f"   - Much faster processing")
                print(f"   - Direct access to YouTube's subtitles")
                
            except Exception as e:
                print(f"❌ Error reading JSON: {e}")
        else:
            print("❌ Failed to convert SRT to JSON")
    else:
        print("❌ Failed to download subtitles")
        print("💡 This is normal for videos without subtitles")
        print("   The system would fall back to audio + Whisper")
    
    print(f"\n📁 Test files saved in: {test_dir}")

def test_srt_conversion():
    """Test SRT to JSON conversion with sample data"""
    
    print("\n🧪 Testing SRT to JSON Conversion")
    print("=" * 40)
    
    # Create sample SRT content
    sample_srt = """1
00:00:00,000 --> 00:00:05,000
Welcome to our amazing video tutorial

2
00:00:05,000 --> 00:00:10,000
Today we're going to learn something incredible

3
00:00:10,000 --> 00:00:15,000
This is going to be really exciting and educational
"""
    
    # Create test directory
    test_dir = "test_srt_conversion"
    os.makedirs(test_dir, exist_ok=True)
    
    # Write sample SRT file
    srt_path = os.path.join(test_dir, "sample.srt")
    with open(srt_path, 'w', encoding='utf-8') as f:
        f.write(sample_srt)
    
    print(f"📝 Created sample SRT file: {srt_path}")
    
    # Convert to JSON
    transcript_dir = os.path.join(test_dir, "transcript")
    json_path = convert_srt_to_json(srt_path, transcript_dir)
    
    if json_path:
        print("✅ Conversion successful!")
        
        # Show results
        import json
        with open(json_path, 'r', encoding='utf-8') as f:
            segments = json.load(f)
        
        print(f"📊 Converted {len(segments)} segments:")
        for i, seg in enumerate(segments):
            print(f"   {i+1}. {seg['start']:.1f}s - {seg['end']:.1f}s: {seg['text']}")
    
    # Cleanup
    import shutil
    shutil.rmtree(test_dir, ignore_errors=True)
    print("🧹 Cleaned up test files")

if __name__ == "__main__":
    try:
        test_srt_conversion()
        test_subtitle_workflow()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
