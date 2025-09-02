#!/usr/bin/env python3
"""
Test script for the audio-first download approach
This demonstrates how the system works with unreliable internet connections
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from downloader import download_audio_first, download_video_segment
from transcriber import transcribe_audio
from groq_analyzer import analyze_video_with_groq

def test_audio_first_workflow():
    """Test the complete audio-first workflow"""
    print("🧪 Testing Audio-First Download Workflow")
    print("=" * 50)
    
    # Test URL (replace with a real YouTube URL)
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll for testing
    
    print(f"🎯 Test URL: {test_url}")
    print("\n📋 This test will:")
    print("   1. Download audio only (much faster/more reliable)")
    print("   2. Transcribe the audio")
    print("   3. Analyze with Groq AI")
    print("   4. Download only the important video segments")
    
    # Create test directory
    test_dir = "test_audio_first"
    os.makedirs(test_dir, exist_ok=True)
    
    try:
        # Step 1: Download audio
        print(f"\n🎵 Step 1: Downloading audio...")
        audio_path, video_info = download_audio_first(test_url, test_dir)
        
        if not audio_path:
            print("❌ Audio download failed")
            return False
        
        print(f"✅ Audio downloaded: {os.path.basename(audio_path)}")
        
        # Step 2: Transcribe
        print(f"\n📝 Step 2: Transcribing audio...")
        transcript_dir = os.path.join(test_dir, "transcript")
        transcript_path = transcribe_audio(audio_path, transcript_dir)
        
        if not transcript_path:
            print("❌ Transcription failed")
            return False
        
        print(f"✅ Transcript created: {os.path.basename(transcript_path)}")
        
        # Step 3: Groq AI analysis
        print(f"\n🤖 Step 3: Groq AI analysis...")
        analysis_result = analyze_video_with_groq(transcript_path)
        
        if not analysis_result:
            print("❌ Groq AI analysis failed")
            return False
        
        print("✅ Groq AI analysis completed!")
        
        # Show results
        segments = analysis_result.get('segments', [])
        print(f"📊 Found {len(segments)} viral-worthy segments")
        
        if segments:
            print("\n📝 Top segments:")
            for i, seg in enumerate(segments[:3]):
                start = seg.get('start', 0)
                end = seg.get('end', 0)
                platform = seg.get('platform', 'all')
                score = seg.get('engagement_score', 0)
                print(f"  {i+1}. [{start:.1f}s - {end:.1f}s] {platform} (Score: {score})")
        
        # Step 4: Download video segments (optional)
        print(f"\n🎬 Step 4: Downloading video segments...")
        print("💡 This step is optional and can be skipped.")
        
        download_segments = input("❓ Download video segments now? (y/n): ").lower().strip()
        if download_segments in ['y', 'yes']:
            segments_dir = os.path.join(test_dir, "segments")
            os.makedirs(segments_dir, exist_ok=True)
            
            successful_downloads = 0
            for i, segment in enumerate(segments[:3]):  # Limit to first 3
                start_time = segment.get('start', 0)
                end_time = segment.get('end', 0)
                
                if end_time > start_time:
                    print(f"\n📥 Downloading segment {i+1}/3: {start_time:.1f}s - {end_time:.1f}s")
                    segment_path = download_video_segment(test_url, start_time, end_time, segments_dir)
                    if segment_path:
                        successful_downloads += 1
                        print(f"✅ Segment {i+1} downloaded successfully")
                    else:
                        print(f"❌ Failed to download segment {i+1}")
                else:
                    print(f"⚠️ Skipping invalid segment {i+1}: invalid time range")
            
            print(f"\n📊 Download Summary: {successful_downloads}/3 segments downloaded")
        else:
            print("⏭️ Skipping segment download")
        
        print("\n🎉 Test completed successfully!")
        print(f"📁 Test files saved in: {test_dir}")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("🚀 Audio-First Download Test")
    print("=" * 30)
    print("This test demonstrates the new audio-first approach")
    print("which is much more reliable for poor internet connections.")
    print()
    
    # Check if Groq API key is set
    groq_api_key = os.getenv('GROQ_API_KEY')
    if not groq_api_key:
        print("⚠️ Warning: GROQ_API_KEY not found in .env file")
        print("   Groq AI analysis will fail, but other steps will work")
        print()
    
    # Run the test
    success = test_audio_first_workflow()
    
    if success:
        print("\n✅ All tests passed!")
        print("💡 The audio-first approach is working correctly.")
    else:
        print("\n❌ Some tests failed.")
        print("💡 Check the error messages above for details.")

if __name__ == "__main__":
    main()
