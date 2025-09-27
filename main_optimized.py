#!/usr/bin/env python3
"""
YouTube Highlighter Auto-Editor - Optimized Version
Tries to download subtitles directly first, then falls back to audio + Whisper if needed
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from config import OUTPUT_DIR, create_project_folder
from downloader import download_subtitles_only, download_audio_first, download_video_segment
from transcriber import transcribe_audio_file
from srt_converter import convert_srt_to_json
from segment_selector import select_segments
from groq_analyzer import analyze_video_with_groq

def main():
    """Main function to orchestrate the optimized video processing workflow"""
    print("🚀 YouTube Highlighter Auto-Editor - Optimized Version!")
    print("=" * 60)
    
    # Check if URL is provided
    if len(sys.argv) < 2:
        print("❌ Please provide a YouTube URL as an argument.")
        print("Usage: python main_optimized.py <YOUTUBE_URL>")
        print("Optionally specify number of clips: python main_optimized.py <YOUTUBE_URL> n 4")
        print("Example: python main_optimized.py https://www.youtube.com/watch?v=VIDEO_ID n 4")
        return
    
    youtube_url = sys.argv[1]
    
    # Optional: parse desired number of clips
    desired_num_clips = None
    if len(sys.argv) >= 3:
        tokens = sys.argv[2:]
        for i, token in enumerate(tokens):
            low = token.lower()
            if low in ("n", "-n", "--n") and i + 1 < len(tokens):
                try:
                    desired_num_clips = max(1, int(tokens[i + 1]))
                except Exception:
                    pass
                break
            if low.startswith("n="):
                try:
                    desired_num_clips = max(1, int(low.split("=", 1)[1]))
                except Exception:
                    pass
                break
    
    # Create project folder
    project_folder = create_project_folder()
    print(f"📁 New project created: {project_folder}")
    
    # Step 1: Try to download subtitles directly first (most efficient)
    print("\n📝 Step 1: Attempting to download subtitles directly...")
    transcript_dir = os.path.join(project_folder, "transcript")
    srt_path = download_subtitles_only(youtube_url, transcript_dir)
    
    transcript_path = None
    if srt_path:
        print("✅ Subtitles downloaded successfully!")
        # Convert SRT to JSON format
        transcript_path = convert_srt_to_json(srt_path, transcript_dir)
        if transcript_path:
            print("✅ SRT converted to JSON format")
        else:
            print("❌ Failed to convert SRT to JSON")
            transcript_path = None
    
    # Step 2: Fallback to audio + Whisper if subtitles failed
    if not transcript_path:
        print("\n🎵 Step 2: Fallback - Downloading audio for Whisper transcription...")
        audio_dir = os.path.join(project_folder, "audio")
        audio_path, video_info = download_audio_first(youtube_url, audio_dir)
        
        if not audio_path:
            print("❌ Failed to download audio. Cannot continue.")
            return
        
        print(f"✅ Audio downloaded: {os.path.basename(audio_path)}")
        
        # Transcribe audio with Whisper
        print("📝 Transcribing audio with Whisper...")
        transcript_path = transcribe_audio_file(audio_path, transcript_dir)
        
        if not transcript_path:
            print("❌ Failed to transcribe audio. Cannot continue.")
            return
        
        print(f"✅ Transcript created: {os.path.basename(transcript_path)}")
    
    # Step 3: Use Groq AI to analyze content and identify viral segments
    print("\n🤖 Step 3: Analyzing content with Groq AI...")
    analysis_result = analyze_video_with_groq(transcript_path)
    
    if not analysis_result:
        print("❌ Groq AI analysis failed. Using fallback selection...")
        # Fallback to basic segment selection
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

    # Normalize segments to ensure start < end and are numbers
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
    
    # Save selected segments for future use
    segments_file = os.path.join(project_folder, "selected_segments.json")
    try:
        with open(segments_file, 'w', encoding='utf-8') as f:
            json.dump(normalized_segments, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved selected segments to: {os.path.basename(segments_file)}")
    except Exception as e:
        print(f"⚠️ Warning: Could not save segments: {e}")

    # Save project metadata for resume
    try:
        meta = {
            "youtube_url": youtube_url,
            "desired_num_clips": desired_num_clips,
            "created_at": datetime.now().isoformat(timespec='seconds'),
            "used_subtitles": srt_path is not None
        }
        with open(os.path.join(project_folder, "project_meta.json"), 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=2)
    except Exception:
        pass
    
    # Step 4: Download only the important video segments (optional)
    print("\n🎬 Step 4: Downloading video segments (optional)...")
    print("💡 This step is optional and can be skipped if you only need the analysis.")
    print("   The segments can be downloaded later using the resume function.")
    
    # Ask user if they want to download segments now
    try:
        download_segments = input("\n❓ Download video segments now? (y/n): ").lower().strip()
        if download_segments in ['y', 'yes']:
            segments_dir = os.path.join(project_folder, "segments")
            os.makedirs(segments_dir, exist_ok=True)
            
            successful_downloads = 0
            total_to_download = len(normalized_segments)
            for i, segment in enumerate(normalized_segments):
                start_time = segment.get('start', 0)
                end_time = segment.get('end', 0)
                
                if end_time > start_time:
                    print(f"\n📥 Downloading segment {i+1}/{total_to_download}: {start_time:.1f}s - {end_time:.1f}s")
                    segment_path = download_video_segment(youtube_url, start_time, end_time, segments_dir)
                    if segment_path:
                        successful_downloads += 1
                        print(f"✅ Segment {i+1} downloaded successfully")
                    else:
                        print(f"❌ Failed to download segment {i+1}")
                else:
                    print(f"⚠️ Skipping invalid segment {i+1}: invalid time range")
            
            print(f"\n📊 Download Summary: {successful_downloads}/{total_to_download} segments downloaded")
        else:
            print("⏭️ Skipping segment download. You can download them later using the resume function.")
    except KeyboardInterrupt:
        print("\n⏭️ Segment download cancelled by user.")
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎉 YouTube Highlighter Auto-Editor Completed!")
    print("=" * 60)
    print(f"📁 Project folder: {project_folder}")
    print(f"📝 Transcript: {os.path.basename(transcript_path)}")
    print(f"🤖 Groq analysis: {'Available' if analysis_result else 'Failed'}")
    print(f"📊 Selected segments: {len(normalized_segments)}")
    print(f"📋 Used subtitles: {'Yes' if srt_path else 'No (Whisper fallback)'}")
    
    if analysis_result:
        analysis = analysis_result.get('analysis', {})
        if analysis:
            print(f"\n📈 Content Analysis:")
            print(f"   Summary: {analysis.get('content_summary', 'N/A')[:100]}...")
            print(f"   Target Audience: {analysis.get('target_audience', 'N/A')}")
            print(f"   Viral Potential: {analysis.get('viral_potential', 'N/A')}")
    
    print(f"\n💡 Next steps:")
    print(f"   - Review Groq AI analysis in groq_analysis.json")
    print(f"   - Check selected segments in selected_segments.json")
    print(f"   - Use 'python resume.py' to download video segments later")
    print(f"   - Edit segments with your preferred video editor")
    print(f"   - Optimize for social media platforms")

if __name__ == "__main__":
    main()
