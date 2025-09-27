#!/usr/bin/env python3
"""
Simple test version of main.py to identify the hanging issue
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

print("🔍 Starting simple main.py test...")

# Load environment variables
load_dotenv()

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

print("🔍 Testing imports one by one...")

try:
    print("1. Importing config...")
    from config import OUTPUT_DIR, create_project_folder
    print("✅ Config imported")
except Exception as e:
    print(f"❌ Config import failed: {e}")
    sys.exit(1)

try:
    print("2. Importing downloader...")
    from downloader import download_audio_first, download_video_segment
    print("✅ Downloader imported")
except Exception as e:
    print(f"❌ Downloader import failed: {e}")
    sys.exit(1)

try:
    print("3. Importing transcriber...")
    from transcriber import transcribe_audio_file
    print("✅ Transcriber imported")
except Exception as e:
    print(f"❌ Transcriber import failed: {e}")
    sys.exit(1)

try:
    print("4. Importing segment_selector...")
    from segment_selector import select_segments
    print("✅ Segment selector imported")
except Exception as e:
    print(f"❌ Segment selector import failed: {e}")
    sys.exit(1)

try:
    print("5. Importing groq_analyzer...")
    from groq_analyzer import analyze_video_with_groq
    print("✅ Groq analyzer imported")
except Exception as e:
    print(f"❌ Groq analyzer import failed: {e}")
    sys.exit(1)

print("✅ All imports successful!")

def main():
    """Main function to orchestrate the video processing workflow"""
    print("🚀 YouTube Highlighter Auto-Editor Started!")
    print("=" * 50)
    
    # Check if URL is provided
    if len(sys.argv) < 2:
        print("❌ Please provide a YouTube URL as an argument.")
        print("Usage: python main.py <YOUTUBE_URL>")
        print("Optionally specify number of clips: python main.py <YOUTUBE_URL> n 4")
        print("Example: python main.py https://www.youtube.com/watch?v=VIDEO_ID n 4")
        return
    
    youtube_url = sys.argv[1]
    print(f"🔗 YouTube URL: {youtube_url}")
    
    # Optional: parse desired number of clips
    desired_num_clips = None
    if len(sys.argv) >= 3:
        tokens = sys.argv[2:]
        for i, token in enumerate(tokens):
            low = token.lower()
            if low in ("n", "-n", "--n") and i + 1 < len(tokens):
                try:
                    desired_num_clips = max(1, int(tokens[i + 1]))
                    print(f"🎯 Desired number of clips: {desired_num_clips}")
                except Exception:
                    pass
                break
            if low.startswith("n="):
                try:
                    desired_num_clips = max(1, int(low.split("=", 1)[1]))
                    print(f"🎯 Desired number of clips: {desired_num_clips}")
                except Exception:
                    pass
                break
    
    # Create project folder
    print("📁 Creating project folder...")
    project_folder = create_project_folder()
    print(f"📁 New project created: {project_folder}")
    
    # Step 1: Download audio first
    print("\n🎵 Step 1: Downloading audio for analysis...")
    audio_dir = os.path.join(project_folder, "audio")
    audio_path, video_info = download_audio_first(youtube_url, audio_dir)
    
    if not audio_path:
        print("❌ Failed to download audio. Cannot continue.")
        return
    
    print(f"✅ Audio downloaded: {os.path.basename(audio_path)}")
    
    # Step 2: Transcribe audio
    print("\n📝 Step 2: Transcribing audio...")
    transcript_dir = os.path.join(project_folder, "transcript")
    transcript_path = transcribe_audio_file(audio_path, transcript_dir)
    
    if not transcript_path:
        print("❌ Failed to transcribe audio. Cannot continue.")
        return
    
    print(f"✅ Transcript created: {os.path.basename(transcript_path)}")
    
    # Step 3: Use Groq AI to analyze content
    print("\n🤖 Step 3: Analyzing content with Groq AI...")
    analysis_result = analyze_video_with_groq(transcript_path)
    
    if not analysis_result:
        print("❌ Groq AI analysis failed. Using fallback selection...")
        selected_segments = select_segments(transcript_path)
    else:
        print("✅ Groq AI analysis completed!")
        selected_segments = analysis_result.get('segments', [])
        
        # Save Groq analysis results
        analysis_file = os.path.join(project_folder, "groq_analysis.json")
        try:
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, indent=2, ensure_ascii=False)
            print(f"💾 Saved Groq AI analysis to: {os.path.basename(analysis_file)}")
        except Exception as e:
            print(f"⚠️ Warning: Could not save Groq analysis: {e}")
    
    if not selected_segments:
        print("❌ No segments selected. Cannot continue.")
        return
    
    # Sort segments and optionally limit to desired number
    def segment_sort_key(seg):
        score = seg.get('engagement_score')
        return (-(score if isinstance(score, (int, float)) else -0.0), seg.get('start', 0.0))

    # Normalize segments
    normalized_segments = []
    for seg in selected_segments:
        try:
            start = float(seg.get('start', 0))
            end = float(seg.get('end', 0))
            if end > start:
                seg['start'] = start
                seg['end'] = end
                normalized_segments.append(seg)
        except Exception:
            continue
    normalized_segments.sort(key=segment_sort_key)
    if desired_num_clips is not None:
        normalized_segments = normalized_segments[:desired_num_clips]
    print(f"✅ Selected {len(normalized_segments)} viral-worthy segments")
    
    # Save selected segments
    segments_file = os.path.join(project_folder, "selected_segments.json")
    try:
        with open(segments_file, 'w', encoding='utf-8') as f:
            json.dump(normalized_segments, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved selected segments to: {os.path.basename(segments_file)}")
    except Exception as e:
        print(f"⚠️ Warning: Could not save segments: {e}")

    # Save project metadata
    try:
        meta = {
            "youtube_url": youtube_url,
            "desired_num_clips": desired_num_clips,
            "created_at": datetime.now().isoformat(timespec='seconds')
        }
        with open(os.path.join(project_folder, "project_meta.json"), 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=2)
    except Exception:
        pass
    
    print("\n🎉 Process completed successfully!")
    print(f"📁 Project folder: {project_folder}")

if __name__ == "__main__":
    main()
